"""Phase 10.4: the task board, and the lock that keeps one run per task.

The interesting promise is the lock, so most of these tests are about the ways a
second run could sneak in: a task already held, a task already finished, a stale
version, or two claims that land at the same moment.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Sequence
from typing import Any

from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.types import Message
from llm import LLMProvider
from skylar_api.db import Database
from skylar_api.main import create_app


class IdleProvider(LLMProvider):
    """A model that is never asked anything: the board is not a chat route."""

    name = "fake"

    def __init__(self) -> None:
        super().__init__("fake-1")

    async def complete(self, messages: Sequence[Message], **_: Any) -> Any:
        raise NotImplementedError

    async def stream(self, messages: Sequence[Message], **_: Any) -> AsyncIterator[str]:
        yield "ok"


def _client(settings: Settings) -> TestClient:
    asyncio.run(prepare_database(settings.db_url))
    return TestClient(create_app(settings, provider=IdleProvider()), headers=AUTH)


def _task(client: TestClient, **overrides: Any) -> dict[str, Any]:
    """Put one task on the board and return it, so a test only states what differs."""
    body: dict[str, Any] = {"title": "research the topic", "assigned_agent": "research"}
    body.update(overrides)
    response = client.post("/api/tasks", json=body)
    assert response.status_code == 200, response.text
    return response.json()["task"]


def test_a_task_is_created_listed_and_read(settings_factory: Any) -> None:
    client = _client(settings_factory())

    task = _task(client, description="Find two sources on topic X.")

    assert task["status"] == "open"
    assert task["status_version"] == 0
    assert task["checked_out_by_run"] == ""
    assert task["parent_task"] is None
    assert task["description"] == "Find two sources on topic X."
    assert task["memory_refs"] == []

    listed = client.get("/api/tasks").json()
    assert listed["count"] == 1
    assert listed["tasks"][0] == task
    assert client.get(f"/api/tasks/{task['id']}").json()["task"] == task
    assert client.get("/api/tasks/missing").status_code == 404


def test_an_unknown_agent_or_creator_is_refused(settings_factory: Any) -> None:
    client = _client(settings_factory())

    unknown_agent = client.post("/api/tasks", json={"title": "x", "assigned_agent": "teleport"})
    assert unknown_agent.status_code == 400
    assert "unknown agent" in unknown_agent.json()["error"]["message"]

    unknown_creator = client.post(
        "/api/tasks",
        json={"title": "x", "assigned_agent": "notes", "created_by": "intruder"},
    )
    assert unknown_creator.status_code == 400
    assert "unknown creator" in unknown_creator.json()["error"]["message"]


def test_an_agent_may_only_assign_down_its_own_list(settings_factory: Any) -> None:
    # No shipped agent delegates to anyone, so an agent cannot widen its own reach
    # by writing a row the board would then hand to another agent.
    client = _client(settings_factory())

    refused = client.post(
        "/api/tasks",
        json={"title": "x", "assigned_agent": "notes", "created_by": "research"},
    )

    assert refused.status_code == 400
    assert "can_delegate_to" in refused.json()["error"]["message"]


def test_subtasks_stop_at_two_levels(settings_factory: Any) -> None:
    client = _client(settings_factory())
    parent = _task(client)
    child = _task(
        client, title="write the summary", assigned_agent="notes", parent_task=parent["id"]
    )
    assert child["parent_task"] == parent["id"]

    deep = client.post(
        "/api/tasks",
        json={"title": "too deep", "assigned_agent": "notes", "parent_task": child["id"]},
    )
    assert deep.status_code == 400
    assert "two levels" in deep.json()["error"]["message"]

    missing = client.post(
        "/api/tasks",
        json={"title": "orphan", "assigned_agent": "notes", "parent_task": "missing"},
    )
    assert missing.status_code == 404


def test_a_checked_out_task_refuses_a_second_run(settings_factory: Any) -> None:
    client = _client(settings_factory())
    task = _task(client)

    first = client.post(f"/api/tasks/{task['id']}/checkout", json={"run_id": "run-a"})
    assert first.status_code == 200
    held = first.json()["task"]
    assert held["status"] == "checked_out"
    assert held["checked_out_by_run"] == "run-a"
    assert held["locked_at"]
    assert held["status_version"] == 1

    second = client.post(f"/api/tasks/{task['id']}/checkout", json={"run_id": "run-b"})
    assert second.status_code == 409
    assert "run-a" in second.json()["error"]["message"]
    # The loser changed nothing: run-a still holds the task, at the same version.
    stored = client.get(f"/api/tasks/{task['id']}").json()["task"]
    assert stored["checked_out_by_run"] == "run-a"
    assert stored["status_version"] == 1


def test_only_the_holding_run_can_finish_and_only_once(settings_factory: Any) -> None:
    client = _client(settings_factory())
    task = _task(client)
    held = client.post(f"/api/tasks/{task['id']}/checkout", json={"run_id": "run-a"}).json()["task"]
    version = held["status_version"]

    other = client.post(
        f"/api/tasks/{task['id']}/finish",
        json={"run_id": "run-b", "status": "done", "status_version": version},
    )
    assert other.status_code == 409
    assert "does not hold" in other.json()["error"]["message"]

    stale = client.post(
        f"/api/tasks/{task['id']}/finish",
        json={"run_id": "run-a", "status": "done", "status_version": 0},
    )
    assert stale.status_code == 409
    assert "version" in stale.json()["error"]["message"]

    done = client.post(
        f"/api/tasks/{task['id']}/finish",
        json={
            "run_id": "run-a",
            "status": "done",
            "status_version": version,
            "result_summary": "Answered with two sources.",
        },
    )
    assert done.status_code == 200
    finished = done.json()["task"]
    assert finished["status"] == "done"
    assert finished["checked_out_by_run"] == ""
    assert finished["locked_at"] == ""
    assert finished["status_version"] == version + 1
    assert finished["result_summary"] == "Answered with two sources."

    # Finished work is not handed out again, and one result is recorded once.
    assert (
        client.post(f"/api/tasks/{task['id']}/checkout", json={"run_id": "run-c"}).status_code
        == 409
    )
    again = client.post(
        f"/api/tasks/{task['id']}/finish",
        json={"run_id": "run-a", "status": "done", "status_version": version},
    )
    assert again.status_code == 409


def test_the_board_filters_and_refuses_an_unknown_status(settings_factory: Any) -> None:
    client = _client(settings_factory())
    _task(client)
    _task(client, title="write it up", assigned_agent="notes")

    assert client.get("/api/tasks", params={"agent": "notes"}).json()["count"] == 1
    assert client.get("/api/tasks", params={"status": "open"}).json()["count"] == 2
    assert client.get("/api/tasks", params={"status": "abandoned"}).status_code == 400


def test_two_runs_racing_have_exactly_one_winner(settings_factory: Any) -> None:
    # The check that matters: both claims reach the database at once, and the
    # conditional UPDATE — not a read-then-write race — decides the winner.
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))

    async def race() -> None:
        database = Database(settings.db_url)
        try:
            task = await database.create_task(
                title="one task", assigned_agent="research", created_by="user"
            )
            results = await asyncio.gather(
                database.checkout_task(task.id, "run-a"),
                database.checkout_task(task.id, "run-b"),
            )
            winners = [result for result in results if result is not None]
            assert len(winners) == 1
            held = await database.get_task(task.id)
            assert held is not None
            assert held.checked_out_by_run == winners[0].checked_out_by_run
            assert held.status_version == 1
            # The run that lost cannot finish the task either.
            loser = "run-b" if held.checked_out_by_run == "run-a" else "run-a"
            assert (
                await database.finish_task(
                    task.id,
                    run_id=loser,
                    status="done",
                    expected_version=held.status_version,
                )
                is None
            )
        finally:
            await database.dispose()

    asyncio.run(race())


def test_every_task_route_needs_the_token(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    client = TestClient(create_app(settings, provider=IdleProvider()))

    assert client.get("/api/tasks").status_code == 401
    assert (
        client.post("/api/tasks", json={"title": "x", "assigned_agent": "notes"}).status_code == 401
    )
    assert client.post("/api/tasks/abc/checkout", json={"run_id": "run-a"}).status_code == 401
    assert (
        client.post("/api/tasks/abc/finish", json={"run_id": "run-a", "status": "done"}).status_code
        == 401
    )
