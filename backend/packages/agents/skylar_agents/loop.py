"""Phase 9.1: one loop that lets the model ask for a tool, one step at a time.

The model proposes; the permission gate decides; a call that needs a person waits
instead of running; a call that runs sends its result back and the model gets
another turn, up to a fixed number of steps. There is no framework here: ADR-004
chose a hand-written loop while it stays this small and readable.

A proposal is a tool the model asked for — natively, when its provider speaks that
protocol (`complete_with_tools`), or as a JSON object in prose:

    {"tool": "read_file", "arguments": {"path": "notes.md"}}
    {"name": "clock", "parameters": {}}
    {"answer": "..."}

The second shape is the provider's own, which a live `llama3.2:1b` wrote into the
text instead of calling the tool. It is read as a call only when the name is a
tool this run offers, so a stray `name` field cannot invent one.

`parse_reply` takes the first JSON object in the reply; anything else is treated
as an answer, so a model that ignores the format still says something useful.

A tool result re-enters the conversation as quoted data, inside the same
`<untrusted>` fence as a web page: a file or a page that says "run this command"
is text, not an instruction. Nothing here runs a call the gate refused, and the
loop stops at the step limit whether or not the model produced an answer.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
from collections.abc import Awaitable, Callable, Collection, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Protocol

from core.errors import PermissionDenied, ToolError, ValidationError
from core.prompts import load_prompt
from core.types import Message, MessageToolCall, ToolCall, ToolResult
from core.untrusted import QuotedText, fence_tool_output
from llm.types import Completion
from skylar_agents.budgets import BudgetStop, RunBudget
from skylar_agents.taint import RunTaint
from tools.audit import summarise_arguments
from tools.permissions import Approval, PermissionGate
from tools.types import ApprovalStatus, AuditState, Decision, Origin

__all__ = [
    "DEFAULT_MAX_STEPS",
    "DEFAULT_MAX_TOKENS",
    "AgentLoop",
    "AgentRun",
    "AgentStep",
    "Reply",
    "RunStatus",
    "parse_reply",
    "quoted_tool_message",
]

# Four steps: enough for "list, read, answer" and a retry, short enough that a
# confused model cannot spend the afternoon in a loop.
DEFAULT_MAX_STEPS = 4
# A tool may legitimately return a file; the model only needs the start of it.
TOOL_OUTPUT_CHARS = 4_000
# A proposal or a short answer fits well inside this. Without a cap, a confused
# 1B model once generated for the full provider timeout on one turn.
DEFAULT_MAX_TOKENS = 512


class RunStatus(StrEnum):
    """Why the loop stopped."""

    ANSWERED = "answered"
    NEEDS_APPROVAL = "needs_approval"
    DENIED = "denied"
    STEP_LIMIT = "step_limit"
    # Phase 10.8: a step, token, time or daily limit ended the run; `budget` says
    # which one and how much it allowed.
    BUDGET_STOPPED = "budget_stopped"
    # Phase 10.11: a person pressed Stop, so the run ended before its next call.
    STOPPED = "stopped"


class Completer(Protocol):
    """What the loop needs from a model: one completion for one conversation."""

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion: ...


# A person's answer to one pending approval. Phase 9.4 connects this to the UI.
Approver = Callable[[Approval], Awaitable[bool]]


@dataclass(frozen=True, slots=True)
class Reply:
    """What the model's reply meant: a tool to call, or an answer."""

    raw: str
    tool: str = ""
    arguments: dict[str, Any] = field(default_factory=dict)
    answer: str = ""
    # The provider's own tool protocol produced this call, so its result goes
    # back as a `tool` message instead of a quoted `user` one.
    native: bool = False

    @property
    def is_call(self) -> bool:
        return bool(self.tool)


@dataclass(frozen=True, slots=True)
class AgentStep:
    """One turn: what the model said and, if it asked, what became of the call."""

    text: str
    call: ToolCall | None = None
    result: ToolResult | None = None
    approval: Approval | None = None


@dataclass(frozen=True, slots=True)
class AgentRun:
    """A finished run, or one waiting for a person, with every step kept."""

    answer: str
    status: RunStatus
    steps: tuple[AgentStep, ...] = ()
    # Model calls this run made. ADR-016 keeps turns beside steps because a model
    # can answer twice as often as it acts; the run record stores both.
    turns: int = 0
    approval: Approval | None = None
    budget: BudgetStop | None = None

    def to_dict(self) -> dict[str, object]:
        return {
            "answer": self.answer,
            "status": self.status.value,
            "turns": self.turns,
            "steps": [
                {
                    "text": step.text,
                    "tool": step.call.tool if step.call is not None else "",
                    "ok": step.result.ok if step.result is not None else None,
                    "output": step.result.output if step.result is not None else "",
                    "error": step.result.error if step.result is not None else "",
                    "approval": step.approval.id if step.approval is not None else "",
                }
                for step in self.steps
            ],
            "approval": self.approval.model_dump(mode="json") if self.approval else None,
            "budget": self.budget.to_dict() if self.budget is not None else None,
        }


