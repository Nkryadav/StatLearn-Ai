"""Chatbot views: conversation management and message sending."""
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.conf import settings
from .models import ChatConversation, ChatMessage
from documents.models import UploadedDocument


@login_required
def chatbot_home(request):
    conversations = ChatConversation.objects.filter(user=request.user).order_by('-updated_at')[:10]
    documents = UploadedDocument.objects.filter(
        uploader=request.user, status='ready'
    ).order_by('-uploaded_at')[:20]

    # Create a new conversation or get latest
    conversation_id = request.GET.get('conversation')
    if conversation_id:
        conversation = get_object_or_404(ChatConversation, pk=conversation_id, user=request.user)
    else:
        conversation = conversations.first()

    messages_list = []
    if conversation:
        messages_list = conversation.messages.all().order_by('created_at')

    return render(request, 'chatbot/chat.html', {
        'conversations': conversations,
        'current_conversation': conversation,
        'messages': messages_list,
        'documents': documents,
        'ai_demo_mode': settings.AI_DEMO_MODE,
    })


@login_required
def new_conversation(request):
    if request.method == 'POST':
        title = request.POST.get('title', 'New Conversation')
        doc_id = request.POST.get('document_id')
        doc = None
        if doc_id:
            try:
                doc = UploadedDocument.objects.get(pk=doc_id, uploader=request.user, status='ready')
            except UploadedDocument.DoesNotExist:
                pass
        conversation = ChatConversation.objects.create(
            user=request.user,
            title=title,
            context_document=doc,
        )
        return redirect(f"{reverse('chatbot:home')}?conversation={conversation.pk}")
    return redirect('chatbot:home')


@login_required
@require_POST
def send_message(request):
    """AJAX endpoint to send a message and get AI response."""
    try:
        data = json.loads(request.body)
        message_text = data.get('message', '').strip()
        conversation_id = data.get('conversation_id')

        if not message_text:
            return JsonResponse({'error': 'Empty message'}, status=400)

        # Get or create conversation
        if conversation_id:
            conversation = get_object_or_404(ChatConversation, pk=conversation_id, user=request.user)
        else:
            conversation = ChatConversation.objects.create(
                user=request.user,
                title=message_text[:50],
            )

        # Save user message
        ChatMessage.objects.create(
            conversation=conversation,
            role='user',
            content=message_text,
        )

        # Build history for context
        history = list(
            conversation.messages.order_by('-created_at')[:10].values('role', 'content')
        )
        history.reverse()

        # Retrieve relevant document chunks via LangChain + FAISS RAG
        context_text = ''
        sources = []
        from ai_engine.rag import retrieve_relevant_chunks
        if conversation.context_document:
            target_docs = [conversation.context_document]
        else:
            target_docs = list(UploadedDocument.objects.filter(uploader=request.user, status='ready')[:5])

        if target_docs:
            chunks = retrieve_relevant_chunks(message_text, target_docs, top_k=4)
            if chunks:
                context_text = '\n\n---\n\n'.join(
                    f"[Source: {c['title']} | Chunk #{c['chunk_id']}]\n{c['text']}"
                    for c in chunks
                )
                sources = [
                    f"{c['title']} (Section {c['chunk_id']})"
                    for c in chunks
                ]

        from ai_engine.services import chat_with_ai
        result = chat_with_ai(message_text, context_text, history, sources=sources)

        # Save AI response
        ai_msg = ChatMessage.objects.create(
            conversation=conversation,
            role='assistant',
            content=result['response'],
            sources=result.get('sources', []),
            is_demo=result.get('is_demo', False),
        )

        # Update conversation
        conversation.title = message_text[:50] if conversation.title == 'New Conversation' else conversation.title
        conversation.save()

        return JsonResponse({
            'success': True,
            'response': result['response'],
            'is_demo': result.get('is_demo', False),
            'conversation_id': conversation.pk,
            'sources': result.get('sources', []),
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def delete_conversation(request, pk):
    conversation = get_object_or_404(ChatConversation, pk=pk, user=request.user)
    if request.method == 'POST':
        conversation.delete()
    return redirect('chatbot:home')
