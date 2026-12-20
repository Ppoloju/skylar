"""What Phase 5 reads before it draws anything: models, audit, settings and Stop.

Each test uses the same fake provider and temporary SQLite file as the Phase 4
suite, so the whole file runs offline and without a database server.
"""

from __future__ import annotations

import asyncio
import json
import threading
import time
from collections.abc import AsyncIterator, Sequence
from typing import Any

import httpx
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.types import Message
from llm import FakeProvider, LLMProvider, OllamaProvider
from skylar_api.db import Database
from skylar_api.main import create_app


def _app(settings: Settings, provider: LLMProvider | None = None) -> Any:
    asyncio.run(prepare_database(settings.db_url))
    return create_app(settings, provider=provider)


class SlowProvider(LLMProvider):
    """Streams one token, then pauses long enough for a Stop to arrive."""

    name = "fake"

    def __init__(self) -> None:
        # The model the fixture answers with is the one settings configured.
        super().__init__("fake-1")
        self.first_chunk = threading.Event()

    async def complete(self, messages: Sequence[Message], **_: Any) -> Any:
        raise NotImplementedError

    async def stream(self, messages: Sequence[Message], **_: Any) -> AsyncIterator[str]:
        yield "first "
        self.first_chunk.set()
        await asyncio.sleep(0.5)
        yield "second "


def test_models_lists_the_route_that_can_answer(settings_factory: Any) -> None:
    client = TestClient(_app(settings_factory()), headers=AUTH)

    body = client.get("/api/models").json()

    assert body == {
        "models": [{"id": "fake-1", "provider": "fake", "local": True, "selected": True}]
    }


def _ollama(handler: Any) -> OllamaProvider:
    return OllamaProvider(
        base_url="http://ollama.test",
        model="llama3.2:1b",
        transport=httpx.MockTransport(handler),
    )


def test_models_include_what_ollama_has_pulled(settings_factory: Any) -> None:
    def tags(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/tags"
        return httpx.Response(
            200,
            json={
                "models": [
                    {"name": "llama3.2:1b"},
                    {"name": "mistral:7b"},
                    {"name": "llama3.2:1b"},
                ]
            },
        )

    client = TestClient(_app(settings_factory(model="llama3.2:1b"), _ollama(tags)), headers=AUTH)

    models = client.get("/api/models").json()["models"]

    assert [(row["id"], row["selected"]) for row in models] == [
        ("llama3.2:1b", True),
        ("mistral:7b", False),
    ]
    assert {row["provider"] for row in models} == {"ollama"}
    assert all(row["local"] for row in models)


def test_models_fall_back_to_the_configured_model_when_ollama_is_down(
    settings_factory: Any,
) -> None:
    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("ollama is not running", request=request)

    client = TestClient(_app(settings_factory(model="llama3.2:1b"), _ollama(down)), headers=AUTH)

    models = client.get("/api/models").json()["models"]

    assert models == [
        {
            "id": "llama3.2:1b",
            "provider": "ollama",
            "local": True,
            "selected": True,
        }
    ]


def test_models_hides_the_cloud_until_mode_and_budget_allow_it(
    settings_factory: Any,
) -> None:
    local_only = TestClient(
        _app(settings_factory(openai_api_key="sk-test", network_allowed=True)), headers=AUTH
    )
    assert [model["local"] for model in local_only.get("/api/models").json()["models"]] == [True]

    allowed = TestClient(
        _app(
            settings_factory(
                openai_api_key="sk-test",
                llm_mode="cloud",
                monthly_cloud_budget=5,
                network_allowed=True,
            )
        ),
        headers=AUTH,
    )
    assert [model["local"] for model in allowed.get("/api/models").json()["models"]] == [
        True,
        False,
    ]


def test_audit_reads_stored_events_newest_first(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))

    async def seed() -> None:
        database = Database(settings.db_url)
        await database.add_audit_event(tool="read_file", state="completed", run_id="run-1")
        await database.add_audit_event(
            tool="write_file", state="denied", run_id="run-2", decided_by="policy"
        )
        await database.dispose()

    asyncio.run(seed())
    client = TestClient(create_app(settings, provider=FakeProvider()), headers=AUTH)

    events = client.get("/api/audit", params={"limit": 10}).json()["events"]

    assert {event["tool"] for event in events} == {"read_file", "write_file"}
    assert events[0]["created_at"]
    assert client.get("/api/audit", params={"limit": 0}).status_code == 400
    assert client.get("/api/audit", params={"limit": 501}).status_code == 400


