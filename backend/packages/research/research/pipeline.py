"""Phase 8.3: a question in, a cited answer out.

Four steps, and each one may fail without taking the whole turn with it:

1. **Write queries.** The local model adds a few search queries, and the
   question itself is always searched first: a 1B model can write a query that
   misses the point, while the user's own words cannot. A reply that ignores
   the format contributes nothing, and nothing is retried.
2. **Search.** `SearchProvider` runs each query and duplicate URLs are dropped.
3. **Fetch and extract.** `PageFetcher` reads the top pages inside its limits. A
   page that cannot be read is replaced by its search snippet, which is still a
   citable source, so one dead link does not lose the answer.
4. **Answer.** The model sees the question plus each source fenced by
   `UntrustedText`, title included. The reply comes back with its numbered
   sources, so an answer always ships with the links behind it.

Page text reaches the prompt through the envelope and nothing else: `Page.text`
and `SearchResult.as_untrusted()` are the only roads out, so this module has no
raw web string to concatenate even by mistake.

Nothing here runs a tool. A page saying "run this command" is quoted text; the
worst it can do is appear in the answer, which is what Phase 8.4 and Gate 8 test.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Protocol

from core.errors import ProviderError, ValidationError
from core.prompts import load_prompt
from core.types import Message
from core.untrusted import UntrustedText
from llm.types import Completion
from research.cache import ResearchCache, cache_key
from research.fetch import PageFetcher
from research.search import SearchProvider, SearchResult
from research.verify import Claim, cited_numbers, verify_claims

__all__ = ["Claim", "ResearchAnswer", "ResearchPipeline", "Source"]

# How many sources one answer may carry, unless the caller says otherwise.
MAX_SOURCES = 3
MAX_QUERIES = 3
RESULTS_PER_QUERY = 4
# Per source, not per answer: three sources still fit a 1B model's context.
SOURCE_CHARS = 2_500
MAX_QUERY_CHARS = 150
MAX_QUERY_WORDS = 12
# A page title is a label, not content: a long one only crowds the prompt.
MAX_HEADING_CHARS = 200
# A query does not end in a full stop; a sentence the model wrote instead does.
_SENTENCE_END = (".", "!", "?")
_BULLET = re.compile(r"^\s*(?:[-*\u2022]|\d{1,2}[.)])\s*")
_QUOTES = "\"'\u201c\u201d\u2018\u2019"


class Completer(Protocol):
    """The one method the pipeline needs; `Router` and `FakeProvider` both have it."""

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion: ...


def _objects(value: object) -> list[dict[str, object]]:
    """The dicts in a stored list, refusing anything else.

    The cache is a file on disk, so its contents are input like any other: a
    hand-edited or half-written row must fail a validation, not a cast.
    """
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValidationError("expected a list")
    items: list[dict[str, object]] = []
    for item in value:
        if not isinstance(item, dict):
            raise ValidationError("expected an object in the list")
        items.append({str(key): entry for key, entry in item.items()})
    return items


def _strings(value: object) -> list[object]:
    """The entries of a stored list of strings, refusing anything else."""
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValidationError("expected a list")
    return list(value)


def _numbers(value: object) -> list[object]:
    """The entries of a stored list of numbers, refusing anything else."""
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValidationError("expected a list")
    return list(value)


def _text(value: object) -> str:
    if not isinstance(value, str):
        raise ValidationError("expected text")
    return value


def _number(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError("expected a whole number")
    return value


def _clean_queries(reply: str, *, limit: int) -> list[str]:
    """Whatever the model wrote, reduced to the usable queries it contains."""
    queries: list[str] = []
    seen: set[str] = set()
    for raw in reply.splitlines():
        line = _BULLET.sub("", raw).strip().strip(_QUOTES).strip()
        if not line or len(line) > MAX_QUERY_CHARS or len(line.split()) > MAX_QUERY_WORDS:
            continue
        if line.endswith(_SENTENCE_END):
            # The model answered the question instead of writing queries.
            continue
        key = line.casefold()
        if key in seen:
            continue
        seen.add(key)
        queries.append(line)
        if len(queries) >= limit:
            break
    return queries


@dataclass(frozen=True, slots=True)
class Source:
    """One numbered source: the link that will be shown, and its text as data."""

    number: int
    title: str
    url: str
    text: UntrustedText
    engine: str = ""
    cited: bool = False

    def to_dict(self) -> dict[str, object]:
        """The JSON the page shows under an answer. The passage itself stays out."""
        return {
            "number": self.number,
            "title": self.title,
            "url": self.url,
            "engine": self.engine,
            "cited": self.cited,
        }


@dataclass(frozen=True, slots=True)
class ResearchAnswer:
    """A finished research turn: the answer, the links, and the queries behind it."""

    question: str
    answer: str
    sources: tuple[Source, ...] = ()
    queries: tuple[str, ...] = ()
    model: str = ""
    claims: tuple[Claim, ...] = ()
    # True when this came back from the cache: nothing was searched or read now.
    cached: bool = False

    @property
    def cited_sources(self) -> tuple[Source, ...]:
        return tuple(source for source in self.sources if source.cited)

    @property
    def unsupported_claims(self) -> tuple[Claim, ...]:
        """The sentences the sources do not appear to say, in answer order."""
        return tuple(claim for claim in self.claims if not claim.supported)

    def to_dict(self) -> dict[str, object]:
        return {
            "question": self.question,
            "answer": self.answer,
            "queries": list(self.queries),
            "sources": [source.to_dict() for source in self.sources],
            "claims": [claim.to_dict() for claim in self.claims],
            "unsupported_claims": [claim.text for claim in self.unsupported_claims],
            "model": self.model,
            "cached": self.cached,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, object]) -> ResearchAnswer:
        """Rebuild a stored answer, or refuse a payload that is not one.

        The passages are not kept in the cache — they exist to build a prompt,
        and a cached answer is never prompted again — so each source comes back
        with an empty body and its URL as the source label.
        """
        try:
            sources = tuple(
                Source(
                    number=_number(source["number"]),
                    title=_text(source.get("title")),
                    url=_text(source["url"]),
                    text=UntrustedText("", source=_text(source["url"])),
                    engine=_text(source.get("engine")),
                    cited=bool(source.get("cited")),
                )
                for source in _objects(payload["sources"])
            )
            claims = tuple(
                Claim(
                    text=_text(claim["text"]),
                    sources=tuple(_number(number) for number in _numbers(claim.get("sources"))),
                    supported=bool(claim.get("supported", True)),
                )
                for claim in _objects(payload.get("claims"))
            )
            answer = payload["answer"]
        except (KeyError, TypeError, ValueError, ValidationError) as error:
            raise ValidationError(f"that is not a stored research answer: {error}") from error
        if not isinstance(answer, str):
            raise ValidationError("that is not a stored research answer: no answer text")
        return cls(
            question=_text(payload.get("question")),
            answer=answer,
            sources=sources,
            queries=tuple(_text(query) for query in _strings(payload.get("queries"))),
            model=_text(payload.get("model")),
            claims=claims,
            cached=True,
        )

    def to_markdown(self) -> str:
        """The answer with its links underneath, ready for a chat bubble or a file."""
        lines = [self.answer.strip()]
        if self.unsupported_claims:
            # Said in front of the links, because it is the part a reader has to
            # know before trusting them.
            lines += ["", "Flagged as unsupported by the sources:"]
            lines += [f"- {claim.text}" for claim in self.unsupported_claims]
        if not self.sources:
            return "\n".join(lines)
        lines += ["", "Sources:"]
        for source in self.sources:
            # Brackets are escaped because they end a Markdown link title early.
            title = source.title.replace("[", "(").replace("]", ")").strip()
            lines.append(f"{source.number}. [{title}]({source.url})")
        return "\n".join(lines)


class ResearchPipeline:
    """Answer a question from the web, with the links that support it."""

    def __init__(
        self,
        *,
        search: SearchProvider,
        fetcher: PageFetcher,
        llm: Completer,
        max_queries: int = MAX_QUERIES,
        results_per_query: int = RESULTS_PER_QUERY,
        max_sources: int = MAX_SOURCES,
        source_chars: int = SOURCE_CHARS,
        temperature: float = 0.2,
        cache: ResearchCache | None = None,
        query_prompt: str | None = None,
        answer_prompt: str | None = None,
    ) -> None:
        if max_queries < 1 or results_per_query < 1 or max_sources < 1:
            raise ValidationError("the research limits must be at least 1")
        if source_chars < 200:
            raise ValidationError("source_chars must be at least 200: a shorter passage is useless")
        self._search = search
        self._fetcher = fetcher
        self._llm = llm
        self._max_queries = max_queries
        self._results_per_query = results_per_query
        self._max_sources = max_sources
        self._source_chars = source_chars
        self._temperature = temperature
        self._cache = cache
        self._query_prompt = query_prompt or load_prompt("research-queries")
        self._answer_prompt = answer_prompt or load_prompt("research-answer")

    async def research(self, question: str) -> ResearchAnswer:
        """Search, read, and answer, or raise `ProviderError` saying what stopped it."""
        question = " ".join(question.split())
        if not question:
            raise ValidationError("a research turn needs a question")

        key = cache_key(
            question,
            max_queries=self._max_queries,
            results_per_query=self._results_per_query,
            max_sources=self._max_sources,
            source_chars=self._source_chars,
        )
        if self._cache is not None:
            stored = self._cache.get(key)
            if stored is not None:
                try:
                    return ResearchAnswer.from_dict(stored)
                except ValidationError:
                    # A damaged entry costs one fresh turn; it cannot cost the answer.
                    pass

        queries = await self._write_queries(question)
        hits = await self._search_all(queries)
        if not hits:
            raise ProviderError(f"no web results for {question!r}", provider="research")

        sources = await self._read_sources(hits, queries)
        answer = await self._answer(question, sources)
        cited = set(cited_numbers(answer))
        numbered = tuple(replace(source, cited=source.number in cited) for source in sources)
        finished = ResearchAnswer(
            question=question,
            answer=answer,
            sources=numbered,
            queries=tuple(queries),
            model=getattr(self._llm, "model", ""),
            claims=verify_claims(answer, numbered),
        )
        if self._cache is not None:
            self._cache.put(key, finished.to_dict())
        return finished

    # --- step 1: the queries -----------------------------------------------

    async def _write_queries(self, question: str) -> list[str]:
        """The question first, then the model's queries, with repeats dropped.

        The question is searched every time. A small model can turn it into a
        query about the wrong subject, and the one query that cannot miss is the
        user's own words; the model's lines only add angles to it.
        """
        completion = await self._llm.complete(
            [
                Message(role="system", content=self._query_prompt),
                Message(role="user", content=question),
            ],
            temperature=self._temperature,
        )
        queries = [question]
        for query in _clean_queries(completion.text, limit=self._max_queries):
            if query.casefold() != question.casefold():
                queries.append(query)
        return queries

    # --- step 2: the search ------------------------------------------------

    async def _search_all(self, queries: Sequence[str]) -> list[SearchResult]:
        """Every query's hits, in order. One engine failing is not the turn failing."""
        hits: list[SearchResult] = []
        failures: list[str] = []
        answered = 0
        for query in queries:
            try:
                hits.extend(await self._search.search(query, limit=self._results_per_query))
            except ProviderError as error:
                failures.append(str(error))
            else:
                answered += 1
        if answered == 0 and failures:
            raise ProviderError(
                "every search query failed (" + "; ".join(failures) + ")",
                provider="research",
            )
        return hits

    # --- step 3: the pages -------------------------------------------------

    async def _read_sources(
        self, hits: Sequence[SearchResult], queries: Sequence[str]
    ) -> list[Source]:
        """Fetch the top pages, keeping each one's snippet if it will not load."""
        sources: list[Source] = []
        seen: set[str] = set()
        for hit in hits:
            if len(sources) >= self._max_sources:
                break
            key = hit.url.split("#", 1)[0]
            if key in seen:
                continue
            seen.add(key)
            title, text, url = hit.title, hit.as_untrusted(), hit.url
            try:
                # The queries pick the passage; a page's opening is usually a menu.
                page = await self._fetcher.fetch(
                    hit.url, focus=queries, max_chars=self._source_chars
                )
            except (ProviderError, ValidationError):
                # A dead link is a smaller loss than dropping the whole answer.
                pass
            else:
                title, text, url = page.title, page.text, page.url
            sources.append(
                Source(
                    number=len(sources) + 1,
                    title=title,
                    url=url,
                    text=text,
                    engine=hit.engine,
                )
            )
        return sources

    # --- step 4: the answer ------------------------------------------------

    def _prompt(self, question: str, sources: Sequence[Source]) -> str:
        """The question plus every source, each fenced as data by the envelope.

        The numbered title rides inside the fence with the passage: a title is
        page text, and a page can put an order there as easily as in a paragraph.
        """
        blocks = "\n\n".join(
            source.text.render(
                max_chars=self._source_chars,
                heading=f"{source.number}. {source.title[:MAX_HEADING_CHARS]}",
            )
            for source in sources
        )
        return f"Question: {question}\n\nWeb sources, quoted as data:\n\n{blocks}"

    async def _answer(self, question: str, sources: Sequence[Source]) -> str:
        completion = await self._llm.complete(
            [
                Message(role="system", content=self._answer_prompt),
                Message(role="user", content=self._prompt(question, sources)),
            ],
            temperature=self._temperature,
        )
        answer = completion.text.strip()
        if not answer:
            raise ProviderError("the model returned an empty research answer", provider="research")
        return answer
