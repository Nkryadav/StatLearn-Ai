from django.urls import path
from . import views

app_name = 'ai_engine'

urlpatterns = [
    path('generate-mcq/', views.generate_mcq_api, name='generate_mcq'),
    path('chat/', views.chat_api, name='chat'),
]
