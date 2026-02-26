"""Indexing pipeline: load → split → store.

Single Responsibility: orchestrates the three indexing steps.
Dependency Inversion: receives collaborators (splitter, repository) via
constructor injection rather than constructing them internally.
"""

from __future__ import annotations

from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader, WebBaseLoader
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

from app.services.agent_service.chunk_method.CharacterTextSplitter import CharacterSplitter
from app.services.agent_service.chunk_method.RecursiveCharacterTextSplitter import (
    BaseSplitter,
    RecursiveCharacterSplitter,
)
from app.services.agent_service.chunk_method.SemanticChunker import SemanticSplitter
from app.services.agent_service.config import RagConfig, get_rag_config
from app.services.agent_service.embedding import (
    DEFAULT_COLLECTION,
    DEFAULT_PERSIST_DIR,
    VectorStoreRepository,
)


def _build_splitter(cfg: RagConfig) -> BaseSplitter:
    """Instantiate the correct splitter from config (Factory Method pattern)."""
    c = cfg.chunk
    if c.method == "recursive":
        return RecursiveCharacterSplitter(c.chunk_size, c.chunk_overlap)
    if c.method == "character":
        return CharacterSplitter(c.chunk_size, c.chunk_overlap)
    if c.method == "semantic":
        return SemanticSplitter()
    raise ValueError(f"Unknown chunk method '{c.method}'. Options: recursive | character | semantic")


class IndexingPipeline:
    """Orchestrates load → split → embed → store.

    Open/Closed: inject a different ``BaseSplitter`` or ``VectorStoreRepository``
    to swap behaviour without touching this class.
    """

    def __init__(
        self,
        splitter: BaseSplitter | None = None,
        repository: VectorStoreRepository | None = None,
    ) -> None:
        cfg = get_rag_config()
        self._splitter: BaseSplitter = splitter or _build_splitter(cfg)
        self._repository: VectorStoreRepository = repository or VectorStoreRepository()

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    @staticmethod
    def load_from_urls(urls: list[str]) -> list[Document]:
        """Fetch raw documents from one or more web URLs."""
        return WebBaseLoader(web_paths=urls).load()

    # ------------------------------------------------------------------
    # Full pipeline
    # ------------------------------------------------------------------

    def run(self, urls: list[str], kb_id: int | None = None) -> tuple[Chroma, list[Document]]:
        """Execute the complete pipeline and return the store + chunks."""
        docs = self.load_from_urls(urls)
        chunks = self._splitter.split(docs)
        if kb_id is not None:
            for chunk in chunks:
                chunk.metadata["kb_id"] = kb_id
        store = self._repository.add(chunks)
        return store, chunks

    @staticmethod
    def load_from_pdfs(pdf_paths: list[str]) -> list[Document]:
        """Fetch raw documents from one or more local PDF files."""
        docs = []
        for path in pdf_paths:
            docs.extend(PyPDFLoader(path).load())
        return docs

    def run_pdfs(self, pdf_paths: list[str], kb_id: int | None = None) -> tuple[Chroma, list[Document]]:
        """Execute the complete pipeline for PDF files and return the store + chunks."""
        docs = self.load_from_pdfs(pdf_paths)
        chunks = self._splitter.split(docs)
        if kb_id is not None:
            for chunk in chunks:
                chunk.metadata["kb_id"] = kb_id
        store = self._repository.add(chunks)
        return store, chunks


# ---------------------------------------------------------------------------
# Backward-compatible module-level helpers
# ---------------------------------------------------------------------------

def load_documents_from_urls(urls: list[str]) -> list[Document]:
    return IndexingPipeline.load_from_urls(urls)


def build_index(
    urls: list[str],
    embeddings: OpenAIEmbeddings | None = None,
    collection_name: str = DEFAULT_COLLECTION,
    persist_directory: str = DEFAULT_PERSIST_DIR,
) -> tuple[Chroma, list[Document]]:
    repo = VectorStoreRepository(collection_name, persist_directory, embeddings)
    return IndexingPipeline(repository=repo).run(urls)
