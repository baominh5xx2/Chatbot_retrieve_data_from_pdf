"""FastAPI router for knowledge base endpoints."""

from __future__ import annotations

import os
import shutil

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.models.api import KnowledgeBaseCreate, KnowledgeBaseResponse
from app.services.chat_service import (
    create_knowledge_base,
    get_knowledge_base,
    list_knowledge_bases,
)

router = APIRouter(prefix="/api/knowledge-base", tags=["knowledge-base"])


@router.get("", response_model=list[KnowledgeBaseResponse])
def list_kbs():
    """Return all knowledge bases."""
    return list_knowledge_bases()


@router.post("", response_model=KnowledgeBaseResponse, status_code=201)
def create_kb(payload: KnowledgeBaseCreate):
    """Create a knowledge base and (optionally) index URLs into Chroma."""
    return create_knowledge_base(payload.name, payload.description, payload.urls)


@router.get("/{kb_id}", response_model=KnowledgeBaseResponse)
def get_kb(kb_id: int):
    kb = get_knowledge_base(kb_id)
    if kb is None:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    return kb


@router.post("/{kb_id}/documents", response_model=KnowledgeBaseResponse)
async def upload_document(kb_id: int, file: UploadFile = File(...)):
    """Upload a PDF document to the knowledge base."""
    kb = get_knowledge_base(kb_id)
    if kb is None:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    upload_dir = "data/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        from app.services.chat_service import add_pdf_to_knowledge_base
        updated_kb = add_pdf_to_knowledge_base(kb_id, file_path)
        return updated_kb
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

