"""RAG chain and agent builders — langchain 1.x API.

Two patterns:
- ``RagAgentBuilder``: LLM decides when to call the retrieve tool (agentic loop).
- ``RagChainBuilder``: always retrieves via dynamic_prompt middleware (single LLM call).

Short-term memory is configured in agent_config.yaml (rag.memory).
Per-session history is stored via ``RunnableWithMessageHistory`` backed by
``ChatMessageHistory`` objects keyed on ``session_id`` / ``chat_id``.

SOLID mapping
─────────────
S — Each builder has one job (construct its chain/agent).
O — Extend retrieval strategy without modifying builders (inject a retriever).
L — Both builders share a common ``BaseRagBuilder`` contract.
I — ``BaseRagBuilder`` exposes only ``build()`` — callers need nothing else.
D — Builders receive collaborators (retriever, provider) from outside.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langchain.tools import tool
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.documents import Document
from langchain_core.messages import BaseMessage
from langchain_core.retrievers import BaseRetriever
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.vectorstores import VectorStore

from app.services.agent_service.config import MemoryConfig, get_rag_config
from app.services.agent_service.embedding import VectorStoreRepository
from app.services.agent_service.llm_provider.openai import OpenAIProvider
from app.services.agent_service.retrieve_method.bm25_search import BM25SearchRetriever
from app.services.agent_service.retrieve_method.hybird_search import HybridRetriever
from app.services.agent_service.retrieve_method.similarity_search import SimilarityRetriever


# ---------------------------------------------------------------------------
# In-process session history store (swap for Redis/DB in production)
# ---------------------------------------------------------------------------

_session_histories: dict[str, ChatMessageHistory] = {}


def _get_history(session_id: str) -> ChatMessageHistory:
    """Return (or create) the ChatMessageHistory for a session."""
    if session_id not in _session_histories:
        _session_histories[session_id] = ChatMessageHistory()
    return _session_histories[session_id]


def _trim_history(history: ChatMessageHistory, window_size: int) -> None:
    """Keep only the last *window_size* user+assistant message pairs."""
    messages = history.messages
    max_msgs = window_size * 2          # each turn = 1 human + 1 ai message
    if len(messages) > max_msgs:
        history.messages = messages[-max_msgs:]


# ---------------------------------------------------------------------------
# Retriever factory helper
# ---------------------------------------------------------------------------

def build_retriever(
    vector_store: VectorStore,
    documents: list[Document] | None = None,
) -> BaseRetriever:
    """Instantiate the correct retriever from agent_config.yaml."""
    cfg = get_rag_config().retrieve
    if cfg.method == "similarity":
        return SimilarityRetriever(vector_store, k=cfg.k, score_threshold=cfg.score_threshold).build()
    if cfg.method == "bm25":
        if not documents:
            raise ValueError("documents are required for bm25 retrieval")
        return BM25SearchRetriever(documents, k=cfg.k).build()
    if cfg.method == "hybrid":
        if not documents:
            raise ValueError("documents are required for hybrid retrieval")
        return HybridRetriever(
            vector_store, documents,
            k=cfg.k,
            dense_weight=cfg.dense_weight,
            sparse_weight=cfg.sparse_weight,
        ).build()
    raise ValueError(f"Unknown retrieve method '{cfg.method}'. Options: similarity | bm25 | hybrid")


# ---------------------------------------------------------------------------
# Builder interface
# ---------------------------------------------------------------------------

class BaseRagBuilder(ABC):
    """Common interface for all RAG pipeline builders (LSP / ISP)."""

    @abstractmethod
    def build(self):
        """Construct and return the runnable chain / agent."""


# ---------------------------------------------------------------------------
# Pattern 1: RAG Agent — LLM calls retrieve tool when it decides to
# ---------------------------------------------------------------------------

class RagAgentBuilder(BaseRagBuilder):
    """Builds a RAG agent (LLM autonomously decides when to retrieve).

    When ``rag.memory.enabled`` is true in agent_config.yaml, a
    ``RunnableWithMessageHistory`` wrapper is applied automatically.
    """

    def __init__(
        self,
        vector_store: VectorStore,
        documents: list[Document] | None = None,
        model_name: str | None = None,
        temperature: float | None = None,
        system_prompt: str | None = None,
        provider: OpenAIProvider | None = None,
    ) -> None:
        self._vector_store = vector_store
        self._documents = documents
        self._model_name = model_name
        self._temperature = temperature
        self._system_prompt = system_prompt
        self._provider = provider or OpenAIProvider()

    def build(self):
        cfg = get_rag_config()
        system_prompt = self._system_prompt or cfg.system_prompt
        retriever = build_retriever(self._vector_store, self._documents)
        model = self._provider.get_chat_model(self._model_name, self._temperature)

        @tool(response_format="content_and_artifact")
        def retrieve_context(query: str) -> tuple[str, list[Document]]:
            """Retrieve context documents for a query."""
            docs: list[Document] = retriever.invoke(query)
            serialized = "\n\n".join(
                f"Source: {d.metadata}\nContent: {d.page_content}" for d in docs
            )
            return serialized, docs

        agent = create_agent(model, [retrieve_context], system_prompt=system_prompt)

        if cfg.memory.enabled:
            agent = _wrap_with_memory(agent, cfg.memory)

        return agent


# ---------------------------------------------------------------------------
# Pattern 2: RAG Chain — always retrieves via dynamic_prompt middleware
# ---------------------------------------------------------------------------

class RagChainBuilder(BaseRagBuilder):
    """Builds a RAG chain that always retrieves context (single LLM call).

    Uses ``dynamic_prompt`` middleware so context is injected before
    the model sees the query. Memory is optionally applied.
    """

    def __init__(
        self,
        vector_store: VectorStore,
        documents: list[Document] | None = None,
        model_name: str | None = None,
        temperature: float | None = None,
        provider: OpenAIProvider | None = None,
    ) -> None:
        self._vector_store = vector_store
        self._documents = documents
        self._model_name = model_name
        self._temperature = temperature
        self._provider = provider or OpenAIProvider()

    def build(self):
        cfg = get_rag_config()
        retriever = build_retriever(self._vector_store, self._documents)
        model = self._provider.get_chat_model(self._model_name, self._temperature)

        @dynamic_prompt
        def prompt_with_context(request: ModelRequest) -> str:
            """Inject retrieved context into the system prompt."""
            last_query: str = request.state["messages"][-1].text
            docs: list[Document] = retriever.invoke(last_query)
            docs_content = "\n\n".join(d.page_content for d in docs)
            return (
                f"{cfg.system_prompt}\n\n"
                "Use the following context in your response:"
                f"\n\n{docs_content}"
            )

        chain = create_agent(model, tools=[], middleware=[prompt_with_context])

        if cfg.memory.enabled:
            chain = _wrap_with_memory(chain, cfg.memory)

        return chain


# ---------------------------------------------------------------------------
# Memory helper
# ---------------------------------------------------------------------------

def _wrap_with_memory(runnable, mem_cfg: MemoryConfig):
    """Wrap *runnable* with per-session sliding-window message history."""
    window = mem_cfg.window_size

    def get_trimmed_history(session_id: str) -> ChatMessageHistory:
        h = _get_history(session_id)
        _trim_history(h, window)
        return h

    return RunnableWithMessageHistory(
        runnable,
        get_trimmed_history,
        input_messages_key="messages",
        history_messages_key="chat_history",
    )


def clear_session_history(session_id: str) -> None:
    """Remove stored history for a session (e.g. on chat delete)."""
    _session_histories.pop(session_id, None)


# ---------------------------------------------------------------------------
# ask_llm — public entry point consumed by main.py and chat_service
# ---------------------------------------------------------------------------

def ask_llm(message: str, session_id: str = "default") -> str:
    """Answer *message* using the persisted Chroma vector store.

    Args:
        message:    The user's question.
        session_id: Identifier for the conversation (maps to memory history).
    """
    cfg = get_rag_config()
    store = VectorStoreRepository().load()
    agent = RagAgentBuilder(vector_store=store).build()

    invoke_input: dict = {"messages": [{"role": "user", "content": message}]}
    invoke_cfg: dict = {}

    if cfg.memory.enabled:
        invoke_cfg["configurable"] = {"session_id": session_id}

    result = agent.invoke(invoke_input, config=invoke_cfg)
    return result.get("output", str(result))
