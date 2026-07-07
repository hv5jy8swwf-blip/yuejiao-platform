import os
import uuid
import shutil
from typing import List
import chromadb
from chromadb.config import Settings as ChromaSettings

from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.embedding import embed_texts, embed_query
from app.services.document_loader import load_documents_from_dir, split_chunks
from app.models.chat_models import ChatKnowledgeDoc, ChatKnowledgeChunk

CHROMA_DIR = os.path.join(settings.VECTOR_DB_PATH, "knowledge")
COLLECTION_NAME = "knowledge_chunks"


def _get_chroma_client():
    os.makedirs(CHROMA_DIR, exist_ok=True)
    return chromadb.PersistentClient(path=CHROMA_DIR, settings=ChromaSettings(anonymized_telemetry=False))


def _get_collection():
    client = _get_chroma_client()
    try:
        return client.get_collection(COLLECTION_NAME)
    except ValueError:
        return client.create_collection(COLLECTION_NAME)


def rebuild_collection():
    client = _get_chroma_client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except (ValueError, Exception):
        pass
    return client.create_collection(COLLECTION_NAME)


def import_knowledge_from_dir(dir_path: str, db: Session) -> dict:
    documents = load_documents_from_dir(dir_path)
    collection = rebuild_collection()

    total_chunks = 0
    doc_stats = []

    for doc_name, content, category in documents:
        if not content.strip():
            continue
        chunks = split_chunks(content)
        if not chunks:
            continue

        doc_entry = ChatKnowledgeDoc(
            doc_name=doc_name,
            doc_type="dir",
            category=category,
            status="已完成",
            chunk_count=len(chunks),
        )
        db.add(doc_entry)
        db.flush()

        chunk_ids = []
        chunk_texts = []
        chunk_metadatas = []
        for idx, chunk_text in enumerate(chunks):
            cid = f"chunk_{uuid.uuid4().hex[:12]}"
            chunk_ids.append(cid)
            chunk_texts.append(chunk_text)
            chunk_metadatas.append({
                "doc_id": str(doc_entry.id),
                "doc_name": doc_name,
                "category": category,
                "chunk_index": idx,
            })

            c = ChatKnowledgeChunk(
                doc_id=doc_entry.id,
                chunk_index=idx,
                content=chunk_text,
                vector_id=cid,
            )
            db.add(c)
            db.flush()

        embeddings = embed_texts(chunk_texts)
        collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunk_texts,
            metadatas=chunk_metadatas,
        )

        chunk_count = len(chunks)
        total_chunks += chunk_count
        doc_stats.append({
            "doc_name": doc_name,
            "category": category,
            "chunks": chunk_count,
        })

    db.commit()
    return {
        "total_docs": len(documents),
        "total_chunks": total_chunks,
        "docs": doc_stats,
    }


def search_knowledge(query: str, top_k: int = 5, allowed_categories: list[str] | None = None) -> List[dict]:
    try:
        collection = _get_collection()
        query_embedding = embed_query(query)
        where_filter = None
        if allowed_categories:
            where_filter = {"category": {"$in": allowed_categories}}
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k * 3 if allowed_categories else top_k,
            where=where_filter,
        )
        if not results["ids"] or not results["ids"][0]:
            return []
        chunks = []
        for i in range(len(results["ids"][0])):
            cat = results["metadatas"][0][i].get("category", "")
            if allowed_categories and cat not in allowed_categories:
                continue
            chunks.append({
                "doc_name": results["metadatas"][0][i].get("doc_name", ""),
                "category": cat,
                "content": results["documents"][0][i],
                "score": 1 - results["distances"][0][i] if results.get("distances") else None,
            })
            if len(chunks) >= top_k:
                break
        return chunks
    except (ValueError, Exception):
        return []


def get_knowledge_context(query: str, max_chars: int = 3000, allowed_categories: list[str] | None = None) -> str:
    chunks = search_knowledge(query, top_k=5, allowed_categories=allowed_categories)
    if not chunks:
        return ""
    parts = []
    total = 0
    for c in chunks:
        text = c["content"]
        if total + len(text) > max_chars:
            break
        parts.append(f"[来自 {c['category']}/{c['doc_name']}]\n{text}")
        total += len(text)
    return "\n\n".join(parts)


def get_collection_stats() -> dict:
    try:
        collection = _get_collection()
        count = collection.count()
        return {"chunk_count": count}
    except (ValueError, Exception):
        return {"chunk_count": 0}
