from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.conf import settings
import json


@login_required
@require_POST
def generate_mcq_api(request):
    """API: Generate MCQs from text."""
    from .services import generate_mcqs
    try:
        data = json.loads(request.body)
        text = data.get('text', '')
        num = int(data.get('num_questions', 10))
        difficulty = data.get('difficulty', 'medium')
        topic = data.get('topic', '')
        questions = generate_mcqs(text, num, difficulty, topic)
        return JsonResponse({'success': True, 'questions': questions, 'demo': settings.AI_DEMO_MODE})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@require_POST
def chat_api(request):
    """API: Chat with Gemini."""
    from .services import chat_with_ai
    try:
        data = json.loads(request.body)
        message = data.get('message', '')
        context = data.get('context', '')
        history = data.get('history', [])
        result = chat_with_ai(message, context, history)
        return JsonResponse({'success': True, **result})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)
