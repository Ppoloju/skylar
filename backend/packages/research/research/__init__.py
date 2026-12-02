"""SKYLAR research: search, page fetching and citation-backed answers.

Phase 8.1 is `SearchProvider`, with SearXNG as the default and DuckDuckGo as the
fallback. Phase 8.2 is `PageFetcher`, which bounds a download and hands the page
back as `UntrustedText`. Phase 8.3 is `ResearchPipeline`, which writes queries,
searches, reads the top pages and answers with numbered source links.
"""

from __future__ import annotations

from research.fetch import (
    DEFAULT_TIMEOUT_S,
    MAX_BYTES,
    MAX_CHARS,
    MAX_REDIRECTS,
    Page,
    PageFetcher,
    is_blocked_host,
)
from research.pipeline import ResearchAnswer, ResearchPipeline, Source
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
    "DEFAULT_TIMEOUT_S",
    "DUCKDUCKGO_ENDPOINT",
    "MAX_BYTES",
    "MAX_CHARS",
    "MAX_REDIRECTS",
    "DuckDuckGoProvider",
    "FallbackSearchProvider",
    "Page",
    "PageFetcher",
    "ResearchAnswer",
    "ResearchPipeline",
    "SearXNGProvider",
    "SearchProvider",
    "SearchResult",
    "Source",
    "build_search_provider",
    "is_blocked_host",
]

__version__ = "0.0.0"
