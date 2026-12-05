from django.urls import path
from . import views

app_name = 'learning'

urlpatterns = [
    path('', views.course_catalog, name='catalog'),
    path('import-youtube/', views.import_youtube_playlist, name='import_youtube'),
    path('courses/<int:pk>/', views.course_detail, name='detail'),
    path('courses/<int:pk>/enroll/', views.enroll_course, name='enroll'),
    path('enrollment/<int:pk>/progress/', views.update_progress, name='update_progress'),
    path('enrollment/<int:pk>/auto-progress/', views.auto_update_progress, name='auto_progress'),
    path('my-courses/', views.my_courses, name='my_courses'),
    path('recommendations/', views.recommendations, name='recommendations'),
    path('roadmap/', views.learning_roadmap, name='roadmap'),
]
