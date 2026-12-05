from django.urls import path
from . import views

app_name = 'igot'

urlpatterns = [
    path('', views.igot_courses, name='courses'),
    path('sync/', views.igot_sync_catalog, name='sync'),
    path('<int:pk>/', views.igot_course_detail, name='detail'),
]
