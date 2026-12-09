"""Phase 10.9: the coordinator — one request, one task, one agent, with sources.

The first tests are the routing promise: a rule places a request without asking
the model, an unplaceable request is asked of the model, and a model that names
no loaded agent is refused. The rest follow the request onto the board and into
the run record — the task and the run agree, the pages and files the agent
opened come back with the answer, a stop is recorded with its reason, and the
delegation rules (depth two, `can_delegate_to` only) hold where tasks are made.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Sequence
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.errors import ValidationError
from core.types import Message
from llm import LLMProvider
from llm.types import Completion, Usage
from skylar_agents.budgets import ConcurrencyLimit, ConcurrencyLimiter, DailyBudget, StopReason
from skylar_agents.coordinator import Coordinator, Router, Source
from skylar_agents.registry import AgentRegistry
from skylar_api.db import Database
from skylar_api.main import create_app
from tools.audit import InMemoryAuditLog
from tools.builtin import default_tools
from tools.permissions import PermissionGate
from tools.registry import ToolRegistry
from tools.workspace import Workspace


class NoFetch:
    """A fetcher no run in these tests should reach."""

    async def fetch(
        self, url: str, *, focus: Sequence[str] = (), max_chars: int | None = None
    ) -> Any:
        del url, focus, max_chars
        raise AssertionError("no page is fetched in these tests")


class MeteredModel:
    """A scripted model that reports prompt and completion tokens separately."""

    model = "metered-1"

    def __init__(self, *replies: str, prompt_tokens: int = 90, completion_tokens: int = 10) -> None:
        self.replies = list(replies)
        self.requests: list[list[Message]] = []
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens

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
            usage=Usage(prompt_tokens=self.prompt_tokens, completion_tokens=self.completion_tokens),
        )


class RoutingProvider(LLMProvider):
    """The app's provider, answerable from a script with the usage a run records."""

    name = "scripted"

    def __init__(self, *replies: str) -> None:
        super().__init__("scripted-1")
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
            provider=self.name,
            usage=Usage(prompt_tokens=90, completion_tokens=10),
        )

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        del messages, temperature, max_tokens
        yield ""


def _call(tool: str, **arguments: Any) -> str:
    return json.dumps({"tool": tool, "arguments": arguments})


def _catalogue(tmp_path: Path) -> ToolRegistry:
    """The five tools SKYLAR ships, as `create_app` builds them."""
    registry = ToolRegistry()
    registry.register_all(default_tools(Workspace(tmp_path / "workspace"), NoFetch()))
    return registry


def _coordinator(
    tmp_path: Path,
    store: Database,
    *,
    model: Any | None = None,
    agents: AgentRegistry | None = None,
    limiter: ConcurrencyLimiter | None = None,
    daily: DailyBudget | None = None,
) -> Coordinator:
    catalogue = _catalogue(tmp_path)
    return Coordinator(
        agents or AgentRegistry.load(tools=catalogue),
        store=store,
        tools=catalogue,
        gate=PermissionGate(catalogue, InMemoryAuditLog()),
        llm=model or MeteredModel('{"answer": "done"}'),
        limiter=limiter,
        daily=daily,
    )


def _agent_file(name: str, *, delegate: str = "") -> str:
    fields = [
        f"name: {name}",
        "role: worker",
        f"description: Agent {name}",
        "tools: []",
        "max_risk_level: read",
    ]
    if delegate:
        fields.append(f"can_delegate_to: {delegate}")
    return "---\n" + "\n".join(fields) + "\n---\nDo the job.\n"


def _agents(root: Path, catalogue: ToolRegistry, files: dict[str, str]) -> AgentRegistry:
    folder = root / "agents"
    folder.mkdir()
    for name, text in files.items():
        (folder / name).mkdir()
        (folder / name / "AGENTS.md").write_text(text, encoding="utf-8")
    return AgentRegistry.load(tools=catalogue, directory=folder)


async def _open(settings: Settings) -> Database:
    await prepare_database(settings.db_url)
    return Database(settings.db_url)


