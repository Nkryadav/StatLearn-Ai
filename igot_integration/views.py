"""iGOT Integration views — backed by static Karmayogi-style catalog & modular adapter."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import IGOTCourseMapping, IGOTEnrollment
from .services import IGOTPlatformAdapter
from competencies.models import Competency


@login_required
def igot_courses(request):
    """Browse static iGOT Karmayogi catalog with competency-gap recommendations & filters."""
    IGOTPlatformAdapter.ensure_catalog_seeded()

    query = request.GET.get('q', '').strip()
    level = request.GET.get('level', '').strip()
    category = request.GET.get('category', '').strip()
    competency_id = request.GET.get('competency', '').strip()

    courses = IGOTCourseMapping.objects.filter(status='active').prefetch_related('mapped_competencies')
    if query:
        courses = courses.filter(
            Q(igot_course_title__icontains=query)
            | Q(description__icontains=query)
            | Q(igot_provider__icontains=query)
            | Q(igot_course_id__icontains=query)
        )
    if level:
        courses = courses.filter(level=level)
    if category:
        courses = courses.filter(category=category)
    if competency_id:
        courses = courses.filter(mapped_competencies__id=competency_id)
    courses = courses.distinct()

    recommended_courses = IGOTPlatformAdapter.get_recommended_courses(request.user, limit=6)
    enrollments = {
        e.igot_course_id: e
        for e in IGOTEnrollment.objects.filter(learner=request.user)
    }
    competencies = Competency.objects.filter(is_active=True)

    return render(request, 'igot/courses.html', {
        'recommended_courses': recommended_courses,
        'all_courses': courses,
        'enrollments': enrollments,
        'competencies': competencies,
        'query': query,
        'level_filter': level,
        'category_filter': category,
        'competency_filter': competency_id,
        'is_demo': IGOTPlatformAdapter.is_demo_mode(),
    })


@login_required
def igot_course_detail(request, pk):
    IGOTPlatformAdapter.ensure_catalog_seeded()
    course = get_object_or_404(IGOTCourseMapping, pk=pk, status='active')
    enrollment = IGOTEnrollment.objects.filter(learner=request.user, igot_course=course).first()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'enroll':
            IGOTPlatformAdapter.enroll_user(request.user, course)
            messages.success(request, f'Enrolled in "{course.igot_course_title}".')
        elif action == 'sync_progress':
            progress = float(request.POST.get('progress', 0))
            enrollment = IGOTPlatformAdapter.sync_user_progress(request.user, course, progress)
            if enrollment.status == IGOTEnrollment.STATUS_COMPLETED:
                messages.success(request, f'Course completed and synced! +{course.duration_hours} learning hours credited.')
            else:
                messages.success(request, f'Progress synced: {enrollment.progress_percentage:.0f}%.')
        return redirect('igot:detail', pk=course.pk)

    return render(request, 'igot/course_detail.html', {
        'course': course,
        'enrollment': enrollment,
        'is_demo': IGOTPlatformAdapter.is_demo_mode(),
    })


@login_required
def igot_sync_catalog(request):
    """Refresh iGOT Karmayogi catalog entries."""
    if request.method == 'POST':
        count = IGOTPlatformAdapter.sync_static_catalog()
        messages.success(request, f'Synced {count} iGOT Karmayogi courses successfully.')
    return redirect('igot:courses')
