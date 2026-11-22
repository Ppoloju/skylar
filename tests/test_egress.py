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
