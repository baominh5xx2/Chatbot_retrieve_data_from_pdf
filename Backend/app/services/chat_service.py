"""Chat service: in-memory store + RAG answer generation.

In production replace the in-memory dicts with a real database (SQLite/Postgres).
Single Responsibility: business logic only — no HTTP concerns here.
"""

from __future__ import annotations

from datetime import datetime, timezone

from app.services.agent_service.chain import RagAgentBuilder, ask_llm
from app.services.agent_service.embedding import VectorStoreRepository
from app.services.agent_service.indexing import IndexingPipeline


# ---------------------------------------------------------------------------
# Simple in-memory stores (replace with DB for production)
# ---------------------------------------------------------------------------

_kb_store: dict[int, dict] = {}          # id → KnowledgeBase dict
_chat_store: dict[int, dict] = {}        # id → Chat dict
_message_store: dict[int, list[dict]] = {}  # chat_id → [Message]
_next_kb_id = 1
_next_chat_id = 1
_next_msg_id = 1


def _now() -> datetime:
    return datetime.now(tz=timezone.utc)


# ---------------------------------------------------------------------------
# Knowledge Base operations
# ---------------------------------------------------------------------------

def create_knowledge_base(name: str, description: str, urls: list[str]) -> dict:
    global _next_kb_id
    kb_id = _next_kb_id
    _next_kb_id += 1

    # Index documents if URLs were provided
    if urls:
        pipeline = IndexingPipeline()
        vector_store, _ = pipeline.run(urls, kb_id=kb_id)
    else:
        vector_store = None

    kb = {
        "id": kb_id,
        "name": name,
        "description": description,
        "urls": urls,
        "created_at": _now(),
        "files": [],
    }
    _kb_store[kb_id] = kb
    return kb


def add_pdf_to_knowledge_base(kb_id: int, pdf_path: str) -> dict:
    kb = get_knowledge_base(kb_id)
    if kb is None:
        raise ValueError("Knowledge base not found")

    pipeline = IndexingPipeline()
    pipeline.run_pdfs([pdf_path], kb_id=kb_id)

    kb.setdefault("files", []).append(pdf_path)
    return kb


def list_knowledge_bases() -> list[dict]:
    return list(_kb_store.values())


def get_knowledge_base(kb_id: int) -> dict | None:
    return _kb_store.get(kb_id)


# ---------------------------------------------------------------------------
# Chat operations
# ---------------------------------------------------------------------------

def create_chat(title: str, knowledge_base_ids: list[int]) -> dict:
    global _next_chat_id
    chat_id = _next_chat_id
    _next_chat_id += 1
    chat = {
        "id": chat_id,
        "title": title,
        "knowledge_base_ids": knowledge_base_ids,
        "created_at": _now(),
    }
    _chat_store[chat_id] = chat
    _message_store[chat_id] = []
    return chat


def list_chats() -> list[dict]:
    # Return newest first
    return sorted(_chat_store.values(), key=lambda c: c["created_at"], reverse=True)


def get_chat(chat_id: int) -> dict | None:
    return _chat_store.get(chat_id)


def get_chat_with_messages(chat_id: int) -> dict | None:
    chat = _chat_store.get(chat_id)
    if chat is None:
        return None
    return {**chat, "messages": _message_store.get(chat_id, [])}


# ---------------------------------------------------------------------------
# Message operations
# ---------------------------------------------------------------------------

def _add_message(chat_id: int, role: str, content: str) -> dict:
    global _next_msg_id
    msg = {
        "id": _next_msg_id,
        "role": role,
        "content": content,
        "created_at": _now(),
    }
    _next_msg_id += 1
    _message_store.setdefault(chat_id, []).append(msg)
    return msg


def send_message(chat_id: int, user_message: str) -> dict:
    """Persist the user message, call the RAG agent, persist the reply."""
    _add_message(chat_id, "user", user_message)

    # Load vector store and answer with per-chat session memory
    store = VectorStoreRepository().load()
    agent = RagAgentBuilder(vector_store=store).build()

    from app.services.agent_service.config import get_rag_config  # noqa: PLC0415
    cfg = get_rag_config()
    invoke_input: dict = {"messages": [{"role": "user", "content": user_message}]}
    invoke_cfg: dict = {}
    if cfg.memory.enabled:
        invoke_cfg["configurable"] = {"session_id": str(chat_id)}

    result = agent.invoke(invoke_input, config=invoke_cfg)
    answer: str = result.get("output", str(result))

    return _add_message(chat_id, "assistant", answer)
