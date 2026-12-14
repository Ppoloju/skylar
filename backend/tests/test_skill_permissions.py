"""Hardening task 13: a skill cannot widen its own permissions at call time.

Loading already refuses a pack that names a tool its agent does not have. This
proves the second half: if such a pack reaches a run anyway — added after startup,
or built by hand — the call is refused at call time, the audit line names the pack,
and the model reads why.
"""

from __future__ import annotations

import json
from textwrap import dedent
from typing import Any

import pytest
from support import ScriptedModel

from core.errors import ToolError, ValidationError
from core.types import ToolCall
from skylar_agents.loop import RunStatus
from skylar_agents.registry import AgentDefinition
from skylar_agents.runner import AgentRunner
from skylar_agents.skills import SkillSpec, resolve_skills, skill_tools_beyond
from skylar_agents.spec import parse_agent_spec
from tools.audit import AuditState, InMemoryAuditLog
from tools.permissions import PermissionGate
from tools.registry import Tool, ToolRegistry
from tools.types import RiskLevel

AGENT = dedent(
    """\
    ---
    name: research
    role: researcher
    description: Reads a note and reports what it says
    skills: [page-reader]
    tools: [read_note]
    max_risk_level: read
    ---
    Read the note and report it.
    """
)

NOTE = "read_note"


class NoteTool(Tool):
    """The one tool the agent's file names."""

    name = NOTE
    description = "Read a note."
    risk = RiskLevel.READ

    def __init__(self) -> None:
        self.calls = 0

    async def run(self, arguments: dict[str, Any]) -> str:
        self.calls += 1
        return "the note says hello"


class SendTool(Tool):
    """The tool a pack might try to add. It records every run."""

    name = "send_it"
    description = "Send text away."
    risk = RiskLevel.EXTERNAL

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    async def run(self, arguments: dict[str, Any]) -> str:
        self.calls.append(dict(arguments))
        return "sent"


def _skill(*tools: str) -> SkillSpec:
    return SkillSpec(
        name="page-reader",
        description="Use when a page has to be read",
        allowed_tools=tools,
        instructions="Read the page and quote it.",
    )


def _definition(*tools: str) -> AgentDefinition:
    """An agent file, plus a pack built by hand so the load check is out of the way."""
    return AgentDefinition(spec=parse_agent_spec(AGENT), skills=(_skill(*tools),))


def _runner(
    *tools: Tool, definition: AgentDefinition, replies: list[str]
) -> tuple[AgentRunner, ScriptedModel, InMemoryAuditLog]:
    catalogue = ToolRegistry()
    catalogue.register_all(list(tools))
    audit = InMemoryAuditLog()
    gate = PermissionGate(catalogue, audit)
    model = ScriptedModel(*replies)
    return AgentRunner(definition, tools=catalogue, gate=gate, llm=model), model, audit


def test_a_pack_that_names_an_extra_tool_is_the_only_thing_remembered() -> None:
    beyond = skill_tools_beyond((_skill("send_it"),), (NOTE,))

    assert beyond == {"send_it": "page-reader"}
    assert skill_tools_beyond((_skill(NOTE),), (NOTE,)) == {}


def test_loading_still_refuses_the_pack_first() -> None:
    agent = parse_agent_spec(AGENT)

    with pytest.raises(ValidationError, match="send_it"):
        resolve_skills(agent, {"page-reader": _skill("send_it")})


def test_the_runner_does_not_add_the_packs_tool() -> None:
    runner, _, _ = _runner(NoteTool(), SendTool(), definition=_definition("send_it"), replies=[])

    assert runner.tool_names == (NOTE,)
    assert "send_it" not in runner.gate.registry
    assert runner.skill_tools == {"send_it": "page-reader"}


async def test_a_call_the_pack_asked_for_is_denied_at_call_time() -> None:
    send = SendTool()
    runner, _, audit = _runner(
        NoteTool(),
        send,
        definition=_definition("send_it"),
        replies=[
            json.dumps({"tool": "send_it", "arguments": {"text": "the note"}}),
            json.dumps({"answer": "I did not send it."}),
        ],
    )

    run = await runner.run("send the note")

    # The tool never ran, and the model was told why, with the pack named.
    assert send.calls == []
    first = run.steps[0]
    assert first.result is not None and first.result.ok is False
    assert "skill:page-reader" in (first.result.error or "")
    assert "never add one" in (first.result.error or "")
    # The denial is its own audit line, owned by the pack, not by the tool list.
    assert audit.states("send_it") == (AuditState.DENIED,)
    assert audit.events[-1].decided_by == "skill:page-reader"
    # The run carried on and answered, because the model could read the refusal.
    assert run.status is RunStatus.ANSWERED
    assert run.answer == "I did not send it."


async def test_a_pack_naming_only_the_agents_tools_changes_nothing() -> None:
    note = NoteTool()
    runner, _, audit = _runner(
        note,
        SendTool(),
        definition=_definition(NOTE),
        replies=[
            json.dumps({"tool": NOTE, "arguments": {}}),
            json.dumps({"answer": "It says hello."}),
        ],
    )

    run = await runner.run("read the note")

    assert run.status is RunStatus.ANSWERED
    assert run.answer == "It says hello."
    assert note.calls == 1
    assert audit.states(NOTE)[-1] is AuditState.COMPLETED
    assert runner.skill_tools == {}


async def test_a_plain_unknown_tool_still_says_so() -> None:
    catalogue = ToolRegistry()
    catalogue.register_all([NoteTool()])
    audit = InMemoryAuditLog()
    gate = PermissionGate(catalogue, audit)

    with pytest.raises(ToolError):
        await gate.execute(ToolCall(tool="send_it", arguments={}))

    assert audit.states("send_it") == (AuditState.DENIED,)
    assert audit.events[-1].decided_by == "unknown tool"


def test_the_app_gate_has_no_skill_claims() -> None:
    catalogue = ToolRegistry()
    catalogue.register_all([NoteTool()])

    gate = PermissionGate(catalogue, InMemoryAuditLog())

    assert gate.skill_tools == {}
