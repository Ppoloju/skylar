"""Phase 10.9: the coordinator — a request becomes one task for one agent.

The coordinator is SKYLAR's own routing, not an agent (Appendix B is explicit: it
sits in `skylar_agents` beside the registry and the runner, and has no file, tools
or memory of its own). It does three things, in this order, and writes each one
down: it puts the request on the task board, chooses one loaded agent, and starts
that agent's run under the machine's limits. What comes back is the answer plus
the pages and files the run actually opened.

Routing runs in two passes. `RULES` is a short ordered table of the words that
name one agent's job — a request that says "memory proposals" is the Memory
Keeper, "verify" or "citation" is the Verifier, "search" or "latest" is
Research, "write" or "save" is Notes, "file" or "workspace" is Document —
which places most requests without spending a token. When no rule fits, `Router`
asks the model, giving it only the loaded agents' names, roles and descriptions,
and the answer must name exactly one of them: a model cannot route to an agent
that does not exist.

Delegation stays flat. A task sits at depth one, and a task put under it at depth
two; nothing may be put under that, so a request can be traced from what a person
asked to the work it caused. A task created by an agent is checked against that
agent's own `can_delegate_to`, the same rule the board's API applies (10.4), so a
route cannot hand work to an agent the creator was never allowed to use.

The run is opened and finished here, because the coordinator is the only thing
that may start one: a `running` row before the agent is asked, and one final
status after — `completed` with the answer, `budget_stopped` with the limit's own
line, or `stopped` with the reason it did not answer. The task holds the same
result, so the board and the run record agree.
"""

from __future__ import annotations

import asyncio
import re
from collections.abc import Mapping, Sequence
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass
from typing import Any, Literal, Protocol
from uuid import uuid4

from core.errors import ValidationError
from core.prompts import load_prompt
from core.types import Message
from skylar_agents.budgets import (
    BudgetStop,
    ConcurrencyLimiter,
    DailyBudget,
    DailyUsage,
    RunBudget,
    day_key,
)
from skylar_agents.loop import (
    AgentRun,
    AgentStep,
    Approver,
    Completer,
    RunStatus,
    parse_reply,
)
from skylar_agents.registry import AgentRegistry
from skylar_agents.runner import AgentRunner, MemoryReader, MemoryStore
from skylar_agents.runs import BUDGET_STOPPED, COMPLETED, FAILED, STOPPED, Run
from skylar_agents.tasks import MAX_DEPTH, Task, check_assignment, check_creator
from tools.permissions import PermissionGate
from tools.registry import ToolRegistry
from tools.types import Origin

__all__ = [
    "RULES",
    "Coordinator",
    "CoordinatorResult",
    "CoordinatorStore",
    "Route",
    "RouteRule",
    "Router",
    "Source",
    "sources_from",
]

# A routing answer is one name; more than 24 tokens means it is explaining itself.
MAX_ROUTE_TOKENS = 24


@dataclass(frozen=True, slots=True)
class RouteRule:
    """One simple rule: a request that says these words needs this agent's job."""

    agent: str
    keywords: tuple[str, ...]


# Ordered, first match wins: a review verb beats the "source" in "review the
# shared memory", a checking verb beats the "file" in "verify this file", a
# research verb beats the "notes" in "research and save notes", a write verb
# beats the "file" in "write this to a file", and Document takes what is left.
# A request none of them place goes to the model.
RULES: tuple[RouteRule, ...] = (
    RouteRule(
        agent="memory-keeper",
        keywords=(
            "memory proposals",
            "memory proposal",
            "proposed memories",
            "proposed memory",
            "review the proposals",
            "shared memory",
            "approve the proposal",
            "reject the proposal",
        ),
    ),
    RouteRule(
        agent="verifier",
        keywords=(
            "verification",
            "verify",
            "fact-check",
            "fact check",
            "citations",
            "citation",
        ),
    ),
    RouteRule(
        agent="research",
        keywords=(
            "search",
            "web",
            "page",
            "pages",
            "source",
            "sources",
            "research",
            "latest",
            "news",
            "look up",
            "find out",
        ),
    ),
    RouteRule(
        agent="notes",
        keywords=("write", "save", "create a file", "draft", "note", "notes", "summary"),
    ),
    RouteRule(
        agent="document",
        keywords=("file", "files", "folder", "workspace", "document", "documents", "pdf", "read"),
    ),
)

# Which tools produce something an answer can be checked against, and under which
# argument. Only a call that ran and succeeded contributes a source.
_SOURCE_ARGUMENTS: dict[str, tuple[str, str]] = {
    "open_url": ("page", "url"),
    "read_file": ("file", "path"),
}


