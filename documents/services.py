"""
Document text extraction service.
Supports: PDF (PyMuPDF), DOCX (python-docx), PPTX (python-pptx), TXT
"""
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def extract_text(file_path: str, file_type: str) -> dict:
    """
    Extract text from document.
    Returns: {text, page_count, word_count, error}
    """
    try:
        file_type = file_type.lower().strip('.')
        path = Path(file_path)

        if not path.exists():
            return {'text': '', 'page_count': 0, 'word_count': 0, 'error': 'File not found'}

        if file_type == 'pdf':
            return _extract_pdf(str(path))
        elif file_type in ('docx', 'doc'):
            return _extract_docx(str(path))
        elif file_type in ('pptx', 'ppt'):
            return _extract_pptx(str(path))
        elif file_type == 'txt':
            return _extract_txt(str(path))
        else:
            return {'text': '', 'page_count': 0, 'word_count': 0, 'error': f'Unsupported file type: {file_type}'}

    except Exception as e:
        logger.error(f"Text extraction error for {file_path}: {e}")
        return {'text': '', 'page_count': 0, 'word_count': 0, 'error': str(e)}


def _extract_pdf(path: str) -> dict:
    import fitz  # PyMuPDF
    text_parts = []
    doc = fitz.open(path)
    for page in doc:
        text_parts.append(page.get_text())
    doc.close()
    full_text = '\n'.join(text_parts)
    return {
        'text': full_text,
        'page_count': len(text_parts),
        'word_count': len(full_text.split()),
        'error': ''
    }


def _extract_docx(path: str) -> dict:
    from docx import Document
    doc = Document(path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    full_text = '\n'.join(paragraphs)
    return {
        'text': full_text,
        'page_count': 1,  # DOCX doesn't have discrete pages
        'word_count': len(full_text.split()),
        'error': ''
    }


def _extract_pptx(path: str) -> dict:
    from pptx import Presentation
    prs = Presentation(path)
    slide_texts = []
    for slide in prs.slides:
        texts = []
        for shape in slide.shapes:
            if hasattr(shape, 'text') and shape.text.strip():
                texts.append(shape.text)
        slide_texts.append('\n'.join(texts))
    full_text = '\n\n'.join(slide_texts)
    return {
        'text': full_text,
        'page_count': len(prs.slides),
        'word_count': len(full_text.split()),
        'error': ''
    }


def _extract_txt(path: str) -> dict:
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        text = f.read()
    return {
        'text': text,
        'page_count': 1,
        'word_count': len(text.split()),
        'error': ''
    }


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """Split text into overlapping chunks for RAG processing."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = ' '.join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks
