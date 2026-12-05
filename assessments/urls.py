from django.urls import path
from . import views

app_name = 'assessments'

urlpatterns = [
    path('', views.quiz_list, name='quiz_list'),
    path('generate/', views.quiz_generator, name='generator'),
    path('<int:pk>/review/', views.quiz_review, name='quiz_review'),
    path('<int:pk>/attempt/', views.attempt_quiz, name='attempt'),
    path('result/<int:pk>/', views.quiz_result, name='quiz_result'),
    path('history/', views.quiz_history, name='history'),
]
