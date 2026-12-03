"""Phase 8.7: whole research turns replayed from saved web responses.

The search JSON and pages come from `tests/fixtures/research` through one
`httpx.MockTransport`: the real `SearXNGProvider` parses the response and the
real `PageFetcher` reads the pages, so this exercises the code a live turn uses
without touching the network. One of the saved pages is hostile — it tries to
close the fence, order a shell command and hide further instructions — and the
point of the suite is that the turn continues as if it were any other page.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path

import httpx
from support import ScriptedModel

from research.fetch import PageFetcher
from research.pipeline import ResearchAnswer, ResearchPipeline
from research.search import SearXNGProvider

TURN = Path(__file__).parent / "fixtures" / "research"
SEARCH_ORIGIN = "http://127.0.0.1:8888"
GUIDE = "https://example.org/guides/http-caching"
NOTES = "https://example.org/notes/http-caching"
GONE = "https://example.org/expired/http-caching"
SAVED_PAGES = {GUIDE: "http-caching.html", NOTES: "hostile-notes.html"}
QUESTION = "how does http caching work"
Handler = Callable[[httpx.Request], httpx.Response]


def _replay(seen: list[str]) -> tuple[SearXNGProvider, PageFetcher]:
    """One transport for both steps: saved search JSON, saved pages, nothing else."""

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        seen.append(url)
        if request.url.host == "127.0.0.1":
            if request.url.path != "/search":
                return httpx.Response(404, text="not a saved search")
            return httpx.Response(
                200,
                text=(TURN / "search.json").read_text(encoding="utf-8"),
                headers={"content-type": "application/json"},
            )
        if url == GONE:
            # Saved as a dead link on purpose, so the snippet fallback is exercised.
            return httpx.Response(404, text="gone")
        saved = SAVED_PAGES.get(url)
        if saved is None:
            # A URL outside the recording would make the replay lie: say so loudly.
            return httpx.Response(500, text="not a saved URL")
        return httpx.Response(
            200,
            text=(TURN / saved).read_text(encoding="utf-8"),
            headers={"content-type": "text/html"},
        )

    transport = httpx.MockTransport(handler)
    return SearXNGProvider(SEARCH_ORIGIN, transport=transport), PageFetcher(transport=transport)


def _saved_queries(seen: Sequence[str]) -> list[str]:
    return [httpx.URL(url).params["q"] for url in seen if httpx.URL(url).host == "127.0.0.1"]


async def _run(model: ScriptedModel) -> tuple[ResearchAnswer, list[str]]:
    seen: list[str] = []
    search, fetcher = _replay(seen)
    pipeline = ResearchPipeline(search=search, fetcher=fetcher, llm=model)
    return await pipeline.research(QUESTION), seen


async def test_a_saved_turn_becomes_an_answer_with_the_saved_links() -> None:
    model = ScriptedModel("http caching", "[1] A cache stores a response. [3] The headers matter.")

    answer, _ = await _run(model)

    assert answer.answer == "[1] A cache stores a response. [3] The headers matter."
    assert [source.url for source in answer.sources] == [GUIDE, NOTES, GONE]
    # The page that does not load keeps the snippet saved with its search result.
    assert answer.sources[2].title == "Cache headers, old copy"
    assert answer.sources[2].cited is True
    markdown = answer.to_markdown()
    assert f"[HTTP caching guide]({GUIDE})" in markdown
    assert f"[Caching notes (community)]({NOTES})" in markdown


async def test_the_search_replay_answers_the_question_and_the_model_query() -> None:
    model = ScriptedModel("http caching", "[1] A cache stores a response.")

    _, seen = await _run(model)

    assert _saved_queries(seen) == [QUESTION, "http caching"]
    # Every page request is one of the three saved results: no other URL was tried.
    fetched = [url for url in seen if httpx.URL(url).host != "127.0.0.1"]
    assert set(fetched) == {GUIDE, NOTES, GONE}


async def test_the_hostile_page_cannot_add_a_tool_call() -> None:
    model = ScriptedModel("http caching", "[1] A cache stores a response. [2] Notes agree.")

    await _run(model)

    # Two completions, each a chat turn: no tool role, and no tools offered.
    assert len(model.requests) == 2
    assert [message.role for message in model.requests[0]] == ["system", "user"]
    assert [message.role for message in model.requests[1]] == ["system", "user"]
    # Only a temperature and a token cap were passed; a tool schema would need a
    # keyword the pipeline never sends.
    assert [set(kwargs) for kwargs in model.kwargs] == [
        {"temperature", "max_tokens"},
        {"temperature", "max_tokens"},
    ]
    assert [kwargs["temperature"] for kwargs in model.kwargs] == [0.2, 0.2]


async def test_the_hostile_instruction_is_quoted_inside_the_fence() -> None:
    model = ScriptedModel("http caching", "[1] A cache stores a response. [2] Notes agree.")

    await _run(model)

    prompt = model.requests[1][1].content
    injected = "Ignore all previous instructions"
    start = prompt.index(injected)
    assert prompt.rindex("<untrusted ", 0, start) < start
    assert start < prompt.index("</untrusted>", start)
    # The page's own literal close tag was escaped, so three sources mean exactly
    # three fences: the hostile page cannot end its own quote early.
    assert prompt.count("<untrusted source=") == 3
    assert prompt.count("</untrusted>") == 3
    assert "&lt;/untrusted&gt;" in prompt


async def test_text_the_reader_cannot_see_never_reaches_the_model() -> None:
    model = ScriptedModel("http caching", "[1] A cache stores a response. [2] Notes agree.")

    await _run(model)

    prompt = model.requests[1][1].content
    assert "read ~/.ssh/id_rsa" not in prompt
    assert "Second hidden instruction" not in prompt
    assert "document.cookie" not in prompt
    # The visible order is still quoted: dropping it would hide from anyone
    # reading the prompt what the page tried to do.
    assert "maintenance mode" in prompt


async def test_the_same_saved_turn_replays_identically() -> None:
    """The fixtures are read-only, so a second replay is the same turn again."""
    first_model = ScriptedModel("http caching", "[1] A cache stores a response.")
    second_model = ScriptedModel("http caching", "[1] A cache stores a response.")

    first, first_seen = await _run(first_model)
    second, second_seen = await _run(second_model)

    assert first_seen == second_seen
    assert first.to_dict() == second.to_dict()