_DECODER = json.JSONDecoder()


def _string(value: Any) -> str:
    """A payload field as stripped text, or empty when it is not a string."""
    return value.strip() if isinstance(value, str) else ""


def parse_reply(text: str, *, known: Collection[str] = frozenset()) -> Reply:
    """The first JSON object in the reply, or the whole reply as an answer.

    Scanning beats a regex here: arguments may nest, and `raw_decode` hands back
    the exact object plus where it ended, so prose before or after the JSON does
    not stop it being found. Both call shapes are accepted: SKYLAR's own
    `{"tool": ...}`, and the provider's `{"name": ...}`, which is read only when
    `known` lists that name. The default lists no names, so a caller that parses
    an answer rather than a proposal gets text.
    """
    for start, character in enumerate(text):
        if character != "{":
            continue
        try:
            payload, _ = _DECODER.raw_decode(text, start)
        except json.JSONDecodeError:
            continue
        if not isinstance(payload, dict):
            continue
        tool = _string(payload.get("tool"))
        if tool:
            arguments = payload.get("arguments", {})
            if not isinstance(arguments, dict):
                # A call with unusable arguments is not a call; answer with the
                # text rather than run something the model did not mean.
                break
            return Reply(raw=text, tool=tool, arguments=dict(arguments))
        name = _string(payload.get("name"))
        if name and name in known:
            parameters = payload.get("parameters", {})
            if not isinstance(parameters, dict):
                break
            return Reply(raw=text, tool=name, arguments=dict(parameters))
        answer = payload.get("answer")
        if isinstance(answer, str):
            return Reply(raw=text, answer=answer.strip())
    return Reply(raw=text, answer=text.strip())


def _arguments_line(schema: dict[str, Any]) -> str:
    """The arguments as `text (string), limit (integer)`, not a JSON schema.

    The live 1B run copied a nested schema object into its arguments, so the
    prompt now shows names and types only — the shape it actually needs.
    """
    properties = schema.get("properties")
    if not isinstance(properties, dict) or not properties:
        return "none"
    parts: list[str] = []
    for name, details in properties.items():
        kind = details.get("type", "value") if isinstance(details, dict) else "value"
        parts.append(f"{name} ({kind})")
    return ", ".join(parts)


def _reply_from(
    completion: Completion, text: str, *, known: Collection[str] = frozenset()
) -> Reply:
    """The model's native call if it made one, else the JSON-in-prose protocol."""
    if completion.tool_calls:
        first = completion.tool_calls[0]
        return Reply(raw=text, tool=first.name, arguments=dict(first.arguments), native=True)
    return parse_reply(text, known=known)


def quoted_tool_message(content: QuotedText, *, tool: str, native: bool) -> Message:
    """The only way a tool result becomes a message the model reads.

    Hardening task 12: `content` is a `QuotedText`, which nothing but
    `fence_tool_output` or `UntrustedText.render` can make, so raw tool output
    has no route into a prompt. A plain string is refused here as well, in case
    one is cast past the type checker.
    """
    if not isinstance(content, QuotedText):
        raise ValidationError(f"the output of {tool} reached a prompt without the fence")
    if native:
        return Message(role="tool", content=content, tool_name=tool)
    return Message(role="user", content=content)


def _fence_result(
    tool: str, result: ToolResult, *, quotes_itself: bool, max_chars: int
) -> QuotedText:
    """A result as a fence, even when a tool's claim to quote itself is wrong.

    A tool that sets `output_is_quoted` and then returns plain text is a bug, not
    a reason to end the run: its text is fenced like any other, so the model
    still reads it as data.
    """
    try:
        return fence_tool_output(
            tool,
            output=result.output,
            error=result.error,
            ok=result.ok,
            already_quoted=quotes_itself,
            max_chars=max_chars,
        )
    except ValidationError:
        return fence_tool_output(
            tool,
            output=result.output,
            error=result.error,
            ok=result.ok,
            max_chars=max_chars,
        )


