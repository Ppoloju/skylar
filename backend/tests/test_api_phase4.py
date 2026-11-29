"""Phase 4: the tokened API, one error shape, limits, history and saved spend."""

from __future__ import annotations

import asyncio
from typing import Any

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.errors import ConfigError
from llm import FakeProvider
from skylar_api.db import Database
from skylar_api.main import create_app


def _app(settings: Settings, *, text: str = "Streamed reply from a fake.") -> Any:
    asyncio.run(prepare_database(settings.db_url))
    return create_app(settings, provider=FakeProvider(text))


def _client(settings: Settings, *, text: str = "Streamed reply from a fake.") -> TestClient:
    return TestClient(_app(settings, text=text), headers=AUTH)


def test_health_and_version_describe_the_running_build(settings_factory: Any) -> None:
    client = _client(settings_factory())

    health = client.get("/health")
    assert health.json() == {"status": "ok", "provider": "fake", "model": "fake-1"}

    version = client.get("/version").json()
    assert version["name"] == "skylar-api"
    assert version["version"]
    assert version["build"]
    assert version["python"].startswith("3.")


def test_every_data_route_needs_the_token(settings_factory: Any) -> None:
    client = TestClient(_app(settings_factory()))

    for path in ("/health", "/version", "/api/messages", "/api/conversations"):
        assert client.get(path).status_code == 401, path
    assert client.post("/api/chat", json={"message": "hi"}).status_code == 401
    assert client.get("/api/messages", headers={"Authorization": "Bearer wrong"}).status_code == 401


def test_an_api_without_a_token_refuses_to_start(settings_factory: Any) -> None:
    with pytest.raises(ConfigError) as caught:
        create_app(settings_factory(access_token=""))

    assert "SKYLAR_ACCESS_TOKEN" in str(caught.value)


def test_an_open_api_must_be_asked_for_explicitly(settings_factory: Any) -> None:
    settings = settings_factory(access_token="", allow_unauthenticated=True)
    assert TestClient(_app(settings)).get("/health").status_code == 200


def test_errors_have_one_shape_and_a_request_id(settings_factory: Any) -> None:
    client = _client(settings_factory())

    response = client.get("/does-not-exist")

    assert response.status_code == 404
    error = response.json()["error"]
    assert error["code"] == "not_found"
    assert error["message"]
    assert error["request_id"]
    assert response.headers["x-request-id"] == error["request_id"]


def test_invalid_body_is_a_readable_400(settings_factory: Any) -> None:
    client = _client(settings_factory())

    response = client.post("/api/chat", json={"message": ""})

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_request"
    assert "message" in response.json()["error"]["message"]


def test_a_body_over_the_limit_is_rejected_before_the_model(settings_factory: Any) -> None:
    client = _client(settings_factory(max_request_bytes=1024))

    response = client.post("/api/chat", json={"message": "x" * 4000})

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "too_large"


def test_chat_has_its_own_rate_limit(settings_factory: Any) -> None:
    client = _client(settings_factory(chat_rate_limit_per_minute=1))

    assert client.post("/api/chat", json={"message": "one"}).status_code == 200
    limited = client.post("/api/chat", json={"message": "two"})

    assert limited.status_code == 429
    assert limited.json()["error"]["code"] == "rate_limited"
    assert int(limited.headers["retry-after"]) >= 1


def test_chat_streams_and_saves_both_messages(settings_factory: Any) -> None:
    client = _client(settings_factory())

    with client.stream("POST", "/api/chat", json={"message": "hello there"}) as response:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        body = "".join(response.iter_text())

    assert "Streamed" in body
    assert '"done": true' in body

    saved = client.get("/api/messages").json()["messages"]
    assert [row["role"] for row in saved] == ["user", "assistant"]
    assert saved[0]["content"] == "hello there"
    assert saved[1]["content"].strip() == "Streamed reply from a fake."
    assert saved[1]["stopped"] is False


def test_a_conversation_row_is_created_and_listed(settings_factory: Any) -> None:
    client = _client(settings_factory())
    client.post("/api/chat", json={"message": "hello", "conversation_id": "work"})

    conversations = client.get("/api/conversations").json()["conversations"]

    assert [row["id"] for row in conversations] == ["work"]


def test_history_survives_a_restart(settings_factory: Any) -> None:
    settings = settings_factory()
    with _client(settings).stream("POST", "/api/chat", json={"message": "remember me"}) as response:
        assert "".join(response.iter_text())

    # A new app object on the same database is what a restart looks like here.
    restarted = TestClient(_app(settings), headers=AUTH)
    saved = restarted.get("/api/messages").json()["messages"]
    assert next(row["content"] for row in saved) == "remember me"
    assert len(saved) == 2


def test_messages_are_filtered_by_conversation(settings_factory: Any) -> None:
    client = _client(settings_factory())
    client.post("/api/chat", json={"message": "first", "conversation_id": "one"})
    client.post("/api/chat", json={"message": "second", "conversation_id": "two"})

    one = client.get("/api/messages", params={"conversation_id": "one"}).json()["messages"]

    assert [row["content"].strip() for row in one] == ["first", "Streamed reply from a fake."]
    assert {row["conversation_id"] for row in one} == {"one"}


def test_allowed_origin_gets_cors_headers_and_others_do_not(settings_factory: Any) -> None:
    client = _client(settings_factory())

    allowed = client.get("/health", headers={"Origin": "http://localhost:5173"})
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"

    foreign = client.get("/health", headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in foreign.headers


async def test_audit_events_and_month_spend_are_stored(settings_factory: Any) -> None:
    settings = settings_factory()
    await prepare_database(settings.db_url)
    database = Database(settings.db_url)

    event_id = await database.add_audit_event(
        tool="read_file", state="attempted", run_id="run-1", decided_by="policy"
    )
    total = await database.add_spend(0.25, "2026-11")

    events = await database.audit_events()
    assert events[0]["id"] == event_id
    assert events[0]["state"] == "attempted"
    assert await database.month_spend("2026-11") == pytest.approx(0.25)
    assert total == pytest.approx(0.25)
    assert await database.month_spend("2026-12") == 0.0
    await database.dispose()