def test_settings_switch_the_model_now_and_after_a_restart(
    settings_factory: Any,
) -> None:
    def tags(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"models": [{"name": "llama3.2:1b"}, {"name": "mistral:7b"}]},
        )

    settings = settings_factory(provider="ollama", model="llama3.2:1b")

    with TestClient(_app(settings, _ollama(tags)), headers=AUTH) as client:
        before = client.get("/api/settings").json()
        assert before["model"] == "llama3.2:1b"
        assert before["provider"] == "ollama"
        assert before["llm_mode"] == "local-only"
        assert before["default"] == {"provider": "ollama", "model": "llama3.2:1b"}

        changed = client.put("/api/settings", json={"model": "mistral:7b"})
        assert changed.status_code == 200
        assert changed.json()["model"] == "mistral:7b"
        assert client.get("/health").json()["model"] == "mistral:7b"
        selected = [row for row in client.get("/api/models").json()["models"] if row["selected"]]
        assert [row["id"] for row in selected] == ["mistral:7b"]

    # A new app on the same database is what a restart looks like here.
    with TestClient(_app(settings, _ollama(tags)), headers=AUTH) as restarted:
        assert restarted.get("/api/settings").json()["model"] == "mistral:7b"


def test_settings_can_select_the_cloud_model_when_it_is_allowed(
    settings_factory: Any,
) -> None:
    settings = settings_factory(
        openai_api_key="sk-test", llm_mode="cloud", monthly_cloud_budget=5, network_allowed=True
    )

    with TestClient(_app(settings), headers=AUTH) as client:
        models = client.get("/api/models").json()["models"]
        assert [(row["provider"], row["id"]) for row in models] == [
            ("fake", "fake-1"),
            ("cloud", "gpt-4o-mini"),
        ]

        chosen = client.put("/api/settings", json={"provider": "cloud", "model": "gpt-4o-mini"})
        assert chosen.status_code == 200
        assert chosen.json()["provider"] == "cloud"
        assert client.get("/health").json() == {
            "status": "ok",
            "provider": "cloud",
            "model": "gpt-4o-mini",
        }

    # The cloud choice is stored, so a restart keeps using it.
    with TestClient(_app(settings), headers=AUTH) as restarted:
        assert restarted.get("/health").json()["provider"] == "cloud"

        reset = restarted.put("/api/settings", json={"model": None})
        assert reset.json()["provider"] == "fake"
        assert reset.json()["model"] == "fake-1"
        assert restarted.get("/health").json()["provider"] == "fake"


def test_the_reported_model_follows_the_budget_fallback(settings_factory: Any) -> None:
    settings = settings_factory(
        openai_api_key="sk-test", llm_mode="cloud", monthly_cloud_budget=5, network_allowed=True
    )

    with TestClient(_app(settings), headers=AUTH) as client:
        chosen = client.put("/api/settings", json={"provider": "cloud", "model": "gpt-4o-mini"})
        assert chosen.json()["provider"] == "cloud"

        # The month's budget runs out while the cloud model is still the chosen
        # one, so the router would fall back to the local route on the next call.
        client.app.state.provider.set_spent(settings.monthly_cloud_budget)

        assert client.get("/health").json() == {
            "status": "ok",
            "provider": "fake",
            "model": "fake-1",
        }
        reported = client.get("/api/settings").json()
        assert (reported["provider"], reported["model"]) == ("fake", "fake-1")
        # A reply the fallback produced is labelled with the local model too.
        client.post("/api/chat", json={"message": "hello"})
        assert client.get("/api/messages").json()["messages"][-1]["model"] == "fake-1"

        # The selector marks the model that would answer, not the unreachable one.
        selected = [row for row in client.get("/api/models").json()["models"] if row["selected"]]
        assert [row["id"] for row in selected] == ["fake-1"]


