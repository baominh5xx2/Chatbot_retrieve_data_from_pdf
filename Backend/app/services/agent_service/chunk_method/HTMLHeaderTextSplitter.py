"""HTML header-aware text splitter wrapper.

Splits HTML content at specified heading tags (e.g. ``h1``, ``h2``) and
propagates the heading text as metadata on each chunk so downstream
retrieval can filter or rank by section.
Reference: ``langchain_text_splitters.HTMLHeaderTextSplitter``.
"""

from langchain_core.documents import Document
from langchain_text_splitters import HTMLHeaderTextSplitter

# Default headers to split on, following LangChain convention.
DEFAULT_HEADERS_TO_SPLIT_ON: list[tuple[str, str]] = [
    ("h1", "Header 1"),
    ("h2", "Header 2"),
    ("h3", "Header 3"),
]


def split_text(
    html_string: str,
    headers_to_split_on: list[tuple[str, str]] | None = None,
) -> list[Document]:
    """Split an HTML string on header tags and return ``Document`` objects.

    Each returned document contains the text under a given heading and
    carries the heading text in its ``metadata`` dict.

    Args:
        html_string: Raw HTML content to split.
        headers_to_split_on: List of ``(tag, label)`` pairs that define the
            split points, e.g.  ``[("h1", "Header 1"), ("h2", "Header 2")]``.
            Defaults to ``DEFAULT_HEADERS_TO_SPLIT_ON``.

    Returns:
        A list of :class:`~langchain_core.documents.Document` objects with
        header metadata.
    """
    if headers_to_split_on is None:
        headers_to_split_on = DEFAULT_HEADERS_TO_SPLIT_ON

    splitter = HTMLHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    return splitter.split_text(html_string)


def split_text_from_url(
    url: str,
    headers_to_split_on: list[tuple[str, str]] | None = None,
) -> list[Document]:
    """Fetch a URL, split its HTML content on header tags, and return ``Document`` objects.

    Args:
        url: The URL of the HTML page to fetch and split.
        headers_to_split_on: List of ``(tag, label)`` pairs that define the
            split points.  Defaults to ``DEFAULT_HEADERS_TO_SPLIT_ON``.

    Returns:
        A list of :class:`~langchain_core.documents.Document` objects with
        header metadata.
    """
    if headers_to_split_on is None:
        headers_to_split_on = DEFAULT_HEADERS_TO_SPLIT_ON

    splitter = HTMLHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    return splitter.split_text_from_url(url)
