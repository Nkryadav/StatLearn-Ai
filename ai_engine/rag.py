"""
RAG Engine — LangChain text splitter + FAISS vector store + Gemini embeddings.
Builds per-document FAISS indexes under media/faiss_indexes/ and retrieves
relevant chunks with source references.
"""
import json
import logging
import re
from pathlib import Path

import numpy as np
from django.conf import settings

logger = logging.getLogger(__name__)

INDEX_ROOT = Path(settings.MEDIA_ROOT) / 'faiss_indexes'


def split_document_text(text: str, chunk_size: int = 900, chunk_overlap: int = 150) -> list[str]:
    """Split document text into overlapping chunks using LangChain RecursiveCharacterTextSplitter."""
    if not text or not text.strip():
        return []
    try:
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=['\n\n', '\n', '. ', ' ', ''],
        )
        chunks = splitter.split_text(text)
        return [c.strip() for c in chunks if c.strip()]
    except Exception as e:
        logger.warning(f"LangChain splitter fallback: {e}")
        words = text.split()
        step = max(1, chunk_size // 6 - chunk_overlap // 6)
        size = max(50, chunk_size // 6)
        return [' '.join(words[i:i + size]) for i in range(0, len(words), step)]


def build_document_index(doc_id: int, title: str, text: str) -> bool:
    """Create and persist a FAISS index + chunk metadata for an UploadedDocument."""
    chunks = split_document_text(text)
    if not chunks:
        return False

    doc_dir = INDEX_ROOT / f'doc_{doc_id}'
    doc_dir.mkdir(parents=True, exist_ok=True)
    meta_path = doc_dir / 'chunks.json'

    meta = [
        {'chunk_id': idx + 1, 'document_id': doc_id, 'title': title, 'text': chunk}
        for idx, chunk in enumerate(chunks)
    ]
    meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding='utf-8')

    try:
        import faiss
        from .services import embed_texts

        vectors = embed_texts(chunks)
        if not vectors:
            return False

        arr = np.array(vectors, dtype='float32')
        faiss.normalize_L2(arr)
        index = faiss.IndexFlatIP(arr.shape[1])
        index.add(arr)
        faiss.write_index(index, str(doc_dir / 'index.faiss'))
        return True
    except Exception as e:
        logger.warning(f"FAISS indexing failed for doc {doc_id} (keyword fallback remains available): {e}")
        return False


def retrieve_relevant_chunks(query: str, documents, top_k: int = 4) -> list[dict]:
    """
    Retrieve top_k relevant chunks across the given UploadedDocument queryset/list.
    Uses FAISS + Gemini embeddings when indexed, with keyword-scoring fallback.
    """
    results = []
    docs = list(documents)
    if not docs or not query.strip():
        return []

    # Try FAISS semantic retrieval per document
    try:
        import faiss
        from .services import embed_texts

        q_vecs = embed_texts([query])
        if q_vecs:
            q_arr = np.array(q_vecs, dtype='float32')
            faiss.normalize_L2(q_arr)

            for doc in docs:
                doc_dir = INDEX_ROOT / f'doc_{doc.pk}'
                index_file = doc_dir / 'index.faiss'
                meta_file = doc_dir / 'chunks.json'

                if not index_file.exists() and doc.extracted_text:
                    build_document_index(doc.pk, doc.title, doc.extracted_text)

                if index_file.exists() and meta_file.exists():
                    index = faiss.read_index(str(index_file))
                    chunks_meta = json.loads(meta_file.read_text(encoding='utf-8'))
                    k = min(top_k, len(chunks_meta))
                    if k > 0:
                        scores, indices = index.search(q_arr, k)
                        for score, idx in zip(scores[0], indices[0]):
                            if 0 <= idx < len(chunks_meta):
                                item = dict(chunks_meta[idx])
                                item['score'] = float(score)
                                results.append(item)

            if results:
                results.sort(key=lambda x: x['score'], reverse=True)
                return results[:top_k]
    except Exception as e:
        logger.warning(f"FAISS search fallback to keyword overlap: {e}")

    # Keyword-overlap fallback across chunks
    q_terms = set(re.findall(r'\w+', query.lower()))
    scored = []
    for doc in docs:
        if not doc.extracted_text:
            continue
        chunks = split_document_text(doc.extracted_text)
        for idx, chunk in enumerate(chunks):
            c_terms = set(re.findall(r'\w+', chunk.lower()))
            overlap = len(q_terms & c_terms)
            scored.append({
                'chunk_id': idx + 1,
                'document_id': doc.pk,
                'title': doc.title,
                'text': chunk,
                'score': float(overlap),
            })

    scored.sort(key=lambda x: x['score'], reverse=True)
    return scored[:top_k]