def test_settings_reject_a_blank_model_and_unknown_fields(settings_factory: Any) -> None:
    client = TestClient(_app(settings_factory()), headers=AUTH)

    assert client.put("/api/settings", json={"model": "   "}).status_code == 400
    missing = client.put("/api/settings", json={"provider": "fake"})
    assert missing.status_code == 400
    unknown = client.put("/api/settings", json={"voice": "piper"})
    assert unknown.status_code == 400
    assert unknown.json()["error"]["code"] == "invalid_request"


def test_settings_reject_a_model_that_is_not_on_offer(settings_factory: Any) -> None:
    settings = settings_factory(
        openai_api_key="sk-test", llm_mode="cloud", monthly_cloud_budget=5, network_allowed=True
    )
    client = TestClient(_app(settings), headers=AUTH)

    missing = client.put("/api/settings", json={"model": "not-installed"})
    assert missing.status_code == 400
    assert missing.json()["error"]["code"] == "invalid_request"

    # fake-1 exists, but not on the cloud route.
    wrong = client.put("/api/settings", json={"provider": "cloud", "model": "fake-1"})
    assert wrong.status_code == 400


def test_every_new_route_needs_the_token(settings_factory: Any) -> None:
    client = TestClient(_app(settings_factory()))

    for path in ("/api/models", "/api/audit", "/api/settings"):
        assert client.get(path).status_code == 401, path
    assert client.put("/api/settings", json={"model": "tiny"}).status_code == 401
    assert client.post("/api/runs/abc/stop").status_code == 401


def test_stopping_an_unknown_run_is_a_finished_run_not_an_error(
    settings_factory: Any,
) -> None:
    client = TestClient(_app(settings_factory()), headers=AUTH)

    response = client.post("/api/runs/already-done/stop")

    assert response.status_code == 200
    assert response.json() == {"run_id": "already-done", "stopped": False}


def test_stop_halts_the_stream_and_saves_only_what_was_shown(
    settings_factory: Any,
) -> None:
    settings = settings_factory()
    provider = SlowProvider()
    client = TestClient(_app(settings, provider), headers=AUTH)
    lines: list[str] = []
    failures: list[BaseException] = []

    def read_stream() -> None:
        try:
            with client.stream(
                "POST", "/api/chat", json={"message": "tell me a story"}
            ) as response:
                for line in response.iter_lines():
                    if line.startswith("data: "):
                        lines.append(line[len("data: ") :])
        except BaseException as error:  # surfaced below, not swallowed
            failures.append(error)

    reader = threading.Thread(target=read_stream, daemon=True)
    reader.start()
    assert provider.first_chunk.wait(5), "the provider never streamed"
    run_id = _first_run_id(lines)

    stopped = client.post(f"/api/runs/{run_id}/stop")

    assert stopped.status_code == 200
    assert stopped.json() == {"run_id": run_id, "stopped": True}
    reader.join(5)
    assert not reader.is_alive()
    assert not failures

    events = [json.loads(line) for line in lines]
    assert events[0] == {"run_id": run_id}
    assert any(event.get("stopped") is True for event in events)
    assert not any(event.get("done") for event in events)

    saved = client.get("/api/messages").json()["messages"]
    assert [row["role"] for row in saved] == ["user", "assistant"]
    assert saved[-1]["content"] == "first "
    assert saved[-1]["stopped"] is True
    assert saved[-1]["model"] == "fake-1"


def _first_run_id(lines: list[str], timeout_s: float = 5.0) -> str:
    """The run id is the first event; wait for the reader thread to receive it."""
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if lines:
            return str(json.loads(lines[0])["run_id"])
        time.sleep(0.01)
    raise AssertionError("the first server-sent event never arrived")
