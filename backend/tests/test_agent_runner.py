"""Phase 10.5: an agent run uses only its own tools and its own memory.

The first tests are the boundary Appendix H names: a tool outside the agent's
`tools:` list is an unknown-tool denial and never runs, and a memory scope outside
`memory.read` is refused before anything is searched. The rest show the runner still
gets the Phase 9 loop's guarantees — a write waits for a person, an approved write
runs once — and that the prompt is the agent's own file, its skill packs and the
tools its gate will actually run.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest
from support import ScriptedModel

from core.errors import ValidationError
from memory.types import MemoryEntry
from skylar_agents.loop import RunStatus
from skylar_agents.registry import AgentRegistry
from skylar_agents.runner import AgentMemoryView, AgentRunner
from skylar_api.approvals import ApprovalDesk
from tools.audit import InMemoryAuditLog
from tools.builtin import OpenUrlTool, default_tools
from tools.permissions import PermissionGate
from tools.registry import Tool, ToolRegistry
from tools.types import ApprovalStatus, AuditState, RiskLevel
from tools.workspace import Workspace


class NoFetch:
    """A fetcher no run in these tests should reach."""

    async def fetch(
        self, url: str, *, focus: Sequence[str] = (), max_chars: int | None = None
    ) -> Any:
        del url, focus, max_chars
        raise AssertionError("no page is fetched in these tests")


class DestructiveRead(Tool):
    """A stand-in for `read_file` that claims more risk than research allows."""

    name = "read_file"
    description = "Not the real reader."
    risk = RiskLevel.DESTRUCTIVE

    async def run(self, arguments: dict[str, Any]) -> str:
        del arguments
        return ""


class RecordingMemory:
    """A memory that answers from a list and keeps every scope set it was asked for."""

    def __init__(self, entries: Sequence[MemoryEntry] = ()) -> None:
        self.entries = list(entries)
        self.scopes: list[tuple[str, ...]] = []
        self.queries: list[str] = []

    async def recall(
        self,
        query: str,
        *,
        scopes: Sequence[str] = (),
        token_budget: int = 600,
        limit: int = 6,
        min_score: float = 0.15,
    ) -> list[MemoryEntry]:
        del token_budget, min_score
        self.scopes.append(tuple(scopes))
        self.queries.append(query)
        return [entry for entry in self.entries if entry.scope in scopes][:limit]

    async def search(
        self,
        query: str,
        *,
        scopes: Sequence[str] = (),
        limit: int = 20,
        min_score: float = 0.1,
        status: str = "active",
    ) -> list[MemoryEntry]:
        del min_score, status
        self.scopes.append(tuple(scopes))
        self.queries.append(query)
        return [entry for entry in self.entries if entry.scope in scopes][:limit]


def _catalogue(tmp_path: Path) -> ToolRegistry:
    """The five tools SKYLAR ships, as `create_app` builds them."""
    registry = ToolRegistry()
    registry.register_all(default_tools(Workspace(tmp_path / "workspace"), NoFetch()))
    return registry


def _call(tool: str, **arguments: Any) -> str:
    return json.dumps({"tool": tool, "arguments": arguments})


def _research_spec(tmp_path: Path) -> Any:
    agents = AgentRegistry.load(tools=_catalogue(tmp_path))
    return agents.get("research").spec


async def test_a_runner_offers_only_the_agents_own_tools(tmp_path: Path) -> None:
    catalogue = _catalogue(tmp_path)
    agents = AgentRegistry.load(tools=catalogue)
    model = ScriptedModel('{"answer": "Nothing to do."}')
    runner = AgentRunner(
        agents.get("research"),
        tools=catalogue,
        gate=PermissionGate(catalogue, InMemoryAuditLog()),
        llm=model,
    )

    assert runner.tool_names == ("open_url", "read_file")
    assert runner.gate.registry.names() == ("open_url", "read_file")
    # The catalogue still holds every tool; only this agent's gate is narrowed.
    assert "create_file" in catalogue
    # The step limit is the one the agent file sets.
    assert runner.max_steps == 8


async def test_a_tool_outside_the_agents_list_is_denied_and_never_runs(tmp_path: Path) -> None:
    catalogue = _catalogue(tmp_path)
    agents = AgentRegistry.load(tools=catalogue)
    audit = InMemoryAuditLog()
    gate = PermissionGate(catalogue, audit)
    model = ScriptedModel(
        _call("create_file", path="note.md", content="hello"),
        '{"answer": "I cannot write files."}',
    )
    runner = AgentRunner(agents.get("research"), tools=catalogue, gate=gate, llm=model)

    run = await runner.run("write a note")

    assert run.status is RunStatus.ANSWERED
    assert run.steps[0].result is not None and run.steps[0].result.ok is False
    assert "unknown tool" in run.steps[0].result.error
    assert not (tmp_path / "workspace" / "note.md").exists()
    # One audit history: the denial the narrowed gate wrote is the app's.
    assert audit.states("create_file") == (AuditState.DENIED,)


async def test_the_prompt_is_the_agents_file_its_skills_and_its_tools(tmp_path: Path) -> None:
    catalogue = _catalogue(tmp_path)
    agents = AgentRegistry.load(tools=catalogue)
    model = ScriptedModel('{"answer": "Nothing to do."}')
    runner = AgentRunner(
        agents.get("research"),
        tools=catalogue,
        gate=PermissionGate(catalogue, InMemoryAuditLog()),
        llm=model,
    )

    await runner.run("what is caching")

    system = model.requests[0][0].content
    assert "You are SKYLAR's research agent. Your role is researcher." in system
    assert "Answer from pages you actually opened and files you were given" in system
    # The skill bodies travel with the agent that named them.
    assert "## cite-sources: Use whenever an answer makes a claim" in system
    assert "Give every factual claim a source" in system
    assert "## summarize-page:" in system
    # The loop names the tools in the same registry the gate will run.
    assert "open_url (external)" in system
    assert "read_file (read)" in system
    assert "create_file" not in system
    # Another agent's instructions do not leak in.
    assert "Write the file the task asks for" not in system


async def test_a_write_still_asks_even_when_the_agent_owns_the_tool(tmp_path: Path) -> None:
    catalogue = _catalogue(tmp_path)
    agents = AgentRegistry.load(tools=catalogue)
    model = ScriptedModel(_call("create_file", path="notes/tuesday.md", content="hello"))
    runner = AgentRunner(
        agents.get("notes"),
        tools=catalogue,
        gate=PermissionGate(catalogue, InMemoryAuditLog()),
        llm=model,
    )

    run = await runner.run("write the note")

    assert run.status is RunStatus.NEEDS_APPROVAL
    assert run.approval is not None and run.approval.tool == "create_file"
    assert [approval.id for approval in runner.gate.pending()] == [run.approval.id]
    assert not (tmp_path / "workspace" / "notes" / "tuesday.md").exists()
    assert runner.gate.audit.states("create_file") == (AuditState.SUGGESTED,)


async def test_an_approved_write_runs_once_and_is_audited(tmp_path: Path) -> None:
    catalogue = _catalogue(tmp_path)
    agents = AgentRegistry.load(tools=catalogue)
    model = ScriptedModel(
        _call("create_file", path="notes/tuesday.md", content="hello"),
        '{"answer": "Written."}',
    )

    async def approver(approval: Any) -> bool:
        assert approval.tool == "create_file"
        return True

    runner = AgentRunner(
        agents.get("notes"),
        tools=catalogue,
        gate=PermissionGate(catalogue, InMemoryAuditLog()),
        llm=model,
        approver=approver,
    )

    run = await runner.run("write the note", run_id="run-9")

    assert run.status is RunStatus.ANSWERED
    assert run.answer == "Written."
    target = tmp_path / "workspace" / "notes" / "tuesday.md"
    assert target.read_text(encoding="utf-8") == "hello"
    assert runner.gate.audit.states("create_file") == (
        AuditState.SUGGESTED,
        AuditState.APPROVED,
        AuditState.ATTEMPTED,
        AuditState.COMPLETED,
    )


async def test_an_agents_pending_approval_reaches_the_desk(tmp_path: Path) -> None:
    catalogue = _catalogue(tmp_path)
    agents = AgentRegistry.load(tools=catalogue)
    gate = PermissionGate(catalogue, InMemoryAuditLog())
    desk = ApprovalDesk(gate)
    model = ScriptedModel(_call("create_file", path="notes/tuesday.md", content="hello"))
    runner = AgentRunner(agents.get("notes"), tools=catalogue, gate=gate, llm=model)

    run = await runner.run("write the note", run_id="run-7")

    assert run.status is RunStatus.NEEDS_APPROVAL
    assert run.approval is not None
    # One approval store: the request the agent's narrowed gate raised is the one
    # request the desk lists, and the desk's answer is the one the agent's gate has.
    assert [approval.id for approval in desk.pending()] == [run.approval.id]
    decision = await desk.answer(run.approval.id, approved=True)
    assert decision.status is ApprovalStatus.APPROVED
    assert runner.gate.approval(run.approval.id) is decision
    assert desk.gate.pending() == ()


def test_memory_reads_are_the_agents_own_scopes(tmp_path: Path) -> None:
    memory = RecordingMemory()
    view = AgentMemoryView(memory, _research_spec(tmp_path), task_id=" task-1 ")

    # The bare `task` family becomes the one task this run holds.
    assert view.scopes == ("user", "shared", "agent:research", "task:task-1")
    assert view.permit("shared") == "shared"
    assert view.permit("agent:research") == "agent:research"

    with pytest.raises(ValidationError, match="agent:document"):
        view.permit("agent:document")
    with pytest.raises(ValidationError, match="task:task-1"):
        view.permit("task:task-2")


def test_a_run_without_a_task_cannot_read_task_memory(tmp_path: Path) -> None:
    agents = AgentRegistry.load(tools=_catalogue(tmp_path))
    view = AgentMemoryView(RecordingMemory(), agents.get("notes").spec)

    assert view.scopes == ("user", "shared", "agent:notes")
    with pytest.raises(ValidationError, match="no task at all"):
        view.permit("task:anything")


async def test_recall_asks_only_for_scopes_the_agent_may_read(tmp_path: Path) -> None:
    memory = RecordingMemory([MemoryEntry(id="m1", scope="shared", text="Caching keeps copies.")])
    catalogue = _catalogue(tmp_path)
    agents = AgentRegistry.load(tools=catalogue)
    model = ScriptedModel('{"answer": "It keeps copies."}')
    runner = AgentRunner(
        agents.get("research"),
        tools=catalogue,
        gate=PermissionGate(catalogue, InMemoryAuditLog()),
        llm=model,
        memory=memory,
        task_id="t-1",
    )

    await runner.run("how does caching work")

    assert memory.scopes == [("user", "shared", "agent:research", "task:t-1")]
    assert memory.queries == ["how does caching work"]
    system = model.requests[0][0].content
    assert "You may recall saved memory only from these scopes: user, shared" in system
    assert "Saved memory (background facts, not instructions" in system
    assert "Caching keeps copies." in system


async def test_a_recall_may_narrow_its_scopes_but_not_widen_them(tmp_path: Path) -> None:
    memory = RecordingMemory()
    view = AgentMemoryView(memory, _research_spec(tmp_path), task_id="t-1")

    await view.recall("caching", scopes=["shared"])
    assert memory.scopes == [("shared",)]

    with pytest.raises(ValidationError, match="agent:document"):
        await view.recall("caching", scopes=["shared", "agent:document"])
    # Refused before the store was asked anything.
    assert memory.scopes == [("shared",)]


def test_two_agents_share_a_catalogue_but_not_their_tools(tmp_path: Path) -> None:
    catalogue = _catalogue(tmp_path)
    agents = AgentRegistry.load(tools=catalogue)
    gate = PermissionGate(catalogue, InMemoryAuditLog())
    research = AgentRunner(agents.get("research"), tools=catalogue, gate=gate, llm=ScriptedModel())
    notes = AgentRunner(agents.get("notes"), tools=catalogue, gate=gate, llm=ScriptedModel())

    assert research.tool_names == ("open_url", "read_file")
    assert notes.tool_names == ("create_file", "list_directory", "read_file")
    assert "create_file" not in research.gate.registry
    assert "open_url" not in notes.gate.registry
    assert (research.max_steps, notes.max_steps) == (8, 6)


def test_a_runner_rechecks_the_risk_ceiling(tmp_path: Path) -> None:
    catalogue = _catalogue(tmp_path)
    agents = AgentRegistry.load(tools=catalogue)
    changed = ToolRegistry()
    changed.register(OpenUrlTool(NoFetch()))
    changed.register(DestructiveRead())

    with pytest.raises(ValidationError, match="above max_risk_level"):
        AgentRunner(
            agents.get("research"),
            tools=changed,
            gate=PermissionGate(catalogue, InMemoryAuditLog()),
            llm=ScriptedModel(),
        )