@dataclass(frozen=True, slots=True)
class Route:
    """The agent one request went to, and how it was chosen."""

    agent: str
    reason: Literal["explicit", "rule", "model"]
    why: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {"agent": self.agent, "reason": self.reason, "why": self.why}


@dataclass(frozen=True, slots=True)
class Source:
    """One page or file the run opened: what its answer may be checked against."""

    kind: str
    ref: str

    def to_dict(self) -> dict[str, Any]:
        return {"kind": self.kind, "ref": self.ref}


def sources_from(steps: Sequence[AgentStep]) -> tuple[Source, ...]:
    """The pages and files a run opened, once each, in the order it opened them."""
    found: list[Source] = []
    seen: set[tuple[str, str]] = set()
    for step in steps:
        if step.call is None or step.result is None or not step.result.ok:
            continue
        kind_and_argument = _SOURCE_ARGUMENTS.get(step.call.tool)
        if kind_and_argument is None:
            continue
        kind, argument = kind_and_argument
        ref = str(step.call.arguments.get(argument) or "").strip()
        if not ref or (kind, ref) in seen:
            continue
        seen.add((kind, ref))
        found.append(Source(kind=kind, ref=ref))
    return tuple(found)


class BoardStore(Protocol):
    """What the coordinator needs from the task board to write one task down."""

    async def create_task(
        self,
        *,
        title: str,
        assigned_agent: str,
        created_by: str,
        description: str = "",
        parent_task: str | None = None,
    ) -> Task: ...

    async def get_task(self, task_id: str) -> Task | None: ...

    async def checkout_task(self, task_id: str, run_id: str) -> Task | None: ...

    async def finish_task(
        self,
        task_id: str,
        *,
        run_id: str,
        status: str,
        result_summary: str = "",
        expected_version: int,
    ) -> Task | None: ...


class RunStore(Protocol):
    """What the coordinator needs from the runs table, and today's usage."""

    async def create_run(
        self, *, agent: str, task_id: str | None = None, run_id: str = ""
    ) -> Run: ...

    async def finish_run(
        self,
        run_id: str,
        *,
        status: str,
        steps: int = 0,
        turns: int = 0,
        tokens_in: int = 0,
        tokens_out: int = 0,
        cost_usd: float = 0.0,
        ttft_ms: int = 0,
        tools: Mapping[str, int] | None = None,
        memory_read: Sequence[str] = (),
        memory_written: Sequence[str] = (),
        errors: Sequence[str] = (),
    ) -> Run | None: ...

    async def usage_on(self, day: str) -> DailyUsage: ...


class CoordinatorStore(BoardStore, RunStore, Protocol):
    """Both stores in one: the app passes its `Database`, tests may pass the same."""


def _mentions(text: str, phrase: str) -> bool:
    """Whether this word or phrase appears as a whole word in the text."""
    pattern = rf"(?<!\w){re.escape(phrase)}(?!\w)"
    return re.search(pattern, text, flags=re.IGNORECASE) is not None


class Router:
    """Choose one loaded agent: the rules first, the model only when they miss."""

    def __init__(
        self,
        agents: AgentRegistry,
        *,
        llm: Completer | None = None,
        rules: Sequence[RouteRule] = RULES,
    ) -> None:
        self._agents = agents
        self._llm = llm
        self._rules = tuple(rules)

    def by_rule(self, text: str) -> Route | None:
        """The first rule that places this request, or None when none does."""
        for rule in self._rules:
            if rule.agent not in self._agents:
                continue
            for keyword in rule.keywords:
                if _mentions(text, keyword):
                    return Route(agent=rule.agent, reason="rule", why=keyword)
        return None

    async def choose(self, text: str, *, agent: str | None = None) -> Route:
        """The one agent for this request: named by the caller, a rule, or the model."""
        requested = (agent or "").strip()
        if requested:
            if requested not in self._agents:
                listed = ", ".join(self._agents.names()) or "none"
                raise ValidationError(f"unknown agent {requested!r}; loaded: {listed}")
            return Route(agent=requested, reason="explicit", why="asked for by name")
        rule = self.by_rule(text)
        if rule is not None:
            return rule
        return await self._ask(text)

    async def _ask(self, text: str) -> Route:
        """Let the model choose between the agents that were actually loaded."""
        if self._llm is None:
            raise ValidationError(
                "no simple rule places this request and no model is available to choose "
                "an agent; name one with `agent`"
            )
        completion = await self._llm.complete(
            [
                Message(role="system", content=self._routing_prompt()),
                Message(role="user", content=text),
            ],
            temperature=0.0,
            max_tokens=MAX_ROUTE_TOKENS,
        )
        answer = parse_reply(completion.text).answer
        named = [name for name in self._agents.names() if _mentions(answer, name)]
        if len(named) == 1:
            return Route(agent=named[0], reason="model", why=answer.strip()[:80])
        listed = ", ".join(self._agents.names()) or "none"
        raise ValidationError(
            f"the router's answer {answer.strip()!r} names {len(named)} loaded agents; "
            f"name exactly one of: {listed}"
        )

    def _routing_prompt(self) -> str:
        """The versioned prompt, then the agents it may choose between."""
        lines = [load_prompt("coordinator-route", 1), "", "Loaded agents:"]
        for name in self._agents.names():
            spec = self._agents.get(name).spec
            lines.append(f"- {name} ({spec.role}): {spec.description}")
        return "\n".join(lines)


