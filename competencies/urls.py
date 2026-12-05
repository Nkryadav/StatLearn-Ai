from django.urls import path
from . import views

app_name = 'competencies'

urlpatterns = [
    path('', views.competency_list, name='list'),
    path('gap-analysis/', views.gap_analysis, name='gap_analysis'),
    path('assessments/', views.assessment_list, name='assessment_list'),
    path('<int:competency_id>/generate-ai/', views.generate_ai_assessment, name='generate_ai'),
    path('assessments/<int:pk>/take/', views.take_assessment, name='take'),
    path('assessments/result/<int:pk>/', views.assessment_result, name='assessment_result'),
]
