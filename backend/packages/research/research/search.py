"""Search providers: SearXNG as the default, DuckDuckGo as the fallback.

Every provider answers with `SearchResult` objects and nothing else, so the
pipeline above it never sees vendor JSON. A snippet is web text, so
`SearchResult.as_untrusted()` is the only road it has into a prompt: the fence
lives in `core.untrusted` and cannot be skipped by accident.

SearXNG is the default because it aggregates many engines and runs on this
machine without Docker (`setup/searxng.md`). DuckDuckGo is the fallback for when
the local instance is stopped, rate-limited or answering with a CAPTCHA.

Both providers go through `httpx` with an injectable transport, so the tests use
saved responses and never touch the network.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Protocol
from urllib.parse import parse_qs, unquote, urlparse

import httpx

from core.errors import ProviderError, ValidationError
from core.untrusted import UntrustedText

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

DEFAULT_SEARXNG_URL = "http://127.0.0.1:8888"
DUCKDUCKGO_ENDPOINT = "https://html.duckduckgo.com/html/"
# A search that takes longer than this is not worth blocking a chat turn for.
DEFAULT_TIMEOUT_S = 8.0
MAX_LIMIT = 20
# Honest identification: scrapers that lie about who they are get blocked anyway.
USER_AGENT = "SKYLAR/0.0 (local personal research agent)"
_SCHEMES = ("http://", "https://")


def _is_http(url: str) -> bool:
    """Only real links may be rendered: `javascript:` and `data:` are refused."""
    return url.startswith(_SCHEMES)


def _text(value: object) -> str:
    """A stripped string, or an empty one for anything that is not a string."""
    return value.strip() if isinstance(value, str) else ""


def _check(query: str, limit: int) -> int:
    """Validate a request and return the limit actually used."""
    if not query.strip():
        raise ValidationError("a search needs a query")
    if limit < 1:
        raise ValidationError("limit must be at least 1")
    return min(limit, MAX_LIMIT)


def _http_error(error: httpx.HTTPError, provider: str, url: str) -> ProviderError:
    """Translate a network failure, keeping the fix in the message where it is known."""
    if isinstance(error, httpx.HTTPStatusError):
        status = error.response.status_code
        hint = ""
        if status == 403 and provider == "searxng":
            # The one mistake everyone makes on a fresh instance.
            hint = " (add 'json' to search.formats in settings.yml)"
        elif status == 403:
            hint = " (the engine is refusing automated queries)"
        return ProviderError(
            f"{provider} returned HTTP {status}{hint}",
            provider=provider,
            retryable=status == 429 or status >= 500,
        )
    return ProviderError(
        f"{provider} unreachable at {url}: {error}", provider=provider, retryable=True
    )


@dataclass(frozen=True, slots=True)
class SearchResult:
    """One hit: a title, a link, and the snippet the engine showed."""

    title: str
    url: str
    snippet: str = ""
    engine: str = ""

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValidationError("a search result needs a title")
        if not _is_http(self.url):
            # A `javascript:` or `data:` link must never reach the page or a prompt.
            raise ValidationError(f"a search result needs an http(s) URL, not {self.url!r}")

    def as_untrusted(self) -> UntrustedText:
        """The part of the result that came from the web, fenced as data."""
        return UntrustedText(self.snippet or self.title, source=self.url)


class SearchProvider(Protocol):
    """What the research pipeline needs from a search backend."""

    name: str

    async def search(self, query: str, *, limit: int = 5) -> list[SearchResult]:
        """The best `limit` results for `query`, newest engines allowed to disagree."""
        ...


def _searxng_results(payload: object, limit: int) -> list[SearchResult]:
    """Turn SearXNG's JSON into results, dropping anything unusable."""
    if not isinstance(payload, dict):
        raise ProviderError(
            "searxng answered with something other than a JSON object", provider="searxng"
        )
    raw = payload.get("results")
    if not isinstance(raw, list):
        return []
    results: list[SearchResult] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        url = _text(item.get("url"))
        if not _is_http(url):
            continue
        title = _text(item.get("title")) or url
        results.append(
            SearchResult(
                title=title,
                url=url,
                snippet=_text(item.get("content")),
                engine=_text(item.get("engine")),
            )
        )
        if len(results) >= limit:
            break
    return results


class SearXNGProvider:
    """The local metasearch instance: many engines, one JSON endpoint, no key."""

    name = "searxng"

    def __init__(
        self,
        base_url: str = DEFAULT_SEARXNG_URL,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        timeout: float = DEFAULT_TIMEOUT_S,
    ) -> None:
        if not base_url.startswith(_SCHEMES):
            raise ValidationError(f"searxng needs an http(s) base URL, not {base_url!r}")
        self.base_url = base_url.rstrip("/")
        self._transport = transport
        self._timeout = timeout

    async def search(self, query: str, *, limit: int = 5) -> list[SearchResult]:
        limit = _check(query, limit)
        params = {"q": query, "format": "json", "safesearch": "1"}
        try:
            client = httpx.AsyncClient(timeout=self._timeout, transport=self._transport)
            async with client:
                response = await client.get(f"{self.base_url}/search", params=params)
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError as error:
            raise _http_error(error, self.name, self.base_url) from error
        except ValueError as error:
            raise ProviderError(
                "searxng did not answer with JSON; add 'json' to search.formats in settings.yml",
                provider=self.name,
            ) from error
        return _searxng_results(payload, limit)


