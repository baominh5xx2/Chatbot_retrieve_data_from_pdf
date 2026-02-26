"""Chunk method: recursive character text splitter.

Open/Closed: implements the ``BaseSplitter`` interface; swap by
injecting a different splitter, never by modifying existing code.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter as _LcSplitter


class BaseSplitter(ABC):
    """Interface for all document splitters (ISP / DIP)."""

    @abstractmethod
    def split(self, documents: list[Document]) -> list[Document]:
        """Split *documents* into smaller chunks."""


class RecursiveCharacterSplitter(BaseSplitter):
    """Recursive character text splitter (recommended general-purpose).

    Tries separators ``['\\n\\n', '\\n', ' ', '']`` in order.

    Args:
        chunk_size (int, optional): Maximum size of chunks to return. Defaults to 1000.
        chunk_overlap (int, optional): Overlap in characters between chunks. Defaults to 200.
    """

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200) -> None:
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap

    def split(self, documents: list[Document]) -> list[Document]:
        splitter = _LcSplitter(
            chunk_size=self._chunk_size,
            chunk_overlap=self._chunk_overlap,
            add_start_index=True,
        )
        return splitter.split_documents(documents)


# ---------------------------------------------------------------------------
# Backward-compatible module-level helper
# ---------------------------------------------------------------------------

def split_documents(
    documents: list[Document],
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list[Document]:
    """Helper method to recursively split documents into smaller chunks.

    Args:
        documents (list[Document]): List of documents to be split.
        chunk_size (int, optional): Maximum size of chunks to return. Defaults to 1000.
        chunk_overlap (int, optional): Overlap in characters between chunks. Defaults to 200.

    Returns:
        list[Document]: The split chunks as new Document objects.
    """
    return RecursiveCharacterSplitter(chunk_size, chunk_overlap).split(documents)
