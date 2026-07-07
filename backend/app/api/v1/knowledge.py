from fastapi import APIRouter, Depends, HTTPException, Body, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
import os
import uuid

from app.db.base import get_db
from app.core.security import require_user_id
from app.core.permissions import require_permissions
from app.core.config import settings
from app.schemas.common import Response
from app.services.knowledge_service import (
    import_knowledge_from_dir, search_knowledge, get_collection_stats,
)
from app.services.document_loader import parse_file, split_chunks
from app.services.embedding import embed_texts
from app.models.chat_models import ChatKnowledgeDoc, ChatKnowledgeChunk
import chromadb
from chromadb.config import Settings as ChromaSettings

router = APIRouter(prefix="/knowledge", tags=["知识库管理"])


@router.post("/import", response_model=Response)
def import_knowledge(data: dict = Body(...), db: Session = Depends(get_db),
                     uid: int = Depends(require_permissions("chat:knowledge:list"))):
    dir_path = data.get("dir_path")
    import os
    if not dir_path or not os.path.isdir(dir_path):
        raise HTTPException(status_code=400, detail="目录不存在")
    result = import_knowledge_from_dir(dir_path, db)
    return Response(data=result, message=f"共导入 {result['total_docs']} 个文档，{result['total_chunks']} 个片段")


@router.get("/search", response_model=Response)
def search(query: str, top_k: int = 5):
    results = search_knowledge(query, top_k)
    return Response(data={"results": results})


@router.get("/stats", response_model=Response)
def stats():
    stats_data = get_collection_stats()
    return Response(data=stats_data)


@router.get("/docs", response_model=Response)
def list_docs(page: int = 1, page_size: int = 20, category: Optional[str] = None,
              db: Session = Depends(get_db)):
    q = db.query(ChatKnowledgeDoc).filter(ChatKnowledgeDoc.is_deleted == 0)
    if category:
        q = q.filter(ChatKnowledgeDoc.category == category)
    total = q.count()
    docs = q.order_by(ChatKnowledgeDoc.create_time.desc()).offset(
        (page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": d.id, "doc_name": d.doc_name, "doc_type": d.doc_type,
        "category": d.category, "chunk_count": d.chunk_count, "status": d.status,
        "create_time": d.create_time.isoformat() if d.create_time else None,
    } for d in docs]})


@router.delete("/docs/{doc_id}", response_model=Response)
def delete_doc(doc_id: int, db: Session = Depends(get_db),
               uid: int = Depends(require_permissions("chat:knowledge:list"))):
    doc = db.query(ChatKnowledgeDoc).filter(ChatKnowledgeDoc.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    db.query(ChatKnowledgeChunk).filter(ChatKnowledgeChunk.doc_id == doc_id).delete()
    doc.is_deleted = 1
    db.commit()
    return Response(message="删除成功")


@router.post("/docs/upload", response_model=Response)
async def upload_doc(file: UploadFile = File(...), category: str = Form(...),
                     db: Session = Depends(get_db), uid: int = Depends(require_permissions("chat:knowledge:list"))):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in (".txt", ".md", ".docx", ".pdf", ".xlsx"):
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {ext}")
    save_name = f"{uuid.uuid4().hex}{ext}"
    save_path = os.path.join(settings.UPLOAD_DIR, save_name)
    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    doc_name, doc_text = parse_file(save_path)
    if not doc_text.strip():
        raise HTTPException(status_code=400, detail="文件内容为空或无法解析")
    chunks = split_chunks(doc_text)
    if not chunks:
        raise HTTPException(status_code=400, detail="无法从文件中提取有效内容")

    doc_entry = ChatKnowledgeDoc(
        doc_name=doc_name or file.filename, doc_type=ext.lstrip("."),
        category=category, file_url=f"/uploads/{save_name}",
        status="已完成", chunk_count=len(chunks), create_by=uid,
    )
    db.add(doc_entry)
    db.flush()

    chroma_dir = os.path.join(settings.VECTOR_DB_PATH, "knowledge")
    os.makedirs(chroma_dir, exist_ok=True)
    client = chromadb.PersistentClient(path=chroma_dir, settings=ChromaSettings(anonymized_telemetry=False))
    try:
        collection = client.get_collection("knowledge_chunks")
    except ValueError:
        collection = client.create_collection("knowledge_chunks")

    chunk_ids = []
    chunk_texts = []
    chunk_metadatas = []
    for idx, chunk_text in enumerate(chunks):
        cid = f"chunk_{uuid.uuid4().hex[:12]}"
        chunk_ids.append(cid)
        chunk_texts.append(chunk_text)
        chunk_metadatas.append({
            "doc_id": str(doc_entry.id), "doc_name": doc_entry.doc_name,
            "category": category, "chunk_index": idx,
        })
        c = ChatKnowledgeChunk(doc_id=doc_entry.id, chunk_index=idx, content=chunk_text, vector_id=cid)
        db.add(c)

    embeddings = embed_texts(chunk_texts)
    collection.add(ids=chunk_ids, embeddings=embeddings, documents=chunk_texts, metadatas=chunk_metadatas)
    db.commit()

    return Response(data={"doc_id": doc_entry.id, "doc_name": doc_entry.doc_name, "chunk_count": len(chunks)}, message="上传成功")
