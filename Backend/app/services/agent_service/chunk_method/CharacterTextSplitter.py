"""Chunk method: character text splitter.

Open/Closed: implements ``BaseSplitter``; swap without modifying callers.
"""

from __future__ import annotations

from langchain_core.documents import Document
from langchain_text_splitters import CharacterTextSplitter as _LcSplitter

from app.services.agent_service.chunk_method.RecursiveCharacterTextSplitter import BaseSplitter


class CharacterSplitter(BaseSplitter):
    """Single-separator character splitter (splits on ``separator`` first).

    Falls back to character-level splitting when a piece exceeds ``chunk_size``.
    """

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        separator: str = "\n\n",
    ) -> None:
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap
        self._separator = separator

    def split(self, documents: list[Document]) -> list[Document]:
        splitter = _LcSplitter(
            separator=self._separator,
            chunk_size=self._chunk_size,
            chunk_overlap=self._chunk_overlap,
            length_function=len,
        )
        return splitter.split_documents(documents)


# ---------------------------------------------------------------------------
# Backward-compatible module-level helper
# ---------------------------------------------------------------------------

def split_documents(
    documents: list[Document],
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
    separator: str = "\n\n",
) -> list[Document]:
    return CharacterSplitter(chunk_size, chunk_overlap, separator).split(documents)
