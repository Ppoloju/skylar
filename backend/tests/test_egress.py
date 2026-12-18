"""Phase 4 follow-up: local-only mode must make no outbound connections.

Every socket connect is wrapped. A stray telemetry call, an update check or an
accidental cloud request would land on a non-loopback address and fail this test,
which is exactly what it is for.
"""

from __future__ import annotations

import asyncio
import socket
from typing import Any

from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from llm import FakeProvider
from skylar_api.main import create_app

LOOPBACK = {"127.0.0.1", "::1", "localhost"}


def test_a_full_chat_makes_no_outbound_connections(settings_factory: Any, monkeypatch: Any) -> None:
    seen: list[str] = []
    real_connect = socket.socket.connect

    def guarded_connect(self: socket.socket, address: Any) -> Any:
        host = address[0] if isinstance(address, tuple) else str(address)
        seen.append(str(host))
        assert host in LOOPBACK, f"outbound connection to {host}"
        return real_connect(self, address)

    real_getaddrinfo = socket.getaddrinfo

    def guarded_getaddrinfo(host: Any, *args: Any, **kwargs: Any) -> Any:
        name = host[0] if isinstance(host, tuple) else str(host)
        assert name in LOOPBACK or name in {"", None}, f"lookup of {name}"
        return real_getaddrinfo(name, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", guarded_connect)
    monkeypatch.setattr(socket, "getaddrinfo", guarded_getaddrinfo)

    settings = settings_factory(llm_mode="local-only")
    asyncio.run(prepare_database(settings.db_url))
    client = TestClient(create_app(settings, provider=FakeProvider("a local answer")), headers=AUTH)

    with client.stream("POST", "/api/chat", json={"message": "hello"}) as response:
        body = "".join(response.iter_text())

    # The fake provider streams word by word, with a space after each word.
    assert '"delta": "local "' in body
    assert '"done": true' in body
    # The guard above fails on any other host; this pins the intent for a reader.
    assert all(host in LOOPBACK for host in seen)


def test_a_research_turn_makes_no_outbound_connections(settings_factory, monkeypatch) -> None:
    import asyncio as _asyncio

    import httpx
    from support import ScriptedModel

    from research.fetch import PageFetcher
    from research.pipeline import ResearchPipeline
    from research.search import SearXNGProvider

    seen: list[str] = []
    real_connect = __import__("socket").socket.connect
    import socket as _socket

    def guarded_connect(self, address):
        host = address[0] if isinstance(address, tuple) else str(address)
        seen.append(str(host))
        assert host in LOOPBACK, f"outbound connection to {host}"
        return real_connect(self, address)

    real_getaddrinfo = _socket.getaddrinfo

    def guarded_getaddrinfo(host, *args, **kwargs):
        name = host[0] if isinstance(host, tuple) else str(host)
        assert name in LOOPBACK or name in {"", None}, f"lookup of {name}"
        return real_getaddrinfo(name, *args, **kwargs)

    monkeypatch.setattr(_socket.socket, "connect", guarded_connect)
    monkeypatch.setattr(_socket, "getaddrinfo", guarded_getaddrinfo)

    from pathlib import Path

    TURN = Path(__file__).parent / "fixtures" / "research"
    SEARCH_ORIGIN = "http://127.0.0.1:8888"
    GUIDE = "https://example.org/guides/http-caching"
    NOTES = "https://example.org/notes/http-caching"
    GONE = "https://example.org/expired/http-caching"
    SAVED_PAGES = {GUIDE: "http-caching.html", NOTES: "hostile-notes.html"}
    QUESTION = "how does http caching work"

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if request.url.host == "127.0.0.1":
            if request.url.path != "/search":
                return httpx.Response(404, text="not a saved search")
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

    transport = httpx.MockTransport(handler)
    search = SearXNGProvider(SEARCH_ORIGIN, transport=transport)
    fetcher = PageFetcher(transport=transport)
    model = ScriptedModel("http caching", "[1] A cache stores a response.")
    pipeline = ResearchPipeline(search=search, fetcher=fetcher, llm=model)

    async def run() -> None:
        await pipeline.research(QUESTION)

    _asyncio.run(run())
    assert all(host in LOOPBACK for host in seen)


def test_the_research_route_makes_no_outbound_connections(settings_factory, monkeypatch) -> None:
    """The research half of the audit, through the API route the page calls.

    The search engine and the pages come from saved fixtures over a mock
    transport, so the only sockets the code under test could open are stray
    ones. The guard fails if the route adds a telemetry call, a cloud model
    check or anything else off this machine in local-only mode.
    """
    import httpx
    from support import ScriptedModel

    from research.fetch import PageFetcher
    from research.pipeline import ResearchPipeline
    from research.search import SearXNGProvider

    seen: list[str] = []
    real_connect = socket.socket.connect

    def guarded_connect(self, address):
        host = address[0] if isinstance(address, tuple) else str(address)
        seen.append(str(host))
        assert host in LOOPBACK, f"outbound connection to {host}"
        return real_connect(self, address)

    real_getaddrinfo = socket.getaddrinfo

    def guarded_getaddrinfo(host, *args, **kwargs):
        name = host[0] if isinstance(host, tuple) else str(host)
        assert name in LOOPBACK or name in {"", None}, f"lookup of {name}"
        return real_getaddrinfo(name, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", guarded_connect)
    monkeypatch.setattr(socket, "getaddrinfo", guarded_getaddrinfo)

    from pathlib import Path

    turn = Path(__file__).parent / "fixtures" / "research"
    saved_pages = {
        "https://example.org/guides/http-caching": "http-caching.html",
        "https://example.org/notes/http-caching": "hostile-notes.html",
    }

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "127.0.0.1":
            return httpx.Response(
                200,
                text=(turn / "search.json").read_text(encoding="utf-8"),
                headers={"content-type": "application/json"},
            )
        page = saved_pages.get(str(request.url))
        if page is None:
            return httpx.Response(404, text="not a saved URL")
        return httpx.Response(
            200,
            text=(turn / page).read_text(encoding="utf-8"),
            headers={"content-type": "text/html"},
        )

    transport = httpx.MockTransport(handler)
    pipeline = ResearchPipeline(
        search=SearXNGProvider("http://127.0.0.1:8888", transport=transport),
        fetcher=PageFetcher(transport=transport),
        llm=ScriptedModel("http caching", "[1] A cache stores a response."),
    )
    settings = settings_factory(llm_mode="local-only")
    asyncio.run(prepare_database(settings.db_url))
    client = TestClient(
        create_app(settings, provider=FakeProvider("a local answer"), research=pipeline),
        headers=AUTH,
    )

    response = client.post("/api/research", json={"question": "how does http caching work"})

    assert response.status_code == 200
    assert response.json()["sources"]
    assert all(host in LOOPBACK for host in seen)
