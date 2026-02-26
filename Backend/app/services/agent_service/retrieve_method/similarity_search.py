"""Retrieve method: dense similarity search.

Open/Closed: implements ``BaseSearchRetriever`` interface.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from langchain_core.retrievers import BaseRetriever
from langchain_core.vectorstores import VectorStore


class BaseSearchRetriever(ABC):
    """Interface for all retriever strategies (ISP / DIP)."""

    @abstractmethod
    def build(self) -> BaseRetriever:
        """Return a configured :class:`~langchain_core.retrievers.BaseRetriever`."""


class SimilarityRetriever(BaseSearchRetriever):
    """Dense vector similarity retriever.

    Returns the *k* documents closest to the query vector.
    Optionally filters by ``score_threshold`` and/or metadata ``filter``.

    Args:
        vector_store (VectorStore): Intended vector store for lookup.
        k (int, optional): Number of documents to retrieve. Defaults to 4.
        score_threshold (float | None, optional): Minimum similarity score threshold. Defaults to None.
        filter (dict | None, optional): Metadata filter for the vector store. Defaults to None.
    """

    def __init__(
        self,
        vector_store: VectorStore,
        k: int = 4,
        score_threshold: float | None = None,
        filter: dict | None = None,
    ) -> None:
        self._store = vector_store
        self._k = k
        self._score_threshold = score_threshold
        self._filter = filter

    def build(self) -> BaseRetriever:
        kwargs = {"k": self._k}
        if self._filter is not None:
            kwargs["filter"] = self._filter

        if self._score_threshold is not None:
            kwargs["score_threshold"] = self._score_threshold
            return self._store.as_retriever(
                search_type="similarity_score_threshold",
                search_kwargs=kwargs,
            )
        return self._store.as_retriever(
            search_type="similarity",
            search_kwargs=kwargs,
        )


# ---------------------------------------------------------------------------
# Backward-compatible module-level helper
# ---------------------------------------------------------------------------

def get_similarity_retriever(
    vector_store: VectorStore,
    k: int = 4,
    score_threshold: float | None = None,
    filter: dict | None = None,
) -> BaseRetriever:
    """Helper method to instantiate and build a similarity-based vector store retriever.

    Args:
        vector_store (VectorStore): Intended vector store for lookup.
        k (int, optional): Number of top documents to retrieve. Defaults to 4.
        score_threshold (float | None, optional): Minimum similarity threshold. Defaults to None.
        filter (dict | None, optional): Metadata filter. Defaults to None.

    Returns:
        BaseRetriever: A configured vector store retriever instance.
    """
    return SimilarityRetriever(vector_store, k, score_threshold, filter).build()
