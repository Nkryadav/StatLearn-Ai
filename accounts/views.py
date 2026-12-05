"""Accounts views: register, login, logout, profile, dashboard redirect."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count
from .forms import RegisterForm, LoginForm, ProfileUpdateForm
from .models import User, UserProfile


def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    features = [
        {'icon': 'bi-graph-up-arrow', 'title': 'AI Competency Gap Analysis', 'description': 'Identify your skill gaps across 12+ statistical competency domains with AI-powered assessment and personalized reports.'},
        {'icon': 'bi-stars', 'title': 'Personalized Recommendations', 'description': 'Get tailored course suggestions based on your unique competency profile, role, and learning history.'},
        {'icon': 'bi-magic', 'title': 'AI Quiz Generator', 'description': 'Upload PDF, DOCX, or PPTX documents and instantly generate high-quality MCQs using Google Gemini AI.'},
        {'icon': 'bi-chat-dots', 'title': 'RAG-Powered Chatbot', 'description': 'Ask complex statistical questions and get answers grounded in your uploaded learning materials.'},
        {'icon': 'bi-globe', 'title': 'iGOT Karmayogi Integration', 'description': 'Discover and access courses from India\'s national learning platform, mapped to your competency gaps.'},
        {'icon': 'bi-bar-chart', 'title': 'Performance Analytics', 'description': 'Track your progress with interactive charts — quiz scores, competency improvements, and learning hours.'},
    ]
    return render(request, 'landing.html', {'features': features})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Welcome to StatLearn AI, {user.get_full_name()}!')
        return redirect('dashboard:home')
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'Welcome back, {user.get_full_name()}!')
        return redirect(request.GET.get('next', 'dashboard:home'))
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:landing')


@login_required
def profile_view(request):
    user = request.user
    profile, _ = UserProfile.objects.get_or_create(user=user)

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            user.first_name = request.POST.get('first_name', user.first_name)
            user.last_name = request.POST.get('last_name', user.last_name)
            user.email = request.POST.get('email', user.email)
            user.save()
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
    else:
        initial = {'first_name': user.first_name, 'last_name': user.last_name, 'email': user.email}
        form = ProfileUpdateForm(instance=profile, initial=initial)

    from competencies.models import LearnerCompetency
    from assessments.models import QuizAttempt
    competency_scores = LearnerCompetency.objects.filter(learner=user)
    quiz_attempts = QuizAttempt.objects.filter(learner=user, status='completed')
    avg_quiz_score = quiz_attempts.aggregate(avg=Avg('score'))['avg'] or 0

    context = {
        'form': form,
        'profile': profile,
        'competency_scores': competency_scores,
        'avg_quiz_score': round(avg_quiz_score, 1),
        'total_quiz_attempts': quiz_attempts.count(),
    }
    return render(request, 'accounts/profile.html', context)
