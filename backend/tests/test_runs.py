"""Phase 10.6: the runs table — what a run spent, used, and how it ended.

The table is proven at the database, where opening a run and finishing it are the
two writes that matter, and through the two read routes the runs list will use.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Sequence
from typing import Any

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.errors import ValidationError
from core.types import Message
from llm import LLMProvider
from skylar_agents.runs import ACTIVE_STATUSES, FINAL_STATUSES
from skylar_api.db import Database
from skylar_api.main import create_app


class IdleProvider(LLMProvider):
    """A model that is never asked anything: the runs routes are not chat."""

    name = "fake"

    def __init__(self) -> None:
        super().__init__("fake-1")

    async def complete(self, messages: Sequence[Message], **_: Any) -> Any:
        raise NotImplementedError

    async def stream(self, messages: Sequence[Message], **_: Any) -> AsyncIterator[str]:
        yield "ok"


def test_a_run_opens_running_and_is_listed_by_agent_and_task(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))

    async def scenario() -> None:
        database = Database(settings.db_url)
        try:
            task = await database.create_task(
                title="read the notes", assigned_agent="research", created_by="user"
            )
            first = await database.create_run(agent="research", task_id=task.id)
            second = await database.create_run(agent="notes")

            assert first.status == "running"
            assert first.task_id == task.id
            assert second.task_id is None
            # Nothing spent yet, and no ending.
            assert first.steps == 0 and first.turns == 0 and first.total_tokens == 0
            assert first.tools == {} and first.memory_read == ()
            assert first.finished_at is None
            assert await database.get_run(first.id) == first

            assert {run.id for run in await database.list_runs()} == {first.id, second.id}
            assert [run.id for run in await database.list_runs(agent="notes")] == [second.id]
            assert [run.id for run in await database.list_runs(task_id=task.id)] == [first.id]
            assert await database.list_runs(agent="document") == []
            assert await database.get_run("missing") is None
        finally:
            await database.dispose()

    asyncio.run(scenario())


def test_a_finish_stores_every_field_and_can_only_be_written_once(
    settings_factory: Any,
) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))

    async def scenario() -> None:
        database = Database(settings.db_url)
        try:
            run = await database.create_run(agent="research")
            finished = await database.finish_run(
                run.id,
                status="completed",
                steps=3,
                turns=4,
                tokens_in=120,
                tokens_out=45,
                cost_usd=0.0012,
                ttft_ms=850,
                tools={"read_file": 2, "open_url": 1},
                memory_read=("user", "shared"),
                memory_written=("task:t-1",),
                errors=("read_file: no such file",),
            )

            assert finished is not None
            assert finished.status == "completed"
            assert (finished.steps, finished.turns) == (3, 4)
            assert (finished.tokens_in, finished.tokens_out) == (120, 45)
            assert finished.cost_usd == pytest.approx(0.0012)
            assert finished.ttft_ms == 850
            assert finished.tools == {"read_file": 2, "open_url": 1}
            assert finished.memory_read == ("user", "shared")
            assert finished.memory_written == ("task:t-1",)
            assert finished.errors == ("read_file: no such file",)
            assert finished.finished_at is not None
            assert finished.to_dict()["total_tokens"] == 165
            assert finished.to_dict()["cost_usd"] == 0.0012

            # It is stored, not only returned, and the JSON columns round-trip.
            assert await database.get_run(run.id) == finished

            # One ending per run: a second result changes nothing.
            assert await database.finish_run(run.id, status="failed") is None
            stored = await database.get_run(run.id)
            assert stored is not None and stored.status == "completed"
        finally:
            await database.dispose()

    asyncio.run(scenario())


def test_only_a_final_status_ends_a_run(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))

    assert FINAL_STATUSES == ("completed", "failed", "stopped", "budget_stopped")
    assert ACTIVE_STATUSES == ("running", "waiting_approval")

    async def scenario() -> None:
        database = Database(settings.db_url)
        try:
            run = await database.create_run(agent="notes")
            for status in ("running", "waiting_approval", "queued", "done"):
                with pytest.raises(ValidationError, match="a run ends as"):
                    await database.finish_run(run.id, status=status)
            still = await database.get_run(run.id)
            assert still is not None and still.status == "running"

            budget = await database.finish_run(
                run.id, status="budget_stopped", errors=("budget: 6000 tokens",)
            )
            assert budget is not None
            assert budget.status == "budget_stopped"
            assert budget.errors == ("budget: 6000 tokens",)
        finally:
            await database.dispose()

    asyncio.run(scenario())


def test_the_runs_routes_list_and_read_what_was_stored(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))

    async def seed() -> str:
        database = Database(settings.db_url)
        try:
            run = await database.create_run(agent="document")
            await database.finish_run(
                run.id,
                status="completed",
                steps=1,
                turns=2,
                tokens_in=10,
                tokens_out=5,
                ttft_ms=40,
                tools={"read_file": 1},
                memory_read=("user",),
            )
            return run.id
        finally:
            await database.dispose()

    run_id = asyncio.run(seed())
    client = TestClient(create_app(settings, provider=IdleProvider()), headers=AUTH)

    listed = client.get("/api/runs").json()
    assert listed["count"] == 1
    run = listed["runs"][0]
    assert run["id"] == run_id
    assert run["agent"] == "document"
    assert run["status"] == "completed"
    assert run["total_tokens"] == 15
    assert run["tools"] == {"read_file": 1}
    assert run["memory_read"] == ["user"]
    assert run["finished_at"]
    assert client.get(f"/api/runs/{run_id}").json()["run"] == run

    assert client.get("/api/runs/missing").status_code == 404
    assert client.get("/api/runs", params={"status": "abandoned"}).status_code == 400
    assert client.get("/api/runs", params={"agent": "notes"}).json()["count"] == 0
    assert client.get("/api/runs", params={"status": "completed"}).json()["count"] == 1


def test_every_runs_route_needs_the_token(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    client = TestClient(create_app(settings, provider=IdleProvider()))

    assert client.get("/api/runs").status_code == 401
    assert client.get("/api/runs/abc").status_code == 401
