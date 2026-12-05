from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.learner_analytics, name='learner'),
    path('admin/', views.admin_analytics, name='admin'),
]
