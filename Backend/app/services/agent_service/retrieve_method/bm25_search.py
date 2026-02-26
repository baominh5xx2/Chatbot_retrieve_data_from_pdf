"""Retrieve method: BM25 sparse keyword search.

Open/Closed: implements ``BaseSearchRetriever`` interface.
"""

from __future__ import annotations

from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

from app.services.agent_service.retrieve_method.similarity_search import BaseSearchRetriever


class BM25SearchRetriever(BaseSearchRetriever):
    """Sparse keyword (BM25) retriever.

    Does not require an embeddings model; excels at exact keyword matches.

    Args:
        documents (list[Document]): List of LangChain Documents to index.
        k (int, optional): Number of documents to retrieve. Defaults to 4.
    """

    def __init__(self, documents: list[Document], k: int = 4) -> None:
        self._documents = documents
        self._k = k

    def build(self) -> BaseRetriever:
        retriever = BM25Retriever.from_documents(self._documents)
        retriever.k = self._k
        return retriever


# ---------------------------------------------------------------------------
# Backward-compatible module-level helper
# ---------------------------------------------------------------------------

def get_bm25_retriever(documents: list[Document], k: int = 4) -> BaseRetriever:
    """Helper method to instantiate and build a BM25 retriever.

    Args:
        documents (list[Document]): List of LangChain Documents to index.
        k (int, optional): Number of top documents to retrieve. Defaults to 4.

    Returns:
        BaseRetriever: A configured BM25 retriever instance.
    """
    return BM25SearchRetriever(documents, k).build()
