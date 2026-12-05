"""Dashboard views — dispatches based on user role."""
import json
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Sum
from django.utils import timezone
from datetime import timedelta


@login_required
def home(request):
    user = request.user
    if user.is_admin_user or user.is_staff:
        return admin_dashboard(request)
    elif user.is_trainer:
        return trainer_dashboard(request)
    else:
        return learner_dashboard(request)


@login_required
def learner_dashboard(request):
    from competencies.models import LearnerCompetency, CompetencyAssessment, AssessmentAttempt
    from learning.models import CourseEnrollment, AIRecommendation
    from assessments.models import QuizAttempt, GeneratedQuiz

    user = request.user
    enrollments = CourseEnrollment.objects.filter(learner=user).select_related('course')
    completed_courses = enrollments.filter(is_completed=True).count()
    total_courses = enrollments.count()

    quiz_attempts = QuizAttempt.objects.filter(learner=user, status='completed')
    avg_quiz_score = quiz_attempts.aggregate(avg=Avg('score'))['avg'] or 0

    competency_scores = LearnerCompetency.objects.filter(learner=user).select_related('competency')
    avg_competency = competency_scores.aggregate(avg=Avg('current_score'))['avg'] or 0

    recommendations = AIRecommendation.objects.filter(
        learner=user, is_dismissed=False
    ).select_related('course', 'competency').order_by('priority')[:6]

    # Recent activity: last 5 quiz attempts
    recent_quizzes = quiz_attempts.order_by('-completed_at')[:5]

    # Pending published quizzes not yet attempted
    attempted_quiz_ids = quiz_attempts.values_list('quiz_id', flat=True)
    pending_quizzes = GeneratedQuiz.objects.filter(status='published').exclude(id__in=attempted_quiz_ids)[:5]

    # Competency gap data for chart
    gap_data = list(competency_scores.values(
        'competency__name', 'current_score', 'competency__required_score', 'gap_percentage'
    ).order_by('-gap_percentage')[:8])

    chart_labels = json.dumps([d['competency__name'][:22] for d in gap_data])
    chart_current = json.dumps([round(d['current_score'], 1) for d in gap_data])
    chart_required = json.dumps([round(d['competency__required_score'], 1) for d in gap_data])

    total_hours = sum(e.learning_hours_spent for e in enrollments)
    profile = getattr(user, 'profile', None)

    context = {
        'user': user,
        'profile': profile,
        'total_courses': total_courses,
        'completed_courses': completed_courses,
        'avg_quiz_score': round(avg_quiz_score, 1),
        'avg_competency': round(avg_competency, 1),
        'total_hours': round(total_hours, 1),
        'enrollments': enrollments[:5],
        'recommendations': recommendations,
        'recent_quizzes': recent_quizzes,
        'pending_quizzes': pending_quizzes,
        'competency_scores': competency_scores,
        'gap_data': gap_data,
        'chart_labels': chart_labels,
        'chart_current': chart_current,
        'chart_required': chart_required,
    }
    return render(request, 'dashboard/learner_dashboard.html', context)


@login_required
def admin_dashboard(request):
    from accounts.models import User, Department
    from competencies.models import LearnerCompetency, Competency
    from learning.models import CourseEnrollment, Course
    from assessments.models import QuizAttempt

    total_users = User.objects.filter(is_active=True).count()
    total_learners = User.objects.filter(role='learner', is_active=True).count()
    total_trainers = User.objects.filter(role='trainer', is_active=True).count()
    total_courses = Course.objects.filter(is_active=True).count()
    total_enrollments = CourseEnrollment.objects.count()
    completed_enrollments = CourseEnrollment.objects.filter(is_completed=True).count()

    dept_distribution = Department.objects.annotate(
        learner_count=Count('user', filter=__import__('django.db.models', fromlist=['Q']).Q(user__role='learner'))
    ).values('name', 'learner_count').order_by('-learner_count')[:8]

    avg_competency = LearnerCompetency.objects.aggregate(avg=Avg('current_score'))['avg'] or 0
    top_gaps = LearnerCompetency.objects.values('competency__name').annotate(
        avg_gap=Avg('gap_percentage')
    ).order_by('-avg_gap')[:5]

    quiz_stats = QuizAttempt.objects.filter(status='completed').aggregate(
        avg=Avg('score'), total=Count('id')
    )

    context = {
        'total_users': total_users,
        'total_learners': total_learners,
        'total_trainers': total_trainers,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'completed_enrollments': completed_enrollments,
        'completion_rate': round((completed_enrollments / total_enrollments * 100) if total_enrollments else 0, 1),
        'dept_distribution': list(dept_distribution),
        'avg_competency': round(avg_competency, 1),
        'top_gaps': list(top_gaps),
        'quiz_avg_score': round(quiz_stats['avg'] or 0, 1),
        'total_quiz_attempts': quiz_stats['total'] or 0,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
def trainer_dashboard(request):
    from assessments.models import GeneratedQuiz
    from documents.models import UploadedDocument

    user = request.user
    my_quizzes = GeneratedQuiz.objects.filter(created_by=user).order_by('-created_at')[:10]
    my_docs = UploadedDocument.objects.filter(uploader=user).order_by('-uploaded_at')[:10]
    pending_review = GeneratedQuiz.objects.filter(status='pending').count()

    context = {
        'user': user,
        'my_quizzes': my_quizzes,
        'my_docs': my_docs,
        'pending_review': pending_review,
    }
    return render(request, 'dashboard/trainer_dashboard.html', context)
