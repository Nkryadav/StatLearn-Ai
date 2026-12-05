"""Learning views: courses, recommendations, roadmap."""
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from .models import Course, CourseEnrollment, AIRecommendation, LearningResource


@login_required
def course_catalog(request):
    from .youtube_service import sync_curated_youtube_courses
    if not Course.objects.filter(source=Course.SOURCE_YOUTUBE).exists():
        sync_curated_youtube_courses()

    courses = Course.objects.filter(is_active=True).select_related('instructor').prefetch_related('competencies')
    enrolled_ids = CourseEnrollment.objects.filter(
        learner=request.user
    ).values_list('course_id', flat=True)

    level_filter = request.GET.get('level', '')
    if level_filter:
        courses = courses.filter(level=level_filter)

    source_filter = request.GET.get('source', '')
    if source_filter:
        courses = courses.filter(source=source_filter)

    from competencies.models import Competency
    competencies = Competency.objects.filter(is_active=True)

    return render(request, 'learning/catalog.html', {
        'courses': courses,
        'enrolled_ids': list(enrolled_ids),
        'level_filter': level_filter,
        'source_filter': source_filter,
        'competencies': competencies,
    })


@login_required
def import_youtube_playlist(request):
    """Import any YouTube Playlist URL as a course with its video lessons."""
    if not (request.user.is_trainer or request.user.is_admin_user or request.user.is_staff):
        messages.error(request, 'Only trainers or admins can import YouTube playlists.')
        return redirect('learning:catalog')

    if request.method == 'POST':
        from .youtube_service import extract_playlist_id, fetch_playlist_metadata
        from .models import CourseCompetency
        from competencies.models import Competency

        raw_url = request.POST.get('playlist_url', '')
        pid = extract_playlist_id(raw_url)
        if not pid:
            messages.error(request, 'Invalid YouTube playlist URL or ID. Expected ?list=PL...')
            return redirect('learning:catalog')

        meta = fetch_playlist_metadata(pid)
        title = request.POST.get('title', '').strip() or meta.get('title') or f'YouTube Course ({pid})'
        level = request.POST.get('level', 'beginner')
        comp_id = request.POST.get('competency_id')
        videos = meta.get('videos', [])
        first_vid = videos[0]['id'] if videos else ''
        thumb = meta.get('thumbnail_url') or (f'https://i.ytimg.com/vi/{first_vid}/hqdefault.jpg' if first_vid else '')

        course, _ = Course.objects.update_or_create(
            youtube_playlist_id=pid,
            defaults={
                'title': title,
                'description': request.POST.get('description', '').strip() or f"YouTube course playlist by {meta.get('channel_name') or 'YouTube Educator'}.",
                'level': level,
                'source': Course.SOURCE_YOUTUBE,
                'external_id': pid,
                'external_url': meta['playlist_url'],
                'youtube_playlist_url': meta['playlist_url'],
                'channel_name': meta.get('channel_name', ''),
                'thumbnail_url': thumb,
                'video_count': len(videos),
                'duration_hours': max(1.0, round(len(videos) * 0.5, 1)),
                'instructor': request.user,
                'is_active': True,
            },
        )
        if comp_id:
            try:
                comp = Competency.objects.get(pk=comp_id)
                CourseCompetency.objects.get_or_create(course=course, competency=comp)
            except Competency.DoesNotExist:
                pass
        for idx, v in enumerate(videos, start=1):
            LearningResource.objects.update_or_create(
                course=course,
                youtube_video_id=v['id'],
                defaults={
                    'title': v['title'],
                    'resource_type': LearningResource.TYPE_VIDEO,
                    'url': f"https://www.youtube.com/watch?v={v['id']}&list={pid}",
                    'order': idx,
                    'is_active': True,
                },
            )
        messages.success(request, f'Imported YouTube playlist "{course.title}" with {len(videos)} videos!')
        return redirect('learning:detail', pk=course.pk)
    return redirect('learning:catalog')


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk, is_active=True)
    enrollment = CourseEnrollment.objects.filter(learner=request.user, course=course).first()
    resources = course.resources.filter(is_active=True)

    return render(request, 'learning/course_detail.html', {
        'course': course,
        'enrollment': enrollment,
        'resources': resources,
    })


@login_required
def enroll_course(request, pk):
    course = get_object_or_404(Course, pk=pk, is_active=True)
    enrollment, created = CourseEnrollment.objects.get_or_create(
        learner=request.user, course=course
    )
    if created:
        messages.success(request, f'Enrolled in "{course.title}"!')
    else:
        messages.info(request, f'You are already enrolled in "{course.title}".')
    return redirect('learning:detail', pk=pk)


