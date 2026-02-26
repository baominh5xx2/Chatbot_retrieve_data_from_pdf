"""Retrieve method: hybrid (dense + sparse) search via EnsembleRetriever.

Open/Closed: implements ``BaseSearchRetriever`` interface.
"""

from __future__ import annotations

from langchain_classic.retrievers.ensemble import EnsembleRetriever
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.vectorstores import VectorStore

from app.services.agent_service.retrieve_method.bm25_search import BM25SearchRetriever
from app.services.agent_service.retrieve_method.similarity_search import (
    BaseSearchRetriever,
    SimilarityRetriever,
)


class HybridRetriever(BaseSearchRetriever):
    """Hybrid retriever combining dense similarity and sparse BM25.

    Merges ranked lists using Reciprocal Rank Fusion (RRF) weighted
    by *dense_weight* and *sparse_weight* (must sum to 1.0).

    Args:
        vector_store (VectorStore): The vector store for dense retrieval.
        documents (list[Document]): The documents for sparse BM25 retrieval.
        k (int, optional): Number of documents to retrieve. Defaults to 4.
        dense_weight (float, optional): Weight for dense retriever in RRF. Defaults to 0.5.
        sparse_weight (float, optional): Weight for sparse retriever in RRF. Defaults to 0.5.

    Raises:
        ValueError: If dense_weight + sparse_weight does not equal 1.0.
    """

    def __init__(
        self,
        vector_store: VectorStore,
        documents: list[Document],
        k: int = 4,
        dense_weight: float = 0.5,
        sparse_weight: float = 0.5,
    ) -> None:
        if abs(dense_weight + sparse_weight - 1.0) > 1e-6:
            raise ValueError(
                f"dense_weight ({dense_weight}) + sparse_weight ({sparse_weight}) must equal 1.0"
            )
        self._vector_store = vector_store
        self._documents = documents
        self._k = k
        self._dense_weight = dense_weight
        self._sparse_weight = sparse_weight

    def build(self) -> BaseRetriever:
        dense = SimilarityRetriever(self._vector_store, k=self._k).build()
        sparse = BM25SearchRetriever(self._documents, k=self._k).build()
        return EnsembleRetriever(
            retrievers=[dense, sparse],
            weights=[self._dense_weight, self._sparse_weight],
        )


# ---------------------------------------------------------------------------
# Backward-compatible module-level helper
# ---------------------------------------------------------------------------

def get_hybrid_retriever(
    vector_store: VectorStore,
    documents: list[Document],
    k: int = 4,
    dense_weight: float = 0.5,
    sparse_weight: float = 0.5,
) -> BaseRetriever:
    """Helper method to instantiate and build a hybrid ensemble retriever.

    Args:
        vector_store (VectorStore): The vector store for dense retrieval.
        documents (list[Document]): The documents for sparse BM25 retrieval.
        k (int, optional): Number of top documents to retrieve. Defaults to 4.
        dense_weight (float, optional): Weight for dense search. Defaults to 0.5.
        sparse_weight (float, optional): Weight for sparse search. Defaults to 0.5.

    Returns:
        BaseRetriever: A configured EnsembleRetriever instance.
    """
    return HybridRetriever(vector_store, documents, k, dense_weight, sparse_weight).build()
