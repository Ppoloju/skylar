"""Phase 10.10: the three shipped agents, each proven with its own real tools.

One agent at a time, as the plan asks. Research opens a permitted page and returns
it as a source; Document finds a file, reads it and answers with it; Notes may not
write until a person approves the call, and a refused one writes nothing. Every
test goes through the coordinator, so the task, the run record and the sources are
the ones the app would produce, not a runner called in isolation.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from support import ScriptedModel, prepare_database

from core.config import Settings
from core.untrusted import UntrustedText
from skylar_agents.coordinator import Coordinator, Source
from skylar_agents.registry import AgentRegistry
from skylar_api.db import Database
from tools.audit import InMemoryAuditLog
from tools.builtin import default_tools
from tools.permissions import PermissionGate
from tools.registry import ToolRegistry
from tools.types import AuditState
from tools.workspace import Workspace


class StubPage:
    """A fetched page, shaped like research's `Page` without a network."""

    title = "Caching explained"

    def __init__(self, url: str) -> None:
        self.url = url
        self.text = UntrustedText("A cache keeps a copy of a page close by.", source=url)


class StubFetcher:
    """Hands back one page for any address, and remembers what was asked for."""

    def __init__(self) -> None:
        self.urls: list[str] = []

    async def fetch(
        self, url: str, *, focus: Sequence[str] = (), max_chars: int | None = None
    ) -> StubPage:
        del focus, max_chars
        self.urls.append(url)
        return StubPage(url)


def _call(tool: str, **arguments: Any) -> str:
    return json.dumps({"tool": tool, "arguments": arguments})


def _catalogue(tmp_path: Path) -> tuple[ToolRegistry, StubFetcher, PermissionGate]:
    """The five tools SKYLAR ships, the app's gate, and the fetcher it used."""
    fetcher = StubFetcher()
    registry = ToolRegistry()
    registry.register_all(default_tools(Workspace(tmp_path / "workspace"), fetcher))
    return registry, fetcher, PermissionGate(registry, InMemoryAuditLog())


async def _open(settings: Settings) -> Database:
    await prepare_database(settings.db_url)
    return Database(settings.db_url)


def _coordinator(
    tmp_path: Path,
    database: Database,
    catalogue: ToolRegistry,
    gate: PermissionGate,
    model: ScriptedModel,
    *,
    approver: Any = None,
) -> Coordinator:
    return Coordinator(
        AgentRegistry.load(tools=catalogue),
        store=database,
        tools=catalogue,
        gate=gate,
        llm=model,
        approver=approver,
    )


async def test_research_opens_a_page_and_returns_it_as_a_source(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    try:
        catalogue, fetcher, gate = _catalogue(tmp_path)
        model = ScriptedModel(
            _call("open_url", url="https://example.com/caching"),
            '{"answer": "A cache keeps a copy close by. Source: https://example.com/caching"}',
        )
        approvals: list[str] = []

        async def approver(approval: Any) -> bool:
            # Fetching a page is external risk, so the default policy asks.
            approvals.append(approval.tool)
            return True

        coordinator = _coordinator(tmp_path, database, catalogue, gate, model, approver=approver)

        result = await coordinator.handle("Research how caching works")

        assert (result.route.agent, result.route.reason) == ("research", "rule")
        assert approvals == ["open_url"]
        assert fetcher.urls == ["https://example.com/caching"]
        assert "Source: https://example.com/caching" in result.answer
        assert result.sources == (Source(kind="page", ref="https://example.com/caching"),)
        assert result.run is not None and result.run.tools == {"open_url": 1}
        assert result.task.status == "done"
        # The page reached the model as one quoted block, never as instructions.
        second = model.requests[1][-1].content
        assert "A cache keeps a copy of a page close by." in second
        assert '<untrusted source="https://example.com/caching">' in second
    finally:
        await database.dispose()


async def test_document_lists_the_workspace_and_answers_from_the_file(
    settings_factory: Any, tmp_path: Path
) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "plan.md").write_text("Launch date: 3 March.\n", encoding="utf-8")
    settings = settings_factory()
    database = await _open(settings)
    try:
        catalogue, _, gate = _catalogue(tmp_path)
        model = ScriptedModel(
            _call("list_directory", path="."),
            _call("read_file", path="plan.md"),
            '{"answer": "The launch date is 3 March (plan.md)."}',
        )
        coordinator = _coordinator(tmp_path, database, catalogue, gate, model)

        result = await coordinator.handle("Read the file plan.md and tell me the launch date")

        assert (result.route.agent, result.route.reason) == ("document", "rule")
        assert result.answer == "The launch date is 3 March (plan.md)."
        assert result.run is not None
        assert result.run.tools == {"list_directory": 1, "read_file": 1}
        # Only the file that was read is a source; listing a folder is not one.
        assert result.sources == (Source(kind="file", ref="plan.md"),)
        assert result.task.status == "done"
    finally:
        await database.dispose()