async def test_a_request_becomes_one_task_one_agent_and_one_run(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    try:
        model = MeteredModel('{"answer": "Caching keeps a copy close by."}')
        coordinator = _coordinator(tmp_path, database, model=model)

        result = await coordinator.handle("Research how caching works")

        assert result.route.agent == "research"
        assert result.route.reason == "rule"
        assert result.route.why == "research"
        assert result.answer == "Caching keeps a copy close by."
        assert result.task.status == "done"
        assert result.task.created_by == "coordinator"
        assert result.task.parent_task is None
        assert result.task.assigned_agent == "research"
        assert result.run is not None
        assert result.run.status == "completed"
        # The provider's split reaches the run record (ADR-016's counts).
        assert (result.run.tokens_in, result.run.tokens_out) == (90, 10)
        assert (result.run.steps, result.run.turns) == (0, 1)

        stored = await database.get_task(result.task.id)
        assert stored is not None and stored.status == "done"
        assert stored.result_summary == result.answer
        runs = await database.list_runs(task_id=result.task.id)
        assert [run.id for run in runs] == [result.run.id]
    finally:
        await database.dispose()


async def test_the_rules_place_a_request_without_asking_the_model(tmp_path: Path) -> None:
    model = MeteredModel("document")
    router = Router(AgentRegistry.load(tools=_catalogue(tmp_path)), llm=model)

    route = await router.choose("Search the web for the latest news about caching")

    assert (route.agent, route.reason, route.why) == ("research", "rule", "search")
    assert model.requests == []


async def test_a_request_no_rule_places_is_asked_of_the_model(tmp_path: Path) -> None:
    model = MeteredModel("document")
    router = Router(AgentRegistry.load(tools=_catalogue(tmp_path)), llm=model)

    route = await router.choose("Where did the budget spreadsheet go?")

    assert (route.agent, route.reason) == ("document", "model")
    assert len(model.requests) == 1
    # The model is given the loaded agents, and nothing else to route by.
    prompt = model.requests[0][0].content
    assert "Loaded agents:" in prompt
    assert "- research (researcher): Finds information" in prompt


async def test_the_router_refuses_an_agent_the_model_invented(tmp_path: Path) -> None:
    router = Router(AgentRegistry.load(tools=_catalogue(tmp_path)), llm=MeteredModel("teleport"))

    with pytest.raises(ValidationError, match="names 0 loaded agents"):
        await router.choose("Where did the budget spreadsheet go?")


async def test_an_explicit_agent_skips_the_rules_and_is_checked(tmp_path: Path) -> None:
    model = MeteredModel("document")
    router = Router(AgentRegistry.load(tools=_catalogue(tmp_path)), llm=model)

    route = await router.choose("Search the web", agent="notes")

    assert route.reason == "explicit" and route.agent == "notes"
    assert model.requests == []
    with pytest.raises(ValidationError, match="unknown agent 'ghost'"):
        await router.choose("Search the web", agent="ghost")


async def test_the_result_carries_each_file_the_agent_opened_once(
    settings_factory: Any, tmp_path: Path
) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "notes.md").write_text("The answer is 42.\n", encoding="utf-8")
    settings = settings_factory()
    database = await _open(settings)
    try:
        model = MeteredModel(
            _call("read_file", path="notes.md"),
            _call("read_file", path="notes.md"),
            '{"answer": "The file says 42."}',
        )
        coordinator = _coordinator(tmp_path, database, model=model)

        result = await coordinator.handle("Summarise notes.md", agent="document")

        assert result.answer == "The file says 42."
        assert result.sources == (Source(kind="file", ref="notes.md"),)
        assert result.run is not None and result.run.tools == {"read_file": 2}
    finally:
        await database.dispose()


async def test_a_third_task_level_is_refused(settings_factory: Any, tmp_path: Path) -> None:
    settings = settings_factory()
    database = await _open(settings)
    try:
        coordinator = _coordinator(tmp_path, database)
        top = await database.create_task(
            title="the whole job", assigned_agent="research", created_by="user"
        )

        middle = await coordinator.handle("Research caching", parent_task=top.id)

        assert middle.task.parent_task == top.id
        with pytest.raises(ValidationError, match="subtasks stop at 2 levels"):
            await coordinator.handle("Research caching again", parent_task=middle.task.id)
        assert len(await database.list_tasks()) == 2
    finally:
        await database.dispose()