@dataclass(frozen=True, slots=True)
class CoordinatorResult:
    """One routed request: the task it made, the run that did it, and its sources."""

    task: Task
    route: Route
    answer: str
    run: Run | None = None
    sources: tuple[Source, ...] = ()
    stop: BudgetStop | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "task": self.task.to_dict(),
            "run": self.run.to_dict() if self.run is not None else None,
            "route": self.route.to_dict(),
            "answer": self.answer,
            "sources": [source.to_dict() for source in self.sources],
            "stop": self.stop.to_dict() if self.stop is not None else None,
        }


def _stop_line(loop_run: AgentRun) -> str:
    """The sentence a run that did not answer leaves in its place."""
    if loop_run.status is RunStatus.BUDGET_STOPPED:
        if loop_run.budget is None:
            return "A budget stopped the run."
        return f"{loop_run.budget.message}."
    if loop_run.status is RunStatus.NEEDS_APPROVAL:
        approval = loop_run.approval
        if approval is not None:
            return f"The tool call {approval.tool!r} is waiting for approval ({approval.id})."
        return "The run is waiting for approval and did not finish."
    if loop_run.status is RunStatus.STOPPED:
        return "The run was stopped before it answered."
    if loop_run.status is RunStatus.DENIED:
        return "A tool call was denied, so nothing ran."
    return "The run stopped at its step limit without an answer."


def _answer(loop_run: AgentRun) -> str:
    """The model's words, or the honest line a stopped run leaves instead."""
    if loop_run.answer:
        return loop_run.answer
    if loop_run.status is RunStatus.ANSWERED:
        return "(the agent gave no answer)"
    return _stop_line(loop_run)


def _outcome(loop_run: AgentRun, answer: str) -> tuple[str, str, str, list[str]]:
    """The run's ending, the task's ending, its summary, and the errors to keep."""
    if loop_run.status is RunStatus.ANSWERED:
        return COMPLETED, "done", answer, []
    if loop_run.status is RunStatus.BUDGET_STOPPED:
        message = loop_run.budget.message if loop_run.budget is not None else _stop_line(loop_run)
        summary = f"{loop_run.answer}\n\n{message}" if loop_run.answer else message
        return BUDGET_STOPPED, STOPPED, summary, [message]
    return STOPPED, STOPPED, answer, [_stop_line(loop_run)]


def _tools_used(steps: Sequence[AgentStep]) -> dict[str, int]:
    """Tool name to call count, in the order the tools were first used."""
    counts: dict[str, int] = {}
    for step in steps:
        if step.call is None:
            continue
        counts[step.call.tool] = counts.get(step.call.tool, 0) + 1
    return counts


def _title(given: str, text: str) -> str:
    """The title a person gave, or the request's first few words."""
    title = " ".join(given.split())
    return title[:200] if title else text[:80].rstrip()


def _summary(text: str, limit: int = 500) -> str:
    """One line for the board; the run keeps the full answer in its own record."""
    clean = " ".join(text.split())
    return clean if len(clean) <= limit else f"{clean[: limit - 1]}…"


