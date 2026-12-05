"""statlearn_ai URL Configuration"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls', namespace='accounts')),
    path('dashboard/', include('accounts.dashboard_urls', namespace='dashboard')),
    path('competencies/', include('competencies.urls', namespace='competencies')),
    path('learning/', include('learning.urls', namespace='learning')),
    path('assessments/', include('assessments.urls', namespace='assessments')),
    path('documents/', include('documents.urls', namespace='documents')),
    path('chatbot/', include('chatbot.urls', namespace='chatbot')),
    path('igot/', include('igot_integration.urls', namespace='igot')),
    path('analytics/', include('analytics.urls', namespace='analytics')),
    # API endpoints
    path('api/ai/', include('ai_engine.urls', namespace='ai_engine')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
