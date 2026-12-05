"""Analytics views: learner and admin analytics."""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Sum
from django.utils import timezone
from datetime import timedelta


@login_required
def learner_analytics(request):
    from competencies.models import LearnerCompetency
    from assessments.models import QuizAttempt
    from learning.models import CourseEnrollment

    user = request.user
    quiz_attempts = QuizAttempt.objects.filter(
        learner=user, status='completed'
    ).order_by('completed_at')

    # Score over time
    quiz_history = list(quiz_attempts.values('quiz__title', 'score', 'completed_at').order_by('-completed_at')[:10])

    competency_data = list(
        LearnerCompetency.objects.filter(learner=user)
        .select_related('competency')
        .values('competency__name', 'current_score', 'competency__required_score', 'gap_percentage')
    )

    enrollments = CourseEnrollment.objects.filter(learner=user)
    total_hours = enrollments.aggregate(total=Sum('learning_hours_spent'))['total'] or 0

    return render(request, 'analytics/learner.html', {
        'quiz_history': quiz_history,
        'competency_data': competency_data,
        'total_quiz_attempts': quiz_attempts.count(),
        'avg_score': round(quiz_attempts.aggregate(avg=Avg('score'))['avg'] or 0, 1),
        'total_hours': round(total_hours, 1),
        'enrollments': enrollments,
        'completed_courses': enrollments.filter(is_completed=True).count(),
    })


@login_required
def admin_analytics(request):
    if not (request.user.is_admin_user or request.user.is_staff):
        from django.shortcuts import redirect
        return redirect('dashboard:home')

    from accounts.models import User, Department
    from competencies.models import LearnerCompetency, Competency
    from assessments.models import QuizAttempt
    from learning.models import CourseEnrollment

    # Department distribution
    dept_data = list(Department.objects.annotate(
        learner_count=Count('user')
    ).values('name', 'learner_count').order_by('-learner_count'))

    # Competency gaps
    gap_data = list(
        LearnerCompetency.objects.values('competency__name')
        .annotate(avg_gap=Avg('gap_percentage'), avg_score=Avg('current_score'))
        .order_by('-avg_gap')[:10]
    )

    # Quiz performance
    quiz_perf = QuizAttempt.objects.filter(status='completed').aggregate(
        avg=Avg('score'), total=Count('id')
    )

    # Registration trend (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    new_users = User.objects.filter(created_at__gte=thirty_days_ago).count()

    return render(request, 'analytics/admin.html', {
        'total_users': User.objects.count(),
        'total_learners': User.objects.filter(role='learner').count(),
        'dept_data': dept_data,
        'gap_data': gap_data,
        'quiz_avg': round(quiz_perf['avg'] or 0, 1),
        'total_quiz_attempts': quiz_perf['total'] or 0,
        'new_users_30d': new_users,
        'total_enrollments': CourseEnrollment.objects.count(),
        'completed_enrollments': CourseEnrollment.objects.filter(is_completed=True).count(),
    })
