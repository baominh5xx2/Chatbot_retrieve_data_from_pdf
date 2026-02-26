"""Chunk method: semantic chunker (embedding-based split points).

Open/Closed: implements ``BaseSplitter``; swap without modifying callers.
"""

from __future__ import annotations

from langchain_core.documents import Document
from langchain_experimental.text_splitter import SemanticChunker as _LcSemanticChunker
from langchain_openai import OpenAIEmbeddings

from app.services.agent_service.chunk_method.RecursiveCharacterTextSplitter import BaseSplitter


class SemanticSplitter(BaseSplitter):
    """Embedding-based semantic chunker.

    Places chunk boundaries where cosine distance between consecutive
    sentences exceeds a configurable threshold.
    """

    def __init__(
        self,
        embeddings: OpenAIEmbeddings | None = None,
        breakpoint_threshold_type: str = "percentile",
        breakpoint_threshold_amount: float = 95.0,
    ) -> None:
        if embeddings is None:
            embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        self._embeddings = embeddings
        self._threshold_type = breakpoint_threshold_type
        self._threshold_amount = breakpoint_threshold_amount

    def split(self, documents: list[Document]) -> list[Document]:
        splitter = _LcSemanticChunker(
            embeddings=self._embeddings,
            breakpoint_threshold_type=self._threshold_type,
            breakpoint_threshold_amount=self._threshold_amount,
        )
        return splitter.split_documents(documents)


# ---------------------------------------------------------------------------
# Backward-compatible module-level helper
# ---------------------------------------------------------------------------

def split_documents(
    documents: list[Document],
    embeddings: OpenAIEmbeddings | None = None,
) -> list[Document]:
    return SemanticSplitter(embeddings).split(documents)
