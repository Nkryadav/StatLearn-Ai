"""Documents views: upload, process, list."""
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from .models import UploadedDocument
from .services import extract_text


ALLOWED_TYPES = {'pdf', 'docx', 'pptx', 'txt'}


@login_required
def upload_document(request):
    if request.method == 'POST':
        file = request.FILES.get('file')
        title = request.POST.get('title', '').strip()

        if not file:
            messages.error(request, 'Please select a file to upload.')
            return redirect('documents:upload')

        ext = file.name.rsplit('.', 1)[-1].lower()
        if ext not in ALLOWED_TYPES:
            messages.error(request, f'Unsupported file type: .{ext}. Allowed: PDF, DOCX, PPTX, TXT')
            return redirect('documents:upload')

        size_mb = file.size / (1024 * 1024)
        if size_mb > settings.MAX_DOCUMENT_SIZE_MB:
            messages.error(request, f'File too large ({size_mb:.1f} MB). Max: {settings.MAX_DOCUMENT_SIZE_MB} MB')
            return redirect('documents:upload')

        doc = UploadedDocument.objects.create(
            uploader=request.user,
            title=title or file.name,
            file=file,
            file_type=ext,
            file_size_kb=file.size / 1024,
            status=UploadedDocument.STATUS_PROCESSING,
        )

        # Extract text synchronously (async task in production)
        result = extract_text(doc.file.path, ext)
        doc.extracted_text = result['text']
        doc.page_count = result['page_count']
        doc.word_count = result['word_count']
        doc.error_message = result['error']
        doc.status = UploadedDocument.STATUS_READY if not result['error'] else UploadedDocument.STATUS_FAILED
        doc.processed_at = timezone.now()
        doc.save()

        if doc.status == UploadedDocument.STATUS_READY:
            from ai_engine.rag import build_document_index
            build_document_index(doc.pk, doc.title, doc.extracted_text)
            messages.success(request, f'"{doc.title}" uploaded and processed successfully ({doc.word_count} words extracted).')
        else:
            messages.warning(request, f'File uploaded but text extraction had an issue: {doc.error_message}')

        return redirect('documents:list')

    # GET
    documents = UploadedDocument.objects.filter(uploader=request.user).order_by('-uploaded_at')
    return render(request, 'documents/upload.html', {'documents': documents})


@login_required
def document_list(request):
    if request.user.is_admin_user or request.user.is_staff:
        documents = UploadedDocument.objects.all().select_related('uploader').order_by('-uploaded_at')
    else:
        documents = UploadedDocument.objects.filter(uploader=request.user).order_by('-uploaded_at')
    return render(request, 'documents/list.html', {'documents': documents})


@login_required
def document_detail(request, pk):
    doc = get_object_or_404(UploadedDocument, pk=pk)
    if not (request.user == doc.uploader or request.user.is_admin_user or request.user.is_staff):
        messages.error(request, 'Access denied.')
        return redirect('documents:list')
    return render(request, 'documents/detail.html', {'document': doc})


@login_required
def delete_document(request, pk):
    doc = get_object_or_404(UploadedDocument, pk=pk, uploader=request.user)
    if request.method == 'POST':
        title = doc.title
        if doc.file and os.path.exists(doc.file.path):
            os.remove(doc.file.path)
        doc.delete()
        messages.success(request, f'"{title}" deleted.')
    return redirect('documents:list')
