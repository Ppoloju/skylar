"""Deny by default: a tool call needs a policy decision before it can touch anything.

Each tool's risk level maps to one of three decisions. Read-only work is `auto`,
anything with a side effect is `ask`, and a risk level missing from the policy is
`deny`. An ask-level call creates an approval record instead of running, and the
tool runs only for that exact approval: same tool, same arguments, still pending,
not expired, not used before. Expiry is recorded as a denial.

Every step is written to the audit log, so "why did this happen" has an answer.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from datetime import datetime, timedelta
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from core.errors import PermissionDenied, SkylarError, ToolError, ValidationError
from core.types import ToolCall, ToolResult, utc_now
from tools.audit import AuditLog, summarise_arguments
from tools.registry import Tool, ToolRegistry
from tools.types import ApprovalStatus, AuditState, Decision, Origin, RiskLevel

__all__ = ["DEFAULT_APPROVAL_TTL_S", "DEFAULT_POLICY", "Approval", "PermissionGate"]

# Deny by default: every risk level is listed explicitly, and anything unlisted denies.
DEFAULT_POLICY: dict[RiskLevel, Decision] = {
    RiskLevel.READ: Decision.AUTO,
    RiskLevel.WRITE: Decision.ASK,
    RiskLevel.EXTERNAL: Decision.ASK,
    RiskLevel.DESTRUCTIVE: Decision.ASK,
}

# Five minutes: long enough to read the request, short enough that a forgotten
# approval cannot be used an hour later.
DEFAULT_APPROVAL_TTL_S = 300.0


def arguments_digest(arguments: Mapping[str, Any]) -> str:
    """A stable fingerprint of the arguments, so an approval cannot be reused for others."""
    canonical = json.dumps(dict(arguments), sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class Approval(BaseModel):
    """One request waiting for a person, and the exact call it authorises."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(default_factory=lambda: uuid4().hex)
    tool: str
    arguments_digest: str
    risk: RiskLevel
    summary: str = ""
    status: ApprovalStatus = ApprovalStatus.PENDING
    requested_at: datetime = Field(default_factory=utc_now)
    expires_at: datetime
    decided_by: str = ""
    used_at: datetime | None = None


