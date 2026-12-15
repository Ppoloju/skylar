"""Hardening task 22: one kill switch stops runs, agents, voice and tool access.

A run held open is registered in the registry, the switch is pressed, and that
run's stop flag is set. While the switch is on, every route that could start an
agent, a chat turn, a microphone clip or a tool call refuses with ``kill_switch``.
After release, normal work starts again.
"""

from __future__ import annotations

import asyncio
from typing import Any

from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from llm import FakeProvider
from skylar_api.main import create_app
from skylar_api.runs import KillSwitch, RunRegistry


def _client(settings: Settings) -> TestClient:
    asyncio.run(prepare_database(settings.db_url))
    return TestClient(create_app(settings, provider=FakeProvider()), headers=AUTH)


def test_kill_switch_blocks_new_work_until_released(settings_factory: Any) -> None:
    client = _client(settings_factory())
    assert client.get("/api/kill-switch").json() == {"halted": False}

    engaged = client.post("/api/kill-switch")
    assert engaged.status_code == 200
    assert engaged.json() == {"halted": True, "stopped": 0}
    assert client.get("/api/kill-switch").json() == {"halted": True}

    requests = (
        ("/api/chat", {"message": "hi"}),
        ("/api/agent", {"message": "hi"}),
        ("/api/coordinator", {"request": "hi"}),
        ("/api/voice/transcribe", None),
        ("/api/voice/speak", {"text": "hi"}),
    )
    for path, body in requests:
        response = client.post(path, json=body) if body is not None else client.post(path)
        assert response.status_code == 503, path
        assert response.json()["error"]["code"] == "kill_switch", path

    released = client.delete("/api/kill-switch")
    assert released.status_code == 200
    assert released.json() == {"halted": False}
    assert client.post("/api/chat", json={"message": "hello"}).status_code == 200


def test_kill_switch_sets_the_stop_flag_of_every_open_run() -> None:
    registry = RunRegistry()
    first = registry.open("run-1")
    second = registry.open("run-2")
    switch = KillSwitch()

    stopped = switch.engage(registry)

    assert stopped == 2
    assert switch.halted is True
    assert first.is_set() and second.is_set()
    switch.release()
    assert switch.halted is False
