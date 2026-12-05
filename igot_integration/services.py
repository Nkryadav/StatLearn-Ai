"""
Modular iGOT Karmayogi Adapter Service.
Provides a clean service interface backed by static iGOT-like catalog data
so live iGOT APIs can be swapped in later without changing views or templates.
"""
from django.utils import timezone
from django.conf import settings
from .models import IGOTCourseMapping, IGOTEnrollment
from .static_catalog import STATIC_IGOT_COURSES
from competencies.models import Competency, LearnerCompetency


class IGOTPlatformAdapter:
    """Adapter for iGOT Karmayogi catalog, recommendations, and progress sync."""

    @staticmethod
    def is_demo_mode() -> bool:
        return getattr(settings, 'IGOT_DEMO_MODE', True) or not getattr(settings, 'IGOT_API_KEY', '')

    @classmethod
    def sync_static_catalog(cls) -> int:
        """Seed or update static iGOT-like courses in the database."""
        now = timezone.now()
        static_ids = {item['id'] for item in STATIC_IGOT_COURSES}
        IGOTCourseMapping.objects.filter(is_demo_data=True).exclude(igot_course_id__in=static_ids).delete()
        updated_count = 0
        for item in STATIC_IGOT_COURSES:
            mapping, _ = IGOTCourseMapping.objects.update_or_create(
                igot_course_id=item['id'],
                defaults={
                    'igot_course_title': item['title'],
                    'igot_course_url': item['url'],
                    'igot_provider': item['provider'],
                    'category': item['category'],
                    'language': item['language'],
                    'rating': item['rating'],
                    'learners_enrolled': item['learners_enrolled'],
                    'certificate_available': True,
                    'modules_json': item['modules'],
                    'description': item['description'],
                    'duration_hours': item['duration'],
                    'level': item['level'],
                    'status': IGOTCourseMapping.STATUS_ACTIVE,
                    'is_demo_data': True,
                    'last_synced': now,
                },
            )
            comps = Competency.objects.filter(code__in=item['competency_codes'])
            if comps.exists():
                mapping.mapped_competencies.set(comps)
            updated_count += 1
        return updated_count

    @classmethod
    def ensure_catalog_seeded(cls):
        """Auto-populate static iGOT catalog if empty or missing richer entries."""
        if IGOTCourseMapping.objects.count() < len(STATIC_IGOT_COURSES):
            cls.sync_static_catalog()

    @classmethod
    def get_recommended_courses(cls, user, limit: int = 6):
        """Return iGOT courses aligned with the learner's largest competency gaps."""
        cls.ensure_catalog_seeded()
        gaps = list(
            LearnerCompetency.objects.filter(learner=user, gap_percentage__gt=0)
            .order_by('-gap_percentage')
            .values_list('competency_id', 'gap_percentage')
        )
        all_courses = IGOTCourseMapping.objects.filter(status='active').prefetch_related('mapped_competencies')
        if not gaps:
            return all_courses.order_by('-rating', '-learners_enrolled')[:limit]

        gap_map = {cid: gap for cid, gap in gaps}
        scored = []
        for course in all_courses:
            comp_ids = [c.id for c in course.mapped_competencies.all()]
            max_gap = max((gap_map.get(cid, 0) for cid in comp_ids), default=0)
            if max_gap > 0:
                scored.append((max_gap, course.rating, course))
        scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
        if not scored:
            return all_courses.order_by('-rating')[:limit]
        return [t[2] for t in scored[:limit]]

    @classmethod
    def enroll_user(cls, user, igot_course: IGOTCourseMapping) -> IGOTEnrollment:
        enrollment, _ = IGOTEnrollment.objects.get_or_create(
            learner=user,
            igot_course=igot_course,
            defaults={'status': IGOTEnrollment.STATUS_ENROLLED, 'progress_percentage': 0.0},
        )
        return enrollment

    @classmethod
    def sync_user_progress(cls, user, igot_course: IGOTCourseMapping, progress: float) -> IGOTEnrollment:
        enrollment = cls.enroll_user(user, igot_course)
        progress = min(100.0, max(0.0, float(progress)))
        prev_completed = enrollment.status == IGOTEnrollment.STATUS_COMPLETED
        enrollment.progress_percentage = progress
        if progress >= 100.0:
            enrollment.status = IGOTEnrollment.STATUS_COMPLETED
            if not enrollment.completed_at:
                enrollment.completed_at = timezone.now()
            if not prev_completed:
                # Credit learning hours on profile when completed
                profile = getattr(user, 'profile', None)
                if profile:
                    profile.total_learning_hours += igot_course.duration_hours
                    profile.save()
        elif progress > 0:
            enrollment.status = IGOTEnrollment.STATUS_IN_PROGRESS
        enrollment.save()
        return enrollment
