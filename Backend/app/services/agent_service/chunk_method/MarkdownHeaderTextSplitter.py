"""Markdown header-aware text splitter wrapper.

Splits Markdown content at ``#``, ``##``, and ``###`` headings and
propagates the heading text as metadata, enabling section-level
retrieval filtering.
Reference: ``langchain_text_splitters.MarkdownHeaderTextSplitter``.
"""

from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter

# Default Markdown headers to split on.
DEFAULT_HEADERS_TO_SPLIT_ON: list[tuple[str, str]] = [
    ("#", "Header 1"),
    ("##", "Header 2"),
    ("###", "Header 3"),
]


def split_text(
    markdown_document: str,
    headers_to_split_on: list[tuple[str, str]] | None = None,
    strip_headers: bool = True,
) -> list[Document]:
    """Split a Markdown string on heading markers and return ``Document`` objects.

    Each document's ``metadata`` dict contains the heading hierarchy above
    that section so that downstream retrieval can filter by section title.

    Args:
        markdown_document: Raw Markdown text to split.
        headers_to_split_on: List of ``(marker, label)`` pairs, e.g.
            ``[("#", "Header 1"), ("##", "Header 2")]``.  Defaults to
            ``DEFAULT_HEADERS_TO_SPLIT_ON``.
        strip_headers: When *True* the heading lines themselves are removed
            from the resulting chunk text (they are still stored as metadata).

    Returns:
        A list of :class:`~langchain_core.documents.Document` objects.
    """
    if headers_to_split_on is None:
        headers_to_split_on = DEFAULT_HEADERS_TO_SPLIT_ON

    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=strip_headers,
    )
    return splitter.split_text(markdown_document)