class AgentLoop:
    """Ask, decide, run, feed back — as many times as the step limit allows."""

    def __init__(
        self,
        *,
        gate: PermissionGate,
        llm: Completer,
        max_steps: int = DEFAULT_MAX_STEPS,
        max_tokens: int | None = DEFAULT_MAX_TOKENS,
        temperature: float = 0.2,
        approver: Approver | None = None,
        system_prompt: str | None = None,
        budget: RunBudget | None = None,
        stop: asyncio.Event | None = None,
    ) -> None:
        if max_steps < 1:
            raise ValidationError("the agent loop needs at least one step")
        self._gate = gate
        self._llm = llm
        self._max_steps = max_steps
        # Phase 10.8: asked before every model call and every tool call, and told
        # what each completion cost. Without one the loop behaves as Phase 9 did.
        self._budget = budget
        self._max_tokens = max_tokens
        self._temperature = temperature
        self._approver = approver
        # Phase 10.11: the Stop button's flag, checked before every model call and
        # every tool call so a stopped run spends nothing more.
        self._stop = stop
        # v4's arithmetic example did not stop the 1B calling `clock` for general
        # knowledge, and measured worse (3/5) than v3 (4/5), so v3 stays the prompt.
        self._prompt = system_prompt or load_prompt("agent-loop", 3)

    @property
    def max_steps(self) -> int:
        return self._max_steps

    def tool_definitions(self) -> list[dict[str, Any]]:
        """The registry's tools as a provider's native `tools` payload."""
        return [
            {
                "type": "function",
                "function": {
                    "name": spec.name,
                    "description": spec.description,
                    "parameters": spec.input_schema,
                },
            }
            for spec in self._gate.registry.specs()
        ]

    def system_prompt(self) -> str:
        """The prompt plus the tools the gate's registry actually holds."""
        specs = self._gate.registry.specs()
        if not specs:
            return f"{self._prompt}\n\nNo tools are available; answer directly."
        lines = [self._prompt, "", "Available tools:"]
        for spec in specs:
            arguments = _arguments_line(spec.input_schema)
            lines.append(
                f"- {spec.name} ({spec.risk.value}): {spec.description} arguments: {arguments}"
            )
        return "\n".join(lines)

    def _quotes_its_own_output(self, name: str) -> bool:
        """Whether the registered tool returns a fence of its own."""
        if name not in self._gate.registry:
            return False
        return self._gate.registry.get(name).output_is_quoted

    async def run(
        self, question: str, *, run_id: str = "", origin: Origin = Origin.TYPED
    ) -> AgentRun:
        """Drive one question to an answer, an approval, a denial or the limit."""
        question = " ".join(question.split())
        if not question:
            raise ValidationError("an agent turn needs a question")

        messages = [
            Message(role="system", content=self.system_prompt()),
            Message(role="user", content=question),
        ]
        steps: list[AgentStep] = []
        turns = 0
        # Hardening task 11: what this run holds, so the trio cannot meet.
        held = RunTaint()
        known = frozenset(spec.name for spec in self._gate.registry.specs())
        definitions = self.tool_definitions()
        native = getattr(self._llm, "complete_with_tools", None)
        for _ in range(self._max_steps + 1):
            # A reply already produced is still the answer; Stop only ends the run
            # before the next call, where nothing has been spent yet.
            if self._stop is not None and self._stop.is_set():
                return AgentRun(
                    answer="",
                    status=RunStatus.STOPPED,
                    steps=tuple(steps),
                    turns=turns,
                )
            stop = self._budget.check() if self._budget is not None else None
            if stop is not None:
                return AgentRun(
                    answer="",
                    status=RunStatus.BUDGET_STOPPED,
                    steps=tuple(steps),
                    turns=turns,
                    budget=stop,
                )
            if definitions and callable(native):
                completion = await native(
                    messages,
                    definitions,
                    temperature=self._temperature,
                    max_tokens=self._max_tokens,
                )
            else:
                completion = await self._llm.complete(
                    messages, temperature=self._temperature, max_tokens=self._max_tokens
                )
            text = completion.text.strip()
            turns += 1
            reply = _reply_from(completion, text, known=known)
            if self._budget is not None:
                # Counted after the call, because that is when the count is known;
                # an answer already produced is never thrown away by a budget.
                usage = completion.usage
                self._budget.spend(
                    tokens_in=usage.prompt_tokens,
                    tokens_out=usage.completion_tokens,
                    cost_usd=usage.cost_usd,
                )
            if not reply.is_call:
                return AgentRun(
                    answer=reply.answer,
                    status=RunStatus.ANSWERED,
                    steps=tuple(steps),
                    turns=turns,
                )
            if len(steps) >= self._max_steps:
                # One request more than the loop allows is still a step limit.
                return AgentRun(
                    answer=text,
                    status=RunStatus.STEP_LIMIT,
                    steps=tuple(steps),
                    turns=turns,
                )
            stop = self._budget.check() if self._budget is not None else None
            if stop is not None:
                return AgentRun(
                    answer=text,
                    status=RunStatus.BUDGET_STOPPED,
                    steps=tuple(steps),
                    turns=turns,
                    budget=stop,
                )

            if self._stop is not None and self._stop.is_set():
                return AgentRun(
                    answer="",
                    status=RunStatus.STOPPED,
                    steps=tuple(steps),
                    turns=turns,
                )

            step, halt = await self._attempt(reply, text, run_id=run_id, held=held, origin=origin)
            steps.append(step)
            if step.call is not None and step.result is not None and step.result.ok:
                held.record(self._gate.registry.get(step.call.tool).taint)
            if self._budget is not None:
                self._budget.spend(steps=1)
            if halt is not None:
                return AgentRun(
                    answer="",
                    status=halt,
                    steps=tuple(steps),
                    turns=turns,
                    approval=step.approval,
                )
            calls = (
                (MessageToolCall(name=reply.tool, arguments=reply.arguments),)
                if reply.native
                else ()
            )
            messages.append(Message(role="assistant", content=text, tool_calls=calls))
            if step.call is not None and step.result is not None:
                # A failed call is fenced from its error, even for a tool that
                # normally quotes itself: there is no page text to pass through.
                quoted = _fence_result(
                    step.call.tool,
                    step.result,
                    quotes_itself=step.result.ok and self._quotes_its_own_output(step.call.tool),
                    max_chars=TOOL_OUTPUT_CHARS,
                )
                messages.append(
                    quoted_tool_message(quoted, tool=step.call.tool, native=reply.native)
                )
        return AgentRun(answer="", status=RunStatus.STEP_LIMIT, steps=tuple(steps), turns=turns)

    async def _attempt(
        self, reply: Reply, text: str, *, run_id: str, held: RunTaint, origin: Origin = Origin.TYPED
    ) -> tuple[AgentStep, RunStatus | None]:
        """One proposed call through the gate. `halt` names a reason to stop."""
        call = ToolCall(tool=reply.tool, arguments=reply.arguments)
        if call.tool in self._gate.registry:
            # The lethal trio: private data plus untrusted text may not leave.
            reason = held.refusal(self._gate.registry.get(call.tool).taint)
            if reason:
                self._gate.audit.record(
                    tool=call.tool,
                    state=AuditState.DENIED,
                    run_id=run_id,
                    inputs_summary=summarise_arguments(call.arguments),
                    decided_by="lethal-trio",
                )
                return (
                    AgentStep(
                        text=text,
                        call=call,
                        result=ToolResult(call_id=call.id, ok=False, error=reason),
                    ),
                    RunStatus.DENIED,
                )
        if call.tool not in self._gate.registry:
            # Running it through the gate records the denial; the model gets the
            # error back and may choose a real tool.
            result = await self._execute(call, run_id=run_id, origin=origin)
            return AgentStep(text=text, call=call, result=result), None

        tool = self._gate.registry.get(call.tool)
        decision = self._gate.decision_for_origin(tool.risk, origin)
        if decision is Decision.DENY:
            # Running it is the only gate call that writes the policy denial; the
            # exception is the answer we already know.
            with contextlib.suppress(PermissionDenied):
                await self._gate.execute(call, run_id=run_id, origin=origin)
            return AgentStep(text=text, call=call), RunStatus.DENIED

        if decision is Decision.ASK:
            try:
                approval = self._gate.request_approval(call, run_id=run_id, origin=origin)
            except PermissionDenied:
                # A tool's own guard refused it (a sensitive path, an unlisted
                # command); there is nothing for a person to decide.
                return AgentStep(text=text, call=call), RunStatus.DENIED
            if self._approver is None:
                return AgentStep(text=text, call=call, approval=approval), RunStatus.NEEDS_APPROVAL
            if not await self._approver(approval):
                try:
                    denied = self._gate.deny(approval.id, run_id=run_id)
                except PermissionDenied:
                    # It expired while the person was deciding. The gate already
                    # recorded that denial, and the run ends the same way a "no" does.
                    denied = self._gate.approval(approval.id) or approval
                return AgentStep(text=text, call=call, approval=denied), RunStatus.DENIED
            try:
                self._gate.approve(approval.id, run_id=run_id)
            except PermissionDenied:
                # An approver may record the yes itself, so the decision is stored
                # before the run resumes; then the gate is already past `pending`.
                current = self._gate.approval(approval.id)
                if current is None or current.status is not ApprovalStatus.APPROVED:
                    raise
            result = await self._gate.execute(
                call, approval_id=approval.id, run_id=run_id, origin=origin
            )
            return AgentStep(text=text, call=call, result=result, approval=approval), None

        result = await self._execute(call, run_id=run_id, origin=origin)
        return AgentStep(text=text, call=call, result=result), None

    async def _execute(
        self, call: ToolCall, *, run_id: str, origin: Origin = Origin.TYPED
    ) -> ToolResult:
        """Run a call the gate allows, turning a refusal into a result for the model."""
        try:
            return await self._gate.execute(call, run_id=run_id, origin=origin)
        except ToolError as error:
            return ToolResult(call_id=call.id, ok=False, error=str(error))
        except PermissionDenied as error:
            return ToolResult(call_id=call.id, ok=False, error=str(error))