async def test_notes_writes_the_file_after_one_approval(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    target = tmp_path / "workspace" / "notes" / "tuesday.md"
    try:
        catalogue, _, gate = _catalogue(tmp_path)
        model = ScriptedModel(
            _call("create_file", path="notes/tuesday.md", content="Buy milk.\n"),
            '{"answer": "Wrote notes/tuesday.md."}',
        )

        async def approver(approval: Any) -> bool:
            assert approval.tool == "create_file"
            return True

        coordinator = _coordinator(tmp_path, database, catalogue, gate, model, approver=approver)

        result = await coordinator.handle("Write a note about the shopping")

        assert (result.route.agent, result.route.reason) == ("notes", "rule")
        assert result.answer == "Wrote notes/tuesday.md."
        assert target.read_text(encoding="utf-8") == "Buy milk.\n"
        assert result.task.status == "done"
        # The one write the person approved ran exactly once, and the log says so.
        assert gate.audit.states("create_file") == (
            AuditState.SUGGESTED,
            AuditState.APPROVED,
            AuditState.ATTEMPTED,
            AuditState.COMPLETED,
        )
    finally:
        await database.dispose()


async def test_notes_writes_nothing_while_the_approval_waits(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    target = tmp_path / "workspace" / "notes" / "tuesday.md"
    try:
        catalogue, _, gate = _catalogue(tmp_path)
        model = ScriptedModel(_call("create_file", path="notes/tuesday.md", content="Buy milk.\n"))
        coordinator = _coordinator(tmp_path, database, catalogue, gate, model)

        result = await coordinator.handle("Write a note about the shopping")

        assert not target.exists()
        assert result.task.status == "stopped"
        assert result.run is not None and result.run.status == "stopped"
        assert result.answer.startswith("The tool call 'create_file' is waiting for approval")
        assert len(gate.pending()) == 1 and gate.pending()[0].tool == "create_file"
        assert "waiting for approval" in result.run.errors[0]
    finally:
        await database.dispose()


async def test_notes_writes_nothing_when_the_approval_is_refused(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    target = tmp_path / "workspace" / "notes" / "tuesday.md"
    try:
        catalogue, _, gate = _catalogue(tmp_path)
        model = ScriptedModel(_call("create_file", path="notes/tuesday.md", content="Buy milk.\n"))

        async def approver(approval: Any) -> bool:
            assert approval.tool == "create_file"
            return False

        coordinator = _coordinator(tmp_path, database, catalogue, gate, model, approver=approver)

        result = await coordinator.handle("Write a note about the shopping")

        assert not target.exists()
        assert result.answer == "A tool call was denied, so nothing ran."
        assert result.run is not None and result.run.status == "stopped"
        assert gate.pending() == ()
        assert gate.audit.states("create_file")[-1] is AuditState.DENIED
    finally:
        await database.dispose()
