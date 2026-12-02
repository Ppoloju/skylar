"""Phase 8.2: fetch a page a search found and turn it into text.

A fetched page is the most dangerous input SKYLAR handles: a stranger wrote it
and it may contain instructions aimed at the model. So the fetcher returns a
`Page` whose body is a `core.untrusted.UntrustedText`. There is no raw string
attribute to drop into a prompt by accident, and rendering it fences the text as
quoted data.

Three limits keep a fetch bounded: a timeout, a byte cap on the download and a
character cap on the extracted text. A block list refuses loopback, link-local
and private addresses, so a search hit cannot talk SKYLAR into reading the local
SearXNG instance, the Ollama port or a router's admin page, and callers can add
domains of their own.

Redirects are followed one hop at a time, by hand, so every hop is checked
against the same list. Letting `httpx` follow them would put the block list one
`Location:` header away from useless.

A long page is narrowed before it is fenced: `fetch(url, focus=...)` keeps the
stretch that mentions the query terms, not the first characters. A page opens
with its navigation, and a model handed a menu instead of the article answers
from the menu.

Text a reader would not see is dropped as well: the `hidden` attribute,
`aria-hidden="true"`, and inline styles that hide text (`display:none`,
`visibility:hidden`, zero size, offscreen indents). Hidden text is a favourite
place to put an instruction aimed at the model, because a person looking at the
page never reads it.
"""

from __future__ import annotations

import ipaddress
import re
from collections.abc import Sequence
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import httpx

from core.errors import ProviderError, ValidationError
from core.untrusted import UntrustedText
from research.search import USER_AGENT

__all__ = [
    "DEFAULT_TIMEOUT_S",
    "MAX_BYTES",
    "MAX_CHARS",
    "MAX_REDIRECTS",
    "Page",
    "PageFetcher",
    "is_blocked_host",
]

# A page that takes longer than this is not worth waiting for mid-answer.
DEFAULT_TIMEOUT_S = 10.0
# Two megabytes is several long articles; anything larger is a download, not a page.
MAX_BYTES = 2 * 1024 * 1024
# More than this will not fit a prompt anyway, and `render()` caps it lower still.
MAX_CHARS = 20_000
MAX_REDIRECTS = 3

_SCHEMES = ("http://", "https://")
_HTML_TYPES = frozenset({"text/html", "application/xhtml+xml", "text/plain"})
_REDIRECT_STATUSES = frozenset({301, 302, 303, 307, 308})
_FETCH = "fetch"

# Elements with no end tag: a void element must not leave a skip or hide open.
_VOID_TAGS = frozenset(
    {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }
)
# One CSS declaration, and one number with an optional unit.
_DECLARATION = re.compile(r"([a-z-]+)\s*:\s*([^;]+)")
_NUMBER = re.compile(r"^\s*([+-]?\d*\.?\d+)\s*(?:px|pt|em|rem|%|vw|vh)?\s*$")
_HIDDEN_SIZES = frozenset({"font-size", "height", "width", "max-height", "max-width", "opacity"})

# Names that never mean a public page, whatever DNS says.
BLOCKED_HOSTS = frozenset({"localhost", "localhost.localdomain", "ip6-localhost", "ip6-loopback"})
BLOCKED_SUFFIXES = (".local", ".internal", ".localhost")

# Elements whose text is not part of the article: code to run, styling, fallbacks.
_SKIP_TAGS = frozenset(
    {"script", "style", "noscript", "template", "svg", "iframe", "object", "embed", "canvas"}
)
# Tags that end a line of prose, so paragraphs do not run together.
_BLOCK_TAGS = frozenset(
    {
        "address",
        "article",
        "aside",
        "blockquote",
        "br",
        "dd",
        "div",
        "dl",
        "dt",
        "figcaption",
        "figure",
        "footer",
        "form",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "header",
        "hr",
        "li",
        "main",
        "nav",
        "ol",
        "p",
        "pre",
        "section",
        "table",
        "tbody",
        "td",
        "th",
        "thead",
        "tr",
        "ul",
    }
)


