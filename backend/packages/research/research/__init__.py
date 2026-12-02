"""SKYLAR research: search, page fetching and citation-backed answers.

Phase 8.1 is here: `SearchProvider`, with SearXNG as the default and DuckDuckGo
as the fallback. Page fetching and the cited pipeline follow in 8.2 and 8.3.
"""

from __future__ import annotations

from research.search import (
    DEFAULT_SEARXNG_URL,
    DUCKDUCKGO_ENDPOINT,
    DuckDuckGoProvider,
    FallbackSearchProvider,
    SearchProvider,
    SearchResult,
    SearXNGProvider,
    build_search_provider,
)

__all__ = [
    "DEFAULT_SEARXNG_URL",
    "DUCKDUCKGO_ENDPOINT",
    "DuckDuckGoProvider",
    "FallbackSearchProvider",
    "SearXNGProvider",
    "SearchProvider",
    "SearchResult",
    "build_search_provider",
]

__version__ = "0.0.0"