class _DuckDuckGoParser(HTMLParser):
    """Pull `result__a` titles and `result__snippet` text out of the HTML page.

    The HTML endpoint has no API contract, so this reads the two class names it
    has used for years and ignores everything else. A layout change breaks it
    loudly (no results) rather than silently returning the wrong text.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.items: list[dict[str, str]] = []
        self._capturing: str | None = None
        self._chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        values = dict(attrs)
        classes = (values.get("class") or "").split()
        if "result__a" in classes:
            self.items.append(
                {"title": "", "url": _clean_ddg_href(values.get("href") or ""), "snippet": ""}
            )
            self._start("title")
        elif "result__snippet" in classes and self.items:
            self._start("snippet")

    def handle_data(self, data: str) -> None:
        if self._capturing is not None:
            self._chunks.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._capturing is not None:
            field = self._capturing
            text = re.sub(r"\s+", " ", "".join(self._chunks)).strip()
            if text:
                self.items[-1][field] = text
            self._capturing = None
            self._chunks = []

    def _start(self, field: str) -> None:
        self._capturing = field
        self._chunks = []


def _clean_ddg_href(href: str) -> str:
    """DuckDuckGo wraps every hit in `/l/?uddg=…`; return the real destination."""
    if not href:
        return ""
    if href.startswith("//"):
        href = f"https:{href}"
    parsed = urlparse(href)
    if parsed.netloc.endswith("duckduckgo.com") and parsed.path.startswith("/l/"):
        target = parse_qs(parsed.query).get("uddg")
        if target:
            return unquote(target[0])
    return href


class DuckDuckGoProvider:
    """The fallback: DuckDuckGo's no-JavaScript page, read as HTML.

    There is no free official search API, so this is scraping, on purpose and
    last. It is slower and more fragile than SearXNG, which is why it is second.
    """

    name = "duckduckgo"

    def __init__(
        self,
        *,
        endpoint: str = DUCKDUCKGO_ENDPOINT,
        transport: httpx.AsyncBaseTransport | None = None,
        timeout: float = DEFAULT_TIMEOUT_S,
    ) -> None:
        self.endpoint = endpoint
        self._transport = transport
        self._timeout = timeout

    async def search(self, query: str, *, limit: int = 5) -> list[SearchResult]:
        limit = _check(query, limit)
        try:
            client = httpx.AsyncClient(timeout=self._timeout, transport=self._transport)
            async with client:
                response = await client.post(
                    self.endpoint,
                    data={"q": query, "kl": "wt-wt"},
                    headers={"user-agent": USER_AGENT},
                )
                response.raise_for_status()
                page = response.text
        except httpx.HTTPError as error:
            raise _http_error(error, self.name, self.endpoint) from error

        parser = _DuckDuckGoParser()
        parser.feed(page)
        parser.close()
        results: list[SearchResult] = []
        for item in parser.items:
            url = item["url"]
            if not _is_http(url):
                continue
            results.append(
                SearchResult(
                    title=item["title"] or url,
                    url=url,
                    snippet=item["snippet"],
                    engine=self.name,
                )
            )
            if len(results) >= limit:
                break
        return results


class FallbackSearchProvider:
    """Try each provider in order and stop at the first one that answers.

    An empty result list counts as an answer: "nothing was found" is a real
    outcome and must not trigger a second scrape of another engine. Only a
    `ProviderError` moves on to the next provider.
    """

    def __init__(self, *providers: SearchProvider) -> None:
        if not providers:
            raise ValidationError("a fallback search provider needs at least one provider")
        self.providers: tuple[SearchProvider, ...] = providers
        self.name = "+".join(provider.name for provider in providers)

    async def search(self, query: str, *, limit: int = 5) -> list[SearchResult]:
        failures: list[str] = []
        for provider in self.providers:
            try:
                return await provider.search(query, limit=limit)
            except ProviderError as error:
                failures.append(f"{provider.name}: {error}")
        raise ProviderError(
            "every search provider failed (" + "; ".join(failures) + ")",
            provider=self.name,
            retryable=False,
        )


class DisabledSearchProvider:
    """Search backend used when network access is turned off."""

    name = "disabled"

    async def search(self, query: str, *, limit: int = 5) -> list[SearchResult]:
        return []


def build_search_provider(
    searxng_url: str = DEFAULT_SEARXNG_URL,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
    timeout: float = DEFAULT_TIMEOUT_S,
) -> FallbackSearchProvider:
    """The default chain: the local instance first, DuckDuckGo second."""
    return FallbackSearchProvider(
        SearXNGProvider(searxng_url, transport=transport, timeout=timeout),
        DuckDuckGoProvider(transport=transport, timeout=timeout),
    )