# Words that carry no topic: matching on them would pick a random passage.
_STOPWORDS = frozenset(
    {
        "about",
        "all",
        "also",
        "and",
        "any",
        "are",
        "but",
        "can",
        "did",
        "does",
        "for",
        "from",
        "has",
        "have",
        "how",
        "into",
        "its",
        "more",
        "most",
        "not",
        "one",
        "over",
        "should",
        "some",
        "than",
        "that",
        "the",
        "their",
        "them",
        "then",
        "there",
        "they",
        "this",
        "two",
        "under",
        "was",
        "were",
        "what",
        "when",
        "where",
        "which",
        "why",
        "will",
        "with",
        "would",
        "you",
        "your",
    }
)


def _focus_terms(texts: Sequence[str]) -> tuple[str, ...]:
    """The words worth matching a passage on, with stopwords dropped."""
    words: set[str] = set()
    for text in texts:
        for word in re.findall(r"[a-z0-9_]{3,}", text.lower()):
            if word not in _STOPWORDS:
                words.add(word)
    return tuple(sorted(words))


def _best_window(body: str, terms: Sequence[str], max_chars: int) -> str:
    """The `max_chars` stretch of a long page that mentions the terms most often."""
    if not terms or len(body) <= max_chars:
        return body[:max_chars]
    lowered = body.lower()
    step = max(200, max_chars // 4)
    best_start = 0
    best_score = -1
    for start in range(0, len(body), step):
        window = lowered[start : start + max_chars]
        score = sum(window.count(term) for term in terms)
        if score > best_score:
            best_start, best_score = start, score
    # Start on a line unless that would throw most of the window away.
    cut = body.rfind("\n", 0, best_start)
    if cut != -1 and best_start - cut < 200:
        best_start = cut + 1
    return body[best_start : best_start + max_chars]


def _as_ip(host: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    """The address a hostname is written as, or None when it is a name."""
    try:
        return ipaddress.ip_address(host.strip("[]"))
    except ValueError:
        return None


def is_blocked_host(host: str, extra: tuple[str, ...] | frozenset[str] = ()) -> bool:
    """Whether a host may not be fetched: local, private, or on the caller's list.

    Matching is by name and suffix, so blocking `example.com` also blocks
    `www.example.com`, which is what a block list is normally meant to mean.
    """
    candidate = host.strip().strip(".").lower()
    if not candidate:
        return True
    address = _as_ip(candidate)
    if address is not None:
        # Ranges a page may not reach: the machine itself, the home network,
        # cloud metadata (169.254.169.254) and anything else non-public.
        return (
            address.is_private
            or address.is_loopback
            or address.is_link_local
            or address.is_reserved
            or address.is_unspecified
            or address.is_multicast
        )
    names = BLOCKED_HOSTS | {entry.strip().strip(".").lower() for entry in extra if entry.strip()}
    if any(candidate == name or candidate.endswith(f".{name}") for name in names):
        return True
    return candidate.endswith(BLOCKED_SUFFIXES)


def _number(value: str) -> float | None:
    """A CSS length or number as a float, or None when it is something else."""
    match = _NUMBER.match(value)
    return float(match.group(1)) if match else None


def _hides_text(style: str) -> bool:
    """Whether an inline `style` value hides its element's text from a reader."""
    for name, raw in _DECLARATION.findall(style.lower()):
        value = raw.replace("!important", "").strip()
        number = _number(value)
        if name == "display" and value == "none":
            return True
        if name == "visibility" and value in {"hidden", "collapse"}:
            return True
        if name in _HIDDEN_SIZES and number == 0:
            return True
        if name == "text-indent" and number is not None and number <= -100:
            return True
    return False


def _is_hidden(attrs: list[tuple[str, str | None]]) -> bool:
    """A `hidden` attribute, `aria-hidden="true"`, or an inline style that hides text."""
    for name, value in attrs:
        if name == "hidden":
            return True
        if name == "aria-hidden" and (value or "").strip().lower() == "true":
            return True
        if name == "style" and value and _hides_text(value):
            return True
    return False


class _PageParser(HTMLParser):
    """One pass over a page: the `<title>` and the visible body text.

    Scripts, styles and other non-prose elements are dropped entirely, including
    anything nested inside them, so a `<script>` cannot smuggle text into the
    article. So is anything a reader would not see, whether hidden by an
    attribute or by an inline style. Comments are ignored. Block-level tags
    become line breaks, and runs of whitespace collapse, which is all the
    cleaning a prompt needs.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._title: list[str] = []
        self._body: list[str] = []
        self._in_title = False
        self._skip_depth = 0
        # The hidden elements still open, innermost last.
        self._hidden: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "title":
            # Handled before the skip check: `<title>` usually sits in `<head>`.
            self._in_title = True
            return
        if tag in _SKIP_TAGS:
            if tag not in _VOID_TAGS:
                self._skip_depth += 1
            return
        if _is_hidden(attrs):
            if tag not in _VOID_TAGS:
                self._hidden.append(tag)
            return
        if self._visible and tag in _BLOCK_TAGS:
            self._body.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
            return
        if tag in _SKIP_TAGS:
            self._skip_depth = max(0, self._skip_depth - 1)
            return
        if self._hidden and tag == self._hidden[-1]:
            self._hidden.pop()
            return
        if self._visible and tag in _BLOCK_TAGS:
            self._body.append("\n")

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title.append(data)
        elif self._visible:
            self._body.append(data)

    @property
    def _visible(self) -> bool:
        return self._skip_depth == 0 and not self._hidden

    @property
    def title(self) -> str:
        return re.sub(r"\s+", " ", "".join(self._title)).strip()

    @property
    def body(self) -> str:
        text = re.sub(r"[ \t\r\f\v\u00a0]+", " ", "".join(self._body))
        lines = (line.strip() for line in text.split("\n"))
        return "\n".join(line for line in lines if line)


def _extract(markup: str) -> tuple[str, str]:
    """The page title and its readable text, both plain and unfenced."""
    parser = _PageParser()
    parser.feed(markup)
    parser.close()
    return parser.title, parser.body


@dataclass(frozen=True, slots=True)
class Page:
    """A fetched page: where it came from, its title, and its text as data."""

    url: str
    title: str
    text: UntrustedText
    truncated: bool = False

    def __post_init__(self) -> None:
        if not self.url.startswith(_SCHEMES):
            raise ValidationError(f"a page needs an http(s) URL, not {self.url!r}")
        if not isinstance(self.text, UntrustedText):
            raise ValidationError("a page's text must be UntrustedText, never a bare string")
        if not self.title.strip():
            raise ValidationError("a page needs a title")


class PageFetcher:
    """Fetch one page at a time, within limits, and hand back fenced text."""

    def __init__(
        self,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        timeout: float = DEFAULT_TIMEOUT_S,
        max_bytes: int = MAX_BYTES,
        max_chars: int = MAX_CHARS,
        max_redirects: int = MAX_REDIRECTS,
        blocked_domains: tuple[str, ...] = (),
        user_agent: str = USER_AGENT,
    ) -> None:
        if timeout <= 0:
            raise ValidationError("the fetch timeout must be greater than zero")
        if max_bytes < 1 or max_chars < 1:
            raise ValidationError("the fetch size limits must be at least 1")
        if max_redirects < 0:
            raise ValidationError("max_redirects must not be negative")
        self._transport = transport
        self._timeout = timeout
        self._max_bytes = max_bytes
        self._max_chars = max_chars
        self._max_redirects = max_redirects
        self._blocked = tuple(blocked_domains)
        self._user_agent = user_agent

    def _check(self, url: str) -> str:
        """Refuse anything that is not a public http(s) page."""
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            raise ValidationError(f"only http(s) pages can be fetched, not {url!r}")
        host = parsed.hostname or ""
        if not host:
            raise ValidationError(f"a page needs a host: {url!r}")
        if is_blocked_host(host, self._blocked):
            raise ValidationError(f"refusing to fetch {host}: it is local, private or blocked")
        return url

    async def fetch(
        self, url: str, *, focus: Sequence[str] = (), max_chars: int | None = None
    ) -> Page:
        """Download and extract `url`, or explain why it could not be read.

        `focus` is a question, a few queries, or any text whose words should pick
        the passage of a long page; without it the page's beginning is kept.
        `max_chars` lowers the text cap for one call, and the passage is chosen
        before the cap applies, so a smaller cap still gets the relevant part.
        """
        start = self._check(url)
        terms = _focus_terms(focus)
        limit = self._max_chars if max_chars is None else max_chars
        if limit < 1:
            raise ValidationError("max_chars must be at least 1")
        try:
            async with httpx.AsyncClient(
                timeout=self._timeout,
                transport=self._transport,
                follow_redirects=False,
                headers={"user-agent": self._user_agent},
            ) as client:
                return await self._follow(client, start, terms, limit)
        except httpx.TimeoutException as error:
            raise ProviderError(
                f"fetch timed out after {self._timeout:g}s: {url}", provider=_FETCH, retryable=True
            ) from error
        except httpx.HTTPError as error:
            raise ProviderError(
                f"fetch failed for {url}: {error}", provider=_FETCH, retryable=True
            ) from error

    async def _follow(
        self, client: httpx.AsyncClient, start: str, terms: Sequence[str], limit: int
    ) -> Page:
        """Follow redirects by hand, checking every hop against the block list."""
        current = start
        for hop in range(self._max_redirects + 1):
            async with client.stream("GET", current) as response:
                if response.status_code in _REDIRECT_STATUSES:
                    if hop >= self._max_redirects:
                        raise ProviderError(
                            f"fetch gave up after {self._max_redirects} redirects at {current}",
                            provider=_FETCH,
                        )
                    location = response.headers.get("location", "").strip()
                    if not location:
                        code = response.status_code
                        raise ProviderError(
                            f"fetch got HTTP {code} from {current} with no Location header",
                            provider=_FETCH,
                        )
                    current = self._check(urljoin(current, location))
                    continue

                if response.status_code >= 400:
                    status = response.status_code
                    raise ProviderError(
                        f"fetch returned HTTP {status} for {current}",
                        provider=_FETCH,
                        retryable=status == 429 or status >= 500,
                    )

                content_type = (
                    response.headers.get("content-type", "").split(";")[0].strip().lower()
                )
                if content_type and content_type not in _HTML_TYPES:
                    raise ProviderError(
                        f"{current} is {content_type}, not a web page", provider=_FETCH
                    )

                raw, too_big = await self._read(response)
                charset = response.charset_encoding or "utf-8"

            return self._page(current, raw, charset, too_big, terms, limit)

        raise ProviderError(f"fetch made no progress from {start}", provider=_FETCH)

    async def _read(self, response: httpx.Response) -> tuple[bytes, bool]:
        """Read the body, stopping the download once the byte cap is reached."""
        chunks: list[bytes] = []
        total = 0
        async for chunk in response.aiter_bytes():
            if not chunk:
                continue
            room = self._max_bytes - total
            if room <= 0:
                return b"".join(chunks), True
            if len(chunk) > room:
                chunks.append(chunk[:room])
                return b"".join(chunks), True
            chunks.append(chunk)
            total += len(chunk)
        return b"".join(chunks), False

    def _page(
        self,
        url: str,
        raw: bytes,
        charset: str,
        too_big: bool,
        terms: Sequence[str],
        limit: int,
    ) -> Page:
        """Decode, extract, narrow to the relevant part, and fence what it said."""
        try:
            markup = raw.decode(charset, errors="replace")
        except LookupError:
            # A charset header we do not know is not a reason to lose the page.
            markup = raw.decode("utf-8", errors="replace")
        title, body = _extract(markup)
        truncated = too_big
        if len(body) > limit:
            body = _best_window(body, terms, limit)
            truncated = True
        if not body.strip():
            raise ProviderError(f"{url} has no readable text", provider=_FETCH)
        return Page(
            url=url,
            title=title or urlparse(url).netloc,
            text=UntrustedText(body, source=url),
            truncated=truncated,
        )
