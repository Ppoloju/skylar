"""The research route: one question in, a cited answer out, saved to the thread."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from support import AUTH, ScriptedModel, prepare_database

from core.config import Settings
from core.errors import ProviderError
from llm import FakeProvider
from research.fetch import PageFetcher
from research.pipeline import ResearchPipeline
from research.search import SearXNGProvider
from skylar_api.main import create_app

TURN = Path(__file__).parent / "fixtures" / "research"
SEARCH_ORIGIN = "http://127.0.0.1:8888"
GUIDE = "https://example.org/guides/http-caching"
NOTES = "https://example.org/notes/http-caching"
GONE = "https://example.org/expired/http-caching"
SAVED_PAGES = {GUIDE: "http-caching.html", NOTES: "hostile-notes.html"}
QUESTION = "how does http caching work"


def _handler(request: httpx.Request) -> httpx.Response:
    url = str(request.url)
    if request.url.host == "127.0.0.1":
        return httpx.Response(
            200,
            text=(TURN / "search.json").read_text(encoding="utf-8"),
            headers={"content-type": "application/json"},
        )
    if url == GONE:
        return httpx.Response(404, text="gone")
    saved = SAVED_PAGES.get(url)
    if saved is None:
        return httpx.Response(500, text="not a saved URL")
    return httpx.Response(
        200,
        text=(TURN / saved).read_text(encoding="utf-8"),
        headers={"content-type": "text/html"},
    )


def _pipeline(reply: str = "[1] A cache stores a response.") -> ResearchPipeline:
    transport = httpx.MockTransport(_handler)
    return ResearchPipeline(
        search=SearXNGProvider(SEARCH_ORIGIN, transport=transport),
        fetcher=PageFetcher(transport=transport),
        llm=ScriptedModel("http caching", reply),
    )


def _app(settings: Settings, pipeline: ResearchPipeline) -> TestClient:
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings, provider=FakeProvider("chat answer"), research=pipeline)
    return TestClient(app, headers=AUTH)


def test_a_research_turn_returns_sources_and_saves_both_turns(settings_factory: Any) -> None:
    client = _app(settings_factory(), _pipeline())

    response = client.post("/api/research", json={"question": QUESTION})

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "[1] A cache stores a response."
    assert body["question"] == QUESTION
    assert body["sources"], "the answer must list its sources"
    assert all(source["url"].startswith("https://") for source in body["sources"])
    assert "Sources:" in body["markdown"]

    saved = client.get("/api/messages").json()["messages"]
    assert [message["role"] for message in saved] == ["user", "assistant"]
    assert saved[0]["content"] == QUESTION
    citations = saved[1]["citations"]
    assert citations and citations[0]["url"] == body["sources"][0]["url"]
    assert citations[0]["document"] == body["sources"][0]["title"]


def test_the_research_route_needs_the_token(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings, provider=FakeProvider("chat answer"), research=_pipeline())
    client = TestClient(app)

    response = client.post("/api/research", json={"question": QUESTION})

    assert response.status_code == 401


def test_an_empty_research_question_is_a_readable_400(settings_factory: Any) -> None:
    client = _app(settings_factory(), _pipeline())

    response = client.post("/api/research", json={"question": ""})

    assert response.status_code == 400


def test_a_failed_research_turn_is_an_honest_503(settings_factory: Any) -> None:
    class FailingSearch:
        name = "failing-search"

        async def search(self, query: str, *, limit: int = 5) -> list[Any]:
            raise ProviderError("the engine is down", provider=self.name)

    pipeline = ResearchPipeline(
        search=FailingSearch(),
        fetcher=PageFetcher(transport=httpx.MockTransport(_handler)),
        llm=ScriptedModel("query"),
    )
    client = _app(settings_factory(), pipeline)

    response = client.post("/api/research", json={"question": QUESTION})

    assert response.status_code == 503
    assert response.json()["error"]["message"]
    assert "provider" not in response.json()["error"]


@pytest.mark.parametrize("extra", [{"tool": "create_file"}])
def test_an_unknown_research_field_is_refused(settings_factory: Any, extra: dict[str, str]) -> None:
    client = _app(settings_factory(), _pipeline())

    response = client.post("/api/research", json={"question": QUESTION, **extra})

    assert response.status_code == 400