@login_required
def update_progress(request, pk):
    enrollment = get_object_or_404(CourseEnrollment, pk=pk, learner=request.user)
    if request.method == 'POST':
        progress = float(request.POST.get('progress', 0))
        hours = float(request.POST.get('hours', 0))
        enrollment.progress_percentage = min(100, max(0, progress))
        enrollment.learning_hours_spent += hours
        enrollment.watched_seconds += int(hours * 3600)
        if enrollment.progress_percentage >= 100:
            enrollment.is_completed = True
            enrollment.completed_at = timezone.now()
            messages.success(request, f'Congratulations! You completed "{enrollment.course.title}"!')
        enrollment.save()
        # Update profile total hours
        profile = getattr(request.user, 'profile', None)
        if profile:
            profile.total_learning_hours += hours
            profile.save()
    return redirect('learning:my_courses')


@login_required
@require_POST
def auto_update_progress(request, pk):
    """Automatically update watch time, completed lessons, and progress percentage."""
    enrollment = get_object_or_404(CourseEnrollment, pk=pk, learner=request.user)
    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        payload = {}

    elapsed = int(max(0, min(60, float(payload.get('elapsed_seconds', 0)))))
    current_video_id = str(payload.get('current_video_id', '')).strip()
    video_progress = max(0.0, min(1.0, float(payload.get('video_progress', 0.0))))
    video_ended = bool(payload.get('video_ended', False))

    if elapsed > 0:
        enrollment.watched_seconds += elapsed
        hours_delta = elapsed / 3600.0
        enrollment.learning_hours_spent = round(enrollment.watched_seconds / 3600.0, 3)
        profile = getattr(request.user, 'profile', None)
        if profile:
            profile.total_learning_hours = round(profile.total_learning_hours + hours_delta, 3)
            profile.save()

    completed_ids = list(enrollment.completed_video_ids or [])
    if current_video_id and (video_ended or video_progress >= 0.85):
        if current_video_id not in completed_ids:
            completed_ids.append(current_video_id)
            enrollment.completed_video_ids = completed_ids

    # Calculate progress from playlist lessons watched + watch time
    total_lessons = (
        enrollment.course.resources.filter(resource_type=LearningResource.TYPE_VIDEO, is_active=True).count()
        or enrollment.course.video_count
    )
    playlist_pct = 0.0
    if total_lessons > 0:
        completed_frac = len(completed_ids) / total_lessons
        active_frac = 0.0
        if current_video_id and current_video_id not in completed_ids:
            active_frac = min(0.85, video_progress) / total_lessons
        playlist_pct = min(100.0, (completed_frac + active_frac) * 100.0)

    duration_secs = (enrollment.course.duration_hours or 0) * 3600.0
    time_pct = (enrollment.watched_seconds / duration_secs * 100.0) if duration_secs > 0 else 0.0

    new_progress = round(min(100.0, max(enrollment.progress_percentage, playlist_pct, time_pct)), 1)
    enrollment.progress_percentage = new_progress
    if new_progress >= 100.0 and not enrollment.is_completed:
        enrollment.is_completed = True
        enrollment.completed_at = timezone.now()

    enrollment.save()

    return JsonResponse({
        'success': True,
        'progress_percentage': enrollment.progress_percentage,
        'is_completed': enrollment.is_completed,
        'watched_seconds': enrollment.watched_seconds,
        'time_display': enrollment.get_time_spent_display(),
        'learning_hours_spent': round(enrollment.learning_hours_spent, 2),
        'completed_video_ids': enrollment.completed_video_ids,
    })


@login_required
def my_courses(request):
    enrollments = CourseEnrollment.objects.filter(
        learner=request.user
    ).select_related('course').order_by('-enrolled_at')
    return render(request, 'learning/my_courses.html', {'enrollments': enrollments})


@login_required
def recommendations(request):
    recs = AIRecommendation.objects.filter(
        learner=request.user, is_dismissed=False
    ).select_related('course', 'competency').order_by('priority')

    if request.method == 'POST':
        rec_id = request.POST.get('dismiss')
        if rec_id:
            AIRecommendation.objects.filter(pk=rec_id, learner=request.user).update(is_dismissed=True)
            return redirect('learning:recommendations')

    return render(request, 'learning/recommendations.html', {'recommendations': recs})


@login_required
def learning_roadmap(request):
    """Personalized weekly learning plan."""
    from competencies.models import LearnerCompetency
    gaps = LearnerCompetency.objects.filter(
        learner=request.user, gap_percentage__gt=0
    ).select_related('competency').order_by('-gap_percentage')

    recs = AIRecommendation.objects.filter(
        learner=request.user, is_dismissed=False
    ).select_related('course', 'competency').order_by('priority')[:10]

    return render(request, 'learning/roadmap.html', {
        'gaps': gaps,
        'recommendations': recs,
    })
