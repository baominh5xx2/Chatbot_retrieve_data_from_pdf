"""Chroma vector store repository.

Single Responsibility: manage the Chroma vector store lifecycle (add/load).
Dependency Inversion: inject embeddings model instead of constructing it.
"""

from __future__ import annotations

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

from app.services.agent_service.llm_provider.openai import get_embeddings

DEFAULT_PERSIST_DIR = "./chroma_db"
DEFAULT_COLLECTION = "rag_collection"


class VectorStoreRepository:
    """Encapsulates Chroma persistence and document indexing.

    Open/Closed: swap the backend by sub-classing without modifying callers.
    """

    def __init__(
        self,
        collection_name: str = DEFAULT_COLLECTION,
        persist_directory: str = DEFAULT_PERSIST_DIR,
        embeddings: OpenAIEmbeddings | None = None,
    ) -> None:
        self._collection_name = collection_name
        self._persist_directory = persist_directory
        self._embeddings = embeddings or get_embeddings()

    def _store(self) -> Chroma:
        return Chroma(
            collection_name=self._collection_name,
            embedding_function=self._embeddings,
            persist_directory=self._persist_directory,
        )

    def add(self, documents: list[Document]) -> Chroma:
        """Embed *documents* and persist them; returns the live store."""
        store = self._store()
        store.add_documents(documents=documents)
        return store

    def load(self) -> Chroma:
        """Load an existing collection without re-indexing."""
        return self._store()


# ---------------------------------------------------------------------------
# Backward-compatible module-level helpers
# ---------------------------------------------------------------------------

def build_vector_store(
    documents: list[Document],
    embeddings: OpenAIEmbeddings | None = None,
    collection_name: str = DEFAULT_COLLECTION,
    persist_directory: str = DEFAULT_PERSIST_DIR,
) -> Chroma:
    return VectorStoreRepository(collection_name, persist_directory, embeddings).add(documents)


def load_vector_store(
    embeddings: OpenAIEmbeddings | None = None,
    collection_name: str = DEFAULT_COLLECTION,
    persist_directory: str = DEFAULT_PERSIST_DIR,
) -> Chroma:
    return VectorStoreRepository(collection_name, persist_directory, embeddings).load()
