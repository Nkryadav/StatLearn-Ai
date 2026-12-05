from django.contrib import admin
from .models import UploadedDocument


@admin.register(UploadedDocument)
class UploadedDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'file_type', 'status', 'word_count', 'uploader', 'uploaded_at')
    list_filter = ('status', 'file_type')
    search_fields = ('title', 'uploader__username')
    readonly_fields = ('extracted_text', 'page_count', 'word_count', 'processed_at')
