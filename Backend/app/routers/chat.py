"""FastAPI router for chat and message endpoints.

Endpoints expected by the frontend:
  GET    /api/chat                           — list chats (newest first)
  POST   /api/chat                           — create chat
  GET    /api/chat/{id}                      — get chat with messages
  POST   /api/chat/{id}/messages             — send message → SSE stream
"""

from __future__ import annotations

import json

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

from app.models.api import (
    ChatCreate,
    ChatDetailResponse,
    ChatResponse,
    SendMessageRequest,
)
from app.services.agent_service.config import get_rag_config
from app.services.agent_service.embedding import VectorStoreRepository
from app.services.agent_service.llm_provider.openai import OpenAIProvider
from app.services.agent_service.retrieve_method.similarity_search import SimilarityRetriever
from app.services.chat_service import (
    create_chat,
    get_chat,
    get_chat_with_messages,
    list_chats,
    send_message,
)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("", response_model=list[ChatResponse])
def list_all_chats():
    """Return all chats, newest first."""
    return list_chats()


@router.post("", response_model=ChatResponse, status_code=201)
def create_new_chat(payload: ChatCreate):
    """Create a new chat session."""
    return create_chat(payload.title, payload.knowledge_base_ids)


@router.get("/{chat_id}", response_model=ChatDetailResponse)
def get_chat_detail(chat_id: int):
    """Return a chat with all its messages."""
    chat = get_chat_with_messages(chat_id)
    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return chat


@router.post("/{chat_id}/messages")
async def post_message(chat_id: int, payload: SendMessageRequest):
    """Send a user message and stream back the assistant reply (SSE).

    When ``streaming: true`` in agent_config.yaml the response is produced
    token-by-token. When ``streaming: false`` (or the model does not support
    it) the full response is emitted as a single chunk.

    The ``ai/react`` ``useChat`` hook expects SSE chunks of the form:
        data: <token>\\n\\n
    followed by a final:
        data: [DONE]\\n\\n
    """
    chat = get_chat(chat_id)
    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")

    cfg = get_rag_config()
    provider = OpenAIProvider()
    model = provider.get_chat_model()  # picks up streaming + max_tokens from config

    user_msg = payload.messages[-1].content

    if cfg.model.streaming:
        # --- Real token-by-token streaming ---
        from app.services.chat_service import _add_message  # noqa: PLC0415

        _add_message(chat_id, "user", user_msg)

        async def token_stream():
            full_reply = []
            # Build context via retriever
            try:
                store = VectorStoreRepository().load()
                kb_ids = chat.get("knowledge_base_ids", [])
                search_filter = {"kb_id": {"$in": kb_ids}} if kb_ids else None
                
                retriever = SimilarityRetriever(
                    store, 
                    k=cfg.retrieve.k,
                    filter=search_filter
                ).build()
                docs = retriever.invoke(user_msg)
                context = "\n\n".join(d.page_content for d in docs)
                system_content = (
                    f"{cfg.system_prompt}\n\nContext:\n{context}"
                )
            except Exception:
                system_content = cfg.system_prompt

            messages = [
                {"role": "system", "content": system_content},
                {"role": "user", "content": user_msg},
            ]

            async for chunk in model.astream(messages):
                token = chunk.content
                if token:
                    full_reply.append(token)
                    # Vercel AI SDK text stream format
                    yield f"0:{json.dumps(token)}\n"

            # Persist completed reply
            _add_message(chat_id, "assistant", "".join(full_reply))
            # Vercel stream doesn't strictly need data: [DONE] but ai sdk handles eof

        return StreamingResponse(
            token_stream(),
            media_type="text/plain; charset=utf-8",
            headers={
                "x-vercel-ai-data-stream": "v1",
                "X-Accel-Buffering": "no",
                "Cache-Control": "no-cache",
                "Connection": "keep-alive"
            }
        )

    else:
        # --- Non-streaming: single chunk ---
        def event_stream():
            assistant_msg = send_message(chat_id, user_msg)
            text: str = assistant_msg["content"]
            words = text.split(" ")
            for i, word in enumerate(words):
                chunk = word + ("" if i == len(words) - 1 else " ")
                yield f"0:{json.dumps(chunk)}\n"

        return StreamingResponse(
            event_stream(),
            media_type="text/plain; charset=utf-8",
            headers={
                "x-vercel-ai-data-stream": "v1",
                "X-Accel-Buffering": "no",
                "Cache-Control": "no-cache",
                "Connection": "keep-alive"
            }
        )
