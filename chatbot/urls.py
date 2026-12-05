from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.chatbot_home, name='home'),
    path('new/', views.new_conversation, name='new_conversation'),
    path('send/', views.send_message, name='send_message'),
    path('<int:pk>/delete/', views.delete_conversation, name='delete'),
]