class PermissionGate:
    """The one place that decides whether a tool may run."""

    def __init__(
        self,
        registry: ToolRegistry,
        audit: AuditLog,
        *,
        policy: Mapping[RiskLevel, Decision] | None = None,
        approval_ttl_s: float = DEFAULT_APPROVAL_TTL_S,
        clock: Callable[[], datetime] = utc_now,
        skill_tools: Mapping[str, str] | None = None,
    ) -> None:
        if approval_ttl_s <= 0:
            raise ValidationError("an approval lifetime must be positive")
        self.registry = registry
        self.audit = audit
        self.policy = dict(DEFAULT_POLICY if policy is None else policy)
        self.approval_ttl_s = approval_ttl_s
        self._clock = clock
        self._approvals: dict[str, Approval] = {}
        # Skill packs name tools their agent may use, but a pack can never add one:
        # this maps a name a pack asked for to that pack, so a call to it is denied
        # and the audit line says which skill overreached.
        self.skill_tools = dict(skill_tools or {})

    # --- policy -------------------------------------------------------------

    def decision_for(self, risk: RiskLevel) -> Decision:
        """The configured decision, or `deny` when the policy says nothing."""
        return self.policy.get(risk, Decision.DENY)

    def decision_for_origin(self, risk: RiskLevel, origin: Origin) -> Decision:
        """The decision for one call, with the voice rule on top.

        Hardening task 19: a voice question must confirm before a call above
        read level runs, even when policy says auto. Voice never lowers a
        decision, and deny stays deny.
        """
        decision = self.decision_for(risk)
        if origin is Origin.VOICE and risk is not RiskLevel.READ and decision is Decision.AUTO:
            return Decision.ASK
        return decision

    def narrowed(
        self, registry: ToolRegistry, *, skill_tools: Mapping[str, str] | None = None
    ) -> PermissionGate:
        """A second gate over fewer tools: one log, policy, clock and approval store.

        The agent runner uses this so one agent's gate knows only its own tools,
        while the audit trail and the approvals stay the app's. Sharing the store
        is what makes the desk work: a request an agent's gate raises is the same
        request the panel lists, and the answer the panel records is the one the
        agent's gate then runs (or refuses) on.
        """
        gate = PermissionGate(
            registry,
            self.audit,
            policy=self.policy,
            approval_ttl_s=self.approval_ttl_s,
            clock=self._clock,
            skill_tools=self.skill_tools if skill_tools is None else skill_tools,
        )
        gate._approvals = self._approvals
        return gate

    # --- approvals ----------------------------------------------------------

    def request_approval(
        self, call: ToolCall, *, run_id: str = "", origin: Origin = Origin.TYPED
    ) -> Approval:
        """Create a pending approval for an ask-level call. Never runs the tool.

        `origin` is forced to ASK before this is called for a voice run; if it
        is passed here and the policy says AUTO, the call still asks rather
        than raising, so no caller can skip the rule by forgetting the check.
        """
        tool = self._require_tool(call, run_id)
        summary = summarise_arguments(call.arguments)
        # A path no approval may allow is refused here, before an approval exists.
        self._check_guard(tool, call, summary, run_id)
        decision = self.decision_for_origin(tool.risk, origin)
        self.audit.record(
            tool=tool.name,
            state=AuditState.SUGGESTED,
            run_id=run_id,
            inputs_summary=summary,
        )
        if decision is Decision.DENY:
            self._record_denied(tool.name, run_id, summary, "policy")
            raise PermissionDenied(f"the policy denies {tool.name}", tool=tool.name)
        if decision is Decision.AUTO:
            raise ValidationError(f"{tool.name} is auto-approved; call execute() instead")

        now = self._clock()
        approval = Approval(
            tool=tool.name,
            arguments_digest=arguments_digest(call.arguments),
            risk=tool.risk,
            summary=summary,
            requested_at=now,
            expires_at=now + timedelta(seconds=self.approval_ttl_s),
        )
        self._approvals[approval.id] = approval
        return approval

    def approve(self, approval_id: str, *, by: str = "user", run_id: str = "") -> Approval:
        """Approve one pending request. Expired requests cannot be approved."""
        self.expire(run_id=run_id)
        approval = self._known(approval_id)
        if approval.status is not ApprovalStatus.PENDING:
            raise PermissionDenied(
                f"approval {approval_id} is {approval.status}, not pending", tool=approval.tool
            )
        approved = approval.model_copy(update={"status": ApprovalStatus.APPROVED, "decided_by": by})
        self._approvals[approval_id] = approved
        self.audit.record(
            tool=approved.tool,
            state=AuditState.APPROVED,
            run_id=run_id,
            inputs_summary=approved.summary,
            decided_by=by,
        )
        return approved

    def deny(self, approval_id: str, *, by: str = "user", run_id: str = "") -> Approval:
        """Refuse one pending request. A denied request can never be approved later."""
        self.expire(run_id=run_id)
        approval = self._known(approval_id)
        if approval.status is not ApprovalStatus.PENDING:
            raise PermissionDenied(
                f"approval {approval_id} is {approval.status}, not pending", tool=approval.tool
            )
        denied = approval.model_copy(update={"status": ApprovalStatus.DENIED, "decided_by": by})
        self._approvals[approval_id] = denied
        self.audit.record(
            tool=denied.tool,
            state=AuditState.DENIED,
            run_id=run_id,
            inputs_summary=denied.summary,
            decided_by=by,
        )
        return denied

    def expire(self, *, run_id: str = "") -> tuple[Approval, ...]:
        """Turn every overdue pending request into a denial, and say which ones."""
        now = self._clock()
        expired: list[Approval] = []
        for approval_id, approval in list(self._approvals.items()):
            if approval.status is ApprovalStatus.PENDING and approval.expires_at <= now:
                gone = approval.model_copy(update={"status": ApprovalStatus.EXPIRED})
                self._approvals[approval_id] = gone
                self._record_denied(gone.tool, run_id, gone.summary, "expiry")
                expired.append(gone)
        return tuple(expired)

    def approval(self, approval_id: str) -> Approval | None:
        """One request the gate has seen, in whatever state it is now."""
        return self._approvals.get(approval_id)

    def pending(self) -> tuple[Approval, ...]:
        """Every request still waiting for an answer, oldest first."""
        waiting = [
            approval
            for approval in self._approvals.values()
            if approval.status is ApprovalStatus.PENDING
        ]
        return tuple(sorted(waiting, key=lambda approval: approval.requested_at))

    # --- running ------------------------------------------------------------

    async def execute(
        self,
        call: ToolCall,
        *,
        approval_id: str | None = None,
        run_id: str = "",
        origin: Origin = Origin.TYPED,
    ) -> ToolResult:
        """Run a call if the policy and any required approval allow it.

        Permission failures raise `PermissionDenied`; a tool that runs and fails
        returns `ok=False`, so the model can read the error and try something else.

        A voice call above read level needs an approval even when policy says
        AUTO (task 19): without one it is refused as "needs approval".
        """
        self.expire(run_id=run_id)
        tool = self._require_tool(call, run_id)
        summary = summarise_arguments(call.arguments)
        self._check_guard(tool, call, summary, run_id)
        decision = self.decision_for_origin(tool.risk, origin)
        if decision is Decision.ASK:
            # `request_approval` already recorded this call as suggested.
            self._consume_approval(approval_id, tool, call, summary, run_id)
        else:
            self.audit.record(
                tool=tool.name,
                state=AuditState.SUGGESTED,
                run_id=run_id,
                inputs_summary=summary,
            )
            if decision is Decision.DENY:
                self._record_denied(tool.name, run_id, summary, "policy")
                raise PermissionDenied(f"the policy denies {tool.name}", tool=tool.name)

        try:
            arguments = tool.validate_input(call.arguments)
        except ValidationError as error:
            self._record_failed(tool.name, run_id, summary)
            return ToolResult(call_id=call.id, ok=False, error=str(error))

        self.audit.record(
            tool=tool.name,
            state=AuditState.ATTEMPTED,
            run_id=run_id,
            inputs_summary=summary,
        )
        try:
            output = await tool.run(arguments)
        except SkylarError as error:
            self._record_failed(tool.name, run_id, summary)
            return ToolResult(call_id=call.id, ok=False, error=str(error))
        except Exception as error:  # a broken tool must not take the whole run down
            self._record_failed(tool.name, run_id, summary)
            return ToolResult(call_id=call.id, ok=False, error=f"{type(error).__name__}: {error}")

        self.audit.record(
            tool=tool.name,
            state=AuditState.COMPLETED,
            run_id=run_id,
            inputs_summary=summary,
        )
        return ToolResult(call_id=call.id, ok=True, output=output)

    # --- internals ----------------------------------------------------------

    def _denial_owner(self, tool: str) -> str:
        """Who asked for a tool this gate does not hold: a skill, or nobody."""
        skill = self.skill_tools.get(tool)
        return f"skill:{skill}" if skill else "unknown tool"

    def _require_tool(self, call: ToolCall, run_id: str) -> Tool:
        try:
            return self.registry.get(call.tool)
        except ToolError as error:
            owner = self._denial_owner(call.tool)
            self._record_denied(
                call.tool,
                run_id,
                summarise_arguments(call.arguments),
                owner,
            )
            if call.tool in self.skill_tools:
                # The model can read why: a pack may narrow, never widen.
                raise ToolError(
                    f"{error}; {owner} asked for it, and a skill may only narrow an "
                    "agent's tools, never add one",
                    tool=call.tool,
                ) from error
            raise

    def _consume_approval(
        self,
        approval_id: str | None,
        tool: Tool,
        call: ToolCall,
        summary: str,
        run_id: str,
    ) -> None:
        if approval_id is None:
            self._record_denied(tool.name, run_id, summary, "no approval")
            raise PermissionDenied(f"{tool.name} needs approval; request one first", tool=tool.name)
        approval = self._approvals.get(approval_id)
        reason = ""
        if approval is None:
            reason = "unknown approval"
        elif approval.tool != tool.name:
            reason = "approval is for a different tool"
        elif approval.arguments_digest != arguments_digest(call.arguments):
            reason = "arguments do not match the approval"
        elif approval.status is ApprovalStatus.USED or approval.used_at is not None:
            reason = "approval was already used"
        elif approval.status is not ApprovalStatus.APPROVED:
            reason = f"approval is {approval.status}"
        if approval is None or reason:
            self._record_denied(tool.name, run_id, summary, reason or "no approval")
            raise PermissionDenied(f"{tool.name} needs a valid approval: {reason}", tool=tool.name)

        self._approvals[approval_id] = approval.model_copy(
            update={"status": ApprovalStatus.USED, "used_at": self._clock()}
        )

    def _check_guard(self, tool: Tool, call: ToolCall, summary: str, run_id: str) -> None:
        """The tool's own refusal, recorded as a denial before any approval exists."""
        try:
            tool.guard(call.arguments)
        except PermissionDenied as error:
            self._record_denied(tool.name, run_id, summary, "guard")
            raise PermissionDenied(str(error), tool=tool.name) from error

    def _known(self, approval_id: str) -> Approval:
        try:
            return self._approvals[approval_id]
        except KeyError:
            raise ValidationError(f"unknown approval {approval_id!r}") from None

    def _record_denied(self, tool: str, run_id: str, summary: str, by: str) -> None:
        self.audit.record(
            tool=tool,
            state=AuditState.DENIED,
            run_id=run_id,
            inputs_summary=summary,
            decided_by=by,
        )

    def _record_failed(self, tool: str, run_id: str, summary: str) -> None:
        self.audit.record(
            tool=tool,
            state=AuditState.FAILED,
            run_id=run_id,
            inputs_summary=summary,
        )
