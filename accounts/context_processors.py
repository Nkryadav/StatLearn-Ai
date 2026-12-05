"""Global template context processors for StatLearn AI."""
from django.conf import settings


def ai_and_igot_flags(request):
    return {
        'AI_DEMO_MODE': getattr(settings, 'AI_DEMO_MODE', True),
        'IGOT_DEMO_MODE': getattr(settings, 'IGOT_DEMO_MODE', True),
    }