class Coordinator:
    """One request: a task on the board, one agent's run, and the result with sources."""

    def __init__(
        self,
        agents: AgentRegistry,
        *,
        store: CoordinatorStore,
        tools: ToolRegistry,
        gate: PermissionGate,
        llm: Completer,
        memory: MemoryReader | None = None,
        memory_store: MemoryStore | None = None,
        limiter: ConcurrencyLimiter | None = None,
        daily: DailyBudget | None = None,
        approver: Approver | None = None,
        router: Router | None = None,
    ) -> None:
        self.agents = agents
        self.router = router or Router(agents, llm=llm)
        self._store = store
        self._tools = tools
        self._gate = gate
        self._llm = llm
        self._memory = memory
        self._memory_store = memory_store
        self._limiter = limiter
        self._daily = daily
        self._approver = approver

    async def handle(
        self,
        request: str,
        *,
        agent: str | None = None,
        created_by: str = "coordinator",
        parent_task: str | None = None,
        title: str = "",
        run_id: str = "",
        approver: Approver | None = None,
        stop: asyncio.Event | None = None,
        origin: Origin = Origin.TYPED,
    ) -> CoordinatorResult:
        """Put one request on the board, route it, run it, and keep the record.

        `agent` is for a caller that already knows who should do the work; the
        rules and the model are skipped. `created_by` is `coordinator` for a
        person's request and an agent's name when it is passing work down, which
        is also what limits the route to that agent's `can_delegate_to`.

        `run_id` lets a caller reserve the id before the run starts, which is what
        gives the page's Stop button something to name; `approver` and `stop` are
        this request's own answer channel and Stop flag, so one held run cannot
        answer another (Phase 10.11).
        """
        text = " ".join(request.split())
        if not text:
            raise ValidationError("the coordinator needs a request to work on")
        check_creator(created_by, self.agents)
        parent = await self._parent(parent_task)
        route = await self.router.choose(text, agent=agent)
        check_assignment(route.agent, created_by, self.agents)

        definition = self.agents.get(route.agent)
        # A caller may reserve the run id so it can be stopped while it runs.
        chosen_run_id = run_id.strip() or uuid4().hex
        # The slot is taken before the task is written, so a full machine refuses
        # the request instead of leaving a task nothing will pick up.
        slot: AbstractContextManager[None] = nullcontext()
        if self._limiter is not None:
            slot = self._limiter.hold(chosen_run_id)
        with slot:
            task = await self._store.create_task(
                title=_title(title, text),
                description=text,
                assigned_agent=route.agent,
                created_by=created_by,
                parent_task=parent.id if parent is not None else None,
            )
            # Read before the run row exists, so the run does not count itself
            # against the day's run limit.
            usage = await self._store.usage_on(day_key())
            run = await self._store.create_run(
                agent=route.agent, task_id=task.id, run_id=chosen_run_id
            )
            held = await self._store.checkout_task(task.id, run.id)
            if held is None:
                message = f"task {task.id} was already held, so run {run.id} could not take it"
                await self._store.finish_run(run.id, status=FAILED, errors=[message])
                raise ValidationError(message)
            budget = RunBudget(definition.spec.limits, daily=self._daily, used_today=usage)
            runner = AgentRunner(
                definition,
                tools=self._tools,
                gate=self._gate,
                llm=self._llm,
                memory=self._memory,
                store=self._memory_store,
                task_id=task.id,
                approver=approver or self._approver,
                budget=budget,
            )
            loop_run = await runner.run(text, run_id=run.id, stop=stop, origin=origin)
            return await self._record(held, run, route, loop_run, budget)

    async def _parent(self, parent_task: str | None) -> Task | None:
        """The task this one sits under, and why it may not sit there."""
        asked = (parent_task or "").strip()
        if not asked:
            return None
        parent = await self._store.get_task(asked)
        if parent is None:
            raise ValidationError(f"no task {asked!r} to put this work under")
        depth = 2 if parent.parent_task else 1
        if depth + 1 > MAX_DEPTH:
            raise ValidationError(
                f"subtasks stop at {MAX_DEPTH} levels; task {parent.id} is already that deep"
            )
        return parent

    async def _record(
        self,
        held: Task,
        run: Run,
        route: Route,
        loop_run: AgentRun,
        budget: RunBudget,
    ) -> CoordinatorResult:
        """Write the outcome on the run and the task, then hand back the result."""
        answer = _answer(loop_run)
        status, task_status, summary, errors = _outcome(loop_run, answer)
        finished = await self._store.finish_run(
            run.id,
            status=status,
            steps=len(loop_run.steps),
            turns=loop_run.turns,
            tokens_in=budget.tokens_in,
            tokens_out=budget.tokens_out,
            cost_usd=budget.cost_usd,
            tools=_tools_used(loop_run.steps),
            errors=errors,
        )
        done = await self._store.finish_task(
            held.id,
            run_id=run.id,
            status=task_status,
            result_summary=_summary(summary),
            expected_version=held.status_version,
        )
        return CoordinatorResult(
            task=done or held,
            run=finished or run,
            route=route,
            answer=answer,
            sources=sources_from(loop_run.steps),
            stop=loop_run.budget,
        )
