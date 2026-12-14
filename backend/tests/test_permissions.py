"""Phase 3.9 and the Gate 3 proof: a destructive tool needs an unexpired, unused approval."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel

from core.errors import PermissionDenied, ToolError, ValidationError
from core.types import ToolCall, utc_now
from tools.audit import InMemoryAuditLog
from tools.permissions import PermissionGate
from tools.registry import Tool, ToolRegistry
from tools.types import ApprovalStatus, AuditState, Decision, Origin, RiskLevel


class TextInput(BaseModel):
    text: str


class PathInput(BaseModel):
    path: str


class EchoTool(Tool):
    name = "echo"
    description = "Repeat the text back."
    risk = RiskLevel.READ
    input_model = TextInput

    def __init__(self) -> None:
        self.calls = 0

    async def run(self, arguments: dict[str, Any]) -> str:
        self.calls += 1
        return str(arguments["text"])


class WriteNoteTool(Tool):
    name = "write_note"
    description = "Write one small note."
    risk = RiskLevel.WRITE
    input_model = PathInput

    def __init__(self) -> None:
        self.calls = 0

    async def run(self, arguments: dict[str, Any]) -> str:
        self.calls += 1
        Path(arguments["path"]).write_text("note", encoding="utf-8")
        return "written"


class DeleteFileTool(Tool):
    name = "delete_file"
    description = "Delete one file."
    risk = RiskLevel.DESTRUCTIVE
    input_model = PathInput

    def __init__(self) -> None:
        self.calls = 0

    async def run(self, arguments: dict[str, Any]) -> str:
        self.calls += 1
        Path(arguments["path"]).unlink()
        return f"deleted {arguments['path']}"


class CrashTool(Tool):
    name = "crash"
    risk = RiskLevel.READ

    async def run(self, arguments: dict[str, Any]) -> str:
        raise RuntimeError("boom")


class FakeClock:
    """A clock tests can move forward without sleeping."""

    def __init__(self) -> None:
        self.now: datetime = utc_now()

    def __call__(self) -> datetime:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += timedelta(seconds=seconds)


def _gate(
    *tools: Tool,
    policy: dict[RiskLevel, Decision] | None = None,
    ttl: float = 300.0,
    clock: FakeClock | None = None,
) -> tuple[PermissionGate, InMemoryAuditLog]:
    registry = ToolRegistry()
    registry.register_all(tools)
    audit = InMemoryAuditLog()
    return PermissionGate(
        registry, audit, policy=policy, approval_ttl_s=ttl, clock=clock or utc_now
    ), audit


def _call(tool: str, **arguments: Any) -> ToolCall:
    return ToolCall(tool=tool, arguments=arguments)


def test_the_default_policy_asks_before_side_effects() -> None:
    gate, _ = _gate()

    assert gate.decision_for(RiskLevel.READ) is Decision.AUTO
    assert gate.decision_for(RiskLevel.WRITE) is Decision.ASK
    assert gate.decision_for(RiskLevel.EXTERNAL) is Decision.ASK
    assert gate.decision_for(RiskLevel.DESTRUCTIVE) is Decision.ASK


def test_an_unlisted_risk_level_is_denied() -> None:
    # Deny by default: if a new risk level ever appears, it starts denied.
    gate, _ = _gate(policy={RiskLevel.READ: Decision.AUTO})

    assert gate.decision_for(RiskLevel.DESTRUCTIVE) is Decision.DENY


async def test_a_voice_write_must_ask_even_when_policy_allows_auto(tmp_path: Path) -> None:
    # Hardening task 19: policy may trust a typed write and still distrust a
    # spoken one. Voice forces ASK above read level; typed keeps AUTO.
    tool = WriteNoteTool()
    gate, _audit = _gate(
        tool,
        policy={
            RiskLevel.READ: Decision.AUTO,
            RiskLevel.WRITE: Decision.AUTO,
        },
    )
    call = _call("write_note", path=str(tmp_path / "note.txt"))

    with pytest.raises(PermissionDenied):
        await gate.execute(call, origin=Origin.VOICE)
    assert tool.calls == 0
    assert not (tmp_path / "note.txt").exists()

    approval = gate.request_approval(call, origin=Origin.VOICE)
    assert approval.status is ApprovalStatus.PENDING
    gate.approve(approval.id)
    result = await gate.execute(call, approval_id=approval.id, origin=Origin.VOICE)
    assert result.ok is True
    assert tool.calls == 1
    assert (tmp_path / "note.txt").exists()

    typed_tool = WriteNoteTool()
    typed_gate, _ = _gate(
        typed_tool,
        policy={RiskLevel.READ: Decision.AUTO, RiskLevel.WRITE: Decision.AUTO},
    )
    typed_call = _call("write_note", path=str(tmp_path / "typed.txt"))
    typed_result = await typed_gate.execute(typed_call, origin=Origin.TYPED)
    assert typed_result.ok is True
    assert typed_tool.calls == 1


async def test_a_voice_read_still_runs_without_approval() -> None:
    tool = EchoTool()
    gate, _ = _gate(tool)
    result = await gate.execute(_call("echo", text="hi"), origin=Origin.VOICE)
    assert result.ok is True
    assert tool.calls == 1


async def test_a_read_tool_runs_without_an_approval() -> None:
    tool = EchoTool()
    gate, audit = _gate(tool)

    result = await gate.execute(_call("echo", text="hi"))

    assert result.ok is True
    assert result.output == "hi"
    assert tool.calls == 1
    assert audit.states("echo") == (
        AuditState.SUGGESTED,
        AuditState.ATTEMPTED,
        AuditState.COMPLETED,
    )


async def test_a_destructive_tool_cannot_run_without_an_approval_record(tmp_path: Path) -> None:
    target = tmp_path / "important.txt"
    target.write_text("keep me", encoding="utf-8")
    tool = DeleteFileTool()
    gate, audit = _gate(tool)

    with pytest.raises(PermissionDenied):
        await gate.execute(_call("delete_file", path=str(target)))

    assert tool.calls == 0
    assert target.exists()
    assert AuditState.DENIED in audit.states("delete_file")
    assert AuditState.ATTEMPTED not in audit.states("delete_file")


async def test_an_approved_call_runs_once_and_then_the_approval_is_spent(tmp_path: Path) -> None:
    target = tmp_path / "important.txt"
    target.write_text("keep me", encoding="utf-8")
    tool = DeleteFileTool()
    gate, audit = _gate(tool)
    call = _call("delete_file", path=str(target))

    approval = gate.request_approval(call)
    assert approval.status is ApprovalStatus.PENDING
    assert gate.pending() == (approval,)

    gate.approve(approval.id)
    result = await gate.execute(call, approval_id=approval.id)

    assert result.ok is True
    assert not target.exists()
    assert tool.calls == 1
    assert audit.states("delete_file") == (
        AuditState.SUGGESTED,
        AuditState.APPROVED,
        AuditState.ATTEMPTED,
        AuditState.COMPLETED,
    )

    with pytest.raises(PermissionDenied) as caught:
        await gate.execute(call, approval_id=approval.id)
    assert "already used" in str(caught.value)
    assert tool.calls == 1


async def test_an_approval_only_covers_its_own_arguments(tmp_path: Path) -> None:
    first = tmp_path / "first.txt"
    second = tmp_path / "second.txt"
    first.write_text("a", encoding="utf-8")
    second.write_text("b", encoding="utf-8")
    tool = DeleteFileTool()
    gate, _ = _gate(tool)

    approval = gate.request_approval(_call("delete_file", path=str(first)))
    gate.approve(approval.id)

    with pytest.raises(PermissionDenied) as caught:
        await gate.execute(_call("delete_file", path=str(second)), approval_id=approval.id)

    assert "do not match" in str(caught.value)
    assert second.exists()
    assert tool.calls == 0


async def test_an_approval_only_covers_its_own_tool(tmp_path: Path) -> None:
    note = tmp_path / "note.txt"
    delete = DeleteFileTool()
    write = WriteNoteTool()
    gate, _ = _gate(delete, write)

    approval = gate.request_approval(_call("delete_file", path=str(note)))
    gate.approve(approval.id)

    with pytest.raises(PermissionDenied) as caught:
        await gate.execute(_call("write_note", path=str(note)), approval_id=approval.id)

    assert "different tool" in str(caught.value)
    assert write.calls == 0


async def test_an_expired_approval_counts_as_a_denial(tmp_path: Path) -> None:
    target = tmp_path / "important.txt"
    target.write_text("keep me", encoding="utf-8")
    clock = FakeClock()
    tool = DeleteFileTool()
    gate, audit = _gate(tool, ttl=60, clock=clock)

    approval = gate.request_approval(_call("delete_file", path=str(target)))
    clock.advance(61)
    expired = gate.expire()

    assert [item.status for item in expired] == [ApprovalStatus.EXPIRED]
    with pytest.raises(PermissionDenied):
        await gate.execute(_call("delete_file", path=str(target)), approval_id=approval.id)
    assert target.exists()
    assert tool.calls == 0
    assert any(event.decided_by == "expiry" for event in audit.for_tool("delete_file"))


async def test_an_expired_approval_cannot_be_approved_later(tmp_path: Path) -> None:
    clock = FakeClock()
    gate, _ = _gate(DeleteFileTool(), ttl=10, clock=clock)
    approval = gate.request_approval(_call("delete_file", path=str(tmp_path / "x.txt")))
    clock.advance(11)

    with pytest.raises(PermissionDenied):
        gate.approve(approval.id)


async def test_a_denied_request_never_runs(tmp_path: Path) -> None:
    target = tmp_path / "important.txt"
    target.write_text("keep me", encoding="utf-8")
    tool = DeleteFileTool()
    gate, audit = _gate(tool)
    call = _call("delete_file", path=str(target))

    approval = gate.request_approval(call)
    denied = gate.deny(approval.id)

    assert denied.status is ApprovalStatus.DENIED
    assert any(event.state is AuditState.DENIED for event in audit.for_tool("delete_file"))
    with pytest.raises(PermissionDenied):
        await gate.execute(call, approval_id=approval.id)
    assert tool.calls == 0
    assert target.exists()


async def test_a_deny_policy_creates_no_approval_at_all(tmp_path: Path) -> None:
    tool = DeleteFileTool()
    gate, _ = _gate(tool, policy={RiskLevel.DESTRUCTIVE: Decision.DENY})
    call = _call("delete_file", path=str(tmp_path / "x.txt"))

    with pytest.raises(PermissionDenied):
        gate.request_approval(call)
    assert gate.pending() == ()
    with pytest.raises(PermissionDenied):
        await gate.execute(call)
    assert tool.calls == 0


async def test_a_write_tool_also_waits_for_approval(tmp_path: Path) -> None:
    tool = WriteNoteTool()
    gate, _ = _gate(tool)

    with pytest.raises(PermissionDenied):
        await gate.execute(_call("write_note", path=str(tmp_path / "note.txt")))

    assert tool.calls == 0


def test_an_auto_approved_tool_needs_no_approval_request() -> None:
    gate, _ = _gate(EchoTool())

    with pytest.raises(ValidationError):
        gate.request_approval(_call("echo", text="hi"))


def test_unknown_approval_ids_are_refused() -> None:
    gate, _ = _gate(EchoTool())

    with pytest.raises(ValidationError):
        gate.approve("does-not-exist")
    with pytest.raises(ValidationError):
        gate.deny("does-not-exist")


async def test_an_unknown_tool_is_denied_and_audited() -> None:
    gate, audit = _gate(EchoTool())

    with pytest.raises(ToolError):
        await gate.execute(_call("not_a_tool"))

    assert AuditState.DENIED in audit.states("not_a_tool")


async def test_invalid_arguments_return_a_failed_result() -> None:
    tool = EchoTool()
    gate, audit = _gate(tool)

    result = await gate.execute(_call("echo"))

    assert result.ok is False
    assert "invalid argument" in result.error
    assert tool.calls == 0
    assert AuditState.FAILED in audit.states("echo")


async def test_a_crashing_tool_returns_a_failed_result_instead_of_raising() -> None:
    gate, audit = _gate(CrashTool())

    result = await gate.execute(_call("crash"))

    assert result.ok is False
    assert "RuntimeError: boom" in result.error
    assert AuditState.FAILED in audit.states("crash")