async def test_an_agent_may_only_delegate_down_its_own_list(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    try:
        catalogue = _catalogue(tmp_path)
        agents = _agents(
            tmp_path,
            catalogue,
            {
                "leader": _agent_file("leader", delegate="[worker]"),
                "worker": _agent_file("worker"),
                "solo": _agent_file("solo"),
            },
        )
        coordinator = _coordinator(
            tmp_path, database, agents=agents, model=MeteredModel('{"answer": "ok"}')
        )
        top = await database.create_task(
            title="the whole job", assigned_agent="leader", created_by="user"
        )

        allowed = await coordinator.handle(
            "Do the thing", agent="worker", created_by="leader", parent_task=top.id
        )

        assert allowed.task.created_by == "leader"
        assert allowed.task.parent_task == top.id
        assert allowed.task.status == "done"
        with pytest.raises(ValidationError, match="may not assign work to 'solo'"):
            await coordinator.handle(
                "Do the other thing", agent="solo", created_by="leader", parent_task=top.id
            )
    finally:
        await database.dispose()


async def test_a_full_day_stops_the_task_before_the_model_is_asked(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    try:
        # One run already started today, and the day allows exactly one.
        await database.create_run(agent="research")
        model = MeteredModel('{"answer": "should never be asked"}')
        coordinator = _coordinator(
            tmp_path,
            database,
            model=model,
            daily=DailyBudget(max_tokens=10_000, max_runs=1),
        )

        result = await coordinator.handle("Research caching", agent="research")

        assert model.requests == []
        assert result.task.status == "stopped"
        assert result.run is not None and result.run.status == "budget_stopped"
        assert result.stop is not None and result.stop.reason is StopReason.DAILY_RUNS
        assert "daily run limit" in result.run.errors[0]
        assert result.answer == result.stop.message + "."
    finally:
        await database.dispose()


async def test_a_full_machine_refuses_before_a_task_is_written(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    try:
        limiter = ConcurrencyLimiter(1)
        assert limiter.try_start("already-running")
        coordinator = _coordinator(tmp_path, database, limiter=limiter)

        with pytest.raises(ConcurrencyLimit, match="already running"):
            await coordinator.handle("Research caching", agent="research")

        assert await database.list_tasks() == []
        assert await database.list_runs() == []
    finally:
        await database.dispose()


def test_the_coordinator_route_returns_the_answer_with_its_run(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    provider = RoutingProvider('{"answer": "Paris."}')
    client = TestClient(create_app(settings, provider=provider), headers=AUTH)

    response = client.post(
        "/api/coordinator",
        json={"request": "What is the capital of France?", "agent": "research"},
    )

    assert response.status_code == 200, response.text
    result = response.json()["result"]
    assert result["answer"] == "Paris."
    assert result["task"]["status"] == "done"
    assert result["route"] == {
        "agent": "research",
        "reason": "explicit",
        "why": "asked for by name",
    }
    assert result["sources"] == []
    assert result["run"]["status"] == "completed"
    assert result["run"]["tokens_in"] == 90
    # The board and the run record are readable afterwards, as any other are.
    tasks = client.get("/api/tasks").json()["tasks"]
    assert [task["id"] for task in tasks] == [result["task"]["id"]]
    runs = client.get("/api/runs").json()["runs"]
    assert [run["id"] for run in runs] == [result["run"]["id"]]


def test_the_coordinator_route_is_busy_with_two_runs_taken(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings, provider=RoutingProvider('{"answer": "never reached"}'))
    client = TestClient(app, headers=AUTH)
    assert app.state.run_slots.try_start("first")
    assert app.state.run_slots.try_start("second")

    response = client.post("/api/coordinator", json={"request": "Research caching"})

    assert response.status_code == 409
    assert "already running" in response.json()["error"]["message"]
    assert client.get("/api/tasks").json()["count"] == 0
