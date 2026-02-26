"""Pydantic models for chat and knowledge base API.

Single Responsibility: data contracts only.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Knowledge Base
# ---------------------------------------------------------------------------

class KnowledgeBaseCreate(BaseModel):
    name: str = Field(..., min_length=1)
    description: str = ""
    urls: list[str] = Field(default_factory=list)


class KnowledgeBaseResponse(BaseModel):
    id: int
    name: str
    description: str
    created_at: datetime
    files: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------

class ChatCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    knowledge_base_ids: list[int] = Field(..., min_length=1)


class ChatResponse(BaseModel):
    id: int
    title: str
    knowledge_base_ids: list[int]
    created_at: datetime


# ---------------------------------------------------------------------------
# Messages
# ---------------------------------------------------------------------------

class MessageResponse(BaseModel):
    id: int
    role: str  # "user" | "assistant"
    content: str
    created_at: datetime


class ChatDetailResponse(BaseModel):
    id: int
    title: str
    knowledge_base_ids: list[int]
    messages: list[MessageResponse]
    created_at: datetime


class MessageItem(BaseModel):
    role: str
    content: str


class SendMessageRequest(BaseModel):
    # Vercel AI SDK sends the full conversation array
    messages: list[MessageItem]
