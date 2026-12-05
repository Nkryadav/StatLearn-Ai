from django.urls import path
from . import dashboard_views

app_name = 'dashboard'

urlpatterns = [
    path('', dashboard_views.home, name='home'),
    path('admin/', dashboard_views.admin_dashboard, name='admin'),
    path('trainer/', dashboard_views.trainer_dashboard, name='trainer'),
]
