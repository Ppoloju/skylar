"""Phase 8.6: a question asked twice is searched and fetched once."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable, Sequence
from pathlib import Path

import httpx
import pytest

from core.errors import ProviderError, ValidationError
from core.types import Message
from llm.types import Completion
from research.cache import DEFAULT_TTL_S, SQLiteResearchCache, cache_key
from research.fetch import PageFetcher
from research.pipeline import ResearchAnswer, ResearchPipeline
from research.search import SearchResult

PAGES = Path(__file__).parent / "fixtures" / "pages"
ARTICLE = (PAGES / "article.html").read_text(encoding="utf-8")
CACHING = "https://example.org/caching"
LIMITS = {"max_queries": 3, "results_per_query": 4, "max_sources": 3, "source_chars": 2_500}
Handler = Callable[[httpx.Request], httpx.Response]


class FakeSearch:
    name = "fake-search"

    def __init__(self, results: Sequence[SearchResult] = ()) -> None:
        self.calls: list[str] = []
        self._results = list(results)

    async def search(self, query: str, *, limit: int = 5) -> list[SearchResult]:
        self.calls.append(query)
        return self._results[:limit]


class ScriptedModel:
    model = "scripted-1"

    def __init__(self, *replies: str) -> None:
        self.replies = list(replies)
        self.requests: list[list[Message]] = []

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        del temperature, max_tokens
        self.requests.append(list(messages))
        return Completion(
            text=self.replies.pop(0) if self.replies else "",
            model=self.model,
            provider="scripted",
        )


def _hits() -> list[SearchResult]:
    return [SearchResult(title="Page 1", url=CACHING, snippet="A snippet.", engine="fake")]


def _pipeline(
    model: ScriptedModel,
    search: FakeSearch,
    *,
    cache: SQLiteResearchCache | None,
    seen: list[str] | None = None,
    **kwargs: object,
) -> ResearchPipeline:
    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if seen is not None:
            seen.append(url)
        if url != CACHING:
            return httpx.Response(404, text="missing")
        return httpx.Response(200, text=ARTICLE, headers={"content-type": "text/html"})

    fetcher = PageFetcher(transport=httpx.MockTransport(handler))
    return ResearchPipeline(search=search, fetcher=fetcher, llm=model, cache=cache, **kwargs)  # type: ignore[arg-type]


def test_the_key_ignores_case_and_spacing_but_not_the_limits() -> None:
    same = cache_key("  What   is a CACHE ", **LIMITS)

    assert same == cache_key("what is a cache", **LIMITS)
    assert same != cache_key("what is a cache", **{**LIMITS, "max_sources": 2})
    assert cache_key("one", **LIMITS) != cache_key("two", **LIMITS)


async def test_a_repeated_question_is_not_searched_or_fetched_again(tmp_path: Path) -> None:
    model = ScriptedModel("caching", "Caching saves a request [1].")
    search = FakeSearch(_hits())
    seen: list[str] = []
    cache = SQLiteResearchCache(tmp_path / "cache.db")
    pipeline = _pipeline(model, search, cache=cache, seen=seen)

    first = await pipeline.research("how does caching work")
    second = await pipeline.research("how does caching work")

    assert first.cached is False
    assert second.cached is True
    # One search and one fetch for two identical questions; the model ran once.
    assert search.calls == ["how does caching work", "caching"]
    assert seen == [CACHING]
    assert len(model.requests) == 2
    assert second.answer == first.answer
    assert [source.url for source in second.sources] == [CACHING]
    assert second.sources[0].cited is True


async def test_the_answer_survives_a_new_pipeline_on_the_same_file(tmp_path: Path) -> None:
    path = tmp_path / "cache.db"
    model = ScriptedModel("caching", "Caching saves a request [1].")
    await _pipeline(model, FakeSearch(_hits()), cache=SQLiteResearchCache(path)).research(
        "how does caching work"
    )

    # A fresh process reading the same file answers with no model reply left.
    later = ScriptedModel()
    again = await _pipeline(later, FakeSearch(_hits()), cache=SQLiteResearchCache(path)).research(
        "how does caching work"
    )

    assert again.cached is True
    assert again.answer == "Caching saves a request [1]."
    assert later.requests == []


async def test_a_different_limit_is_a_different_question(tmp_path: Path) -> None:
    cache = SQLiteResearchCache(tmp_path / "cache.db")
    model = ScriptedModel("caching", "Caching saves a request [1].")
    search = FakeSearch(_hits())
    await _pipeline(model, search, cache=cache).research("how does caching work")

    with pytest.raises(ProviderError):
        # No replies left: a real second run would have to reach the model.
        await _pipeline(model, search, cache=cache, max_sources=2).research("how does caching work")
    assert search.calls == ["how does caching work", "caching", "how does caching work"]


async def test_an_expired_answer_is_searched_again(tmp_path: Path) -> None:
    now = [1_000.0]
    cache = SQLiteResearchCache(tmp_path / "cache.db", ttl_s=60, clock=lambda: now[0])
    model = ScriptedModel("caching", "Caching saves a request [1].")
    search = FakeSearch(_hits())
    pipeline = _pipeline(model, search, cache=cache)
    await pipeline.research("how does caching work")

    now[0] += 61
    model.replies = ["caching", "Caching saves a request [1]."]
    after = await pipeline.research("how does caching work")

    assert after.cached is False
    assert search.calls.count("how does caching work") == 2


async def test_a_damaged_row_is_a_miss_not_a_failure(tmp_path: Path) -> None:
    path = tmp_path / "cache.db"
    cache = SQLiteResearchCache(path)
    with sqlite3.connect(path) as connection:
        connection.execute(
            "INSERT INTO research_cache (key, payload, stored_at) VALUES (?, ?, ?)",
            (cache_key("how does caching work", **LIMITS), "{not json", 0.0),
        )
        connection.commit()

    model = ScriptedModel("caching", "Caching saves a request [1].")
    answer = await _pipeline(model, FakeSearch(_hits()), cache=cache).research(
        "how does caching work"
    )

    assert answer.cached is False
    assert answer.answer == "Caching saves a request [1]."


async def test_a_failed_turn_is_not_cached(tmp_path: Path) -> None:
    cache = SQLiteResearchCache(tmp_path / "cache.db")
    model = ScriptedModel("nothing", "nothing")
    pipeline = _pipeline(model, FakeSearch([]), cache=cache)

    with pytest.raises(ProviderError):
        await pipeline.research("anything")

    assert cache.get(cache_key("anything", **LIMITS)) is None


async def test_the_flag_on_an_unsupported_claim_survives_the_cache(tmp_path: Path) -> None:
    model = ScriptedModel(
        "caching",
        "Caching saves a request [1]. Caching was invented by Alan Turing in 1953.",
    )
    pipeline = _pipeline(
        model, FakeSearch(_hits()), cache=SQLiteResearchCache(tmp_path / "cache.db")
    )
    await pipeline.research("how does caching work")

    again = await pipeline.research("how does caching work")

    assert again.cached is True
    assert [claim.supported for claim in again.claims] == [True, False]
    assert "Flagged as unsupported by the sources" in again.to_markdown()


def test_a_payload_that_is_not_an_answer_is_refused() -> None:
    with pytest.raises(ValidationError):
        ResearchAnswer.from_dict({"answer": 3})
    with pytest.raises(ValidationError):
        ResearchAnswer.from_dict({"sources": [{"title": "no number"}], "answer": "x"})


def test_a_cache_with_no_lifetime_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        SQLiteResearchCache(tmp_path / "cache.db", ttl_s=0)


def test_the_default_lifetime_is_hours_not_seconds() -> None:
    assert DEFAULT_TTL_S >= 60 * 60
