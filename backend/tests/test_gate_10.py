"""Gate 10: every Phase 10 test passes, and the three original agents run for real.

This file closes the second gate bullet. It runs one request through each of the
three agents that came before the gate — Research, Document and Notes — through
the coordinator and the app's own gate, all against one database, with a model
that reports tokens and money on every call. The runs table is then read back and
each row must hold the cost, the tokens, the turns and the tools that run used.

The third bullet gets its own test: a shared memory proposed by one agent, approved
by the person, recalled into another agent's prompt, then deleted and gone from the
shared scope that both agents read.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest
from support import prepare_database

from core.config import Settings
from core.types import Message
from core.untrusted import UntrustedText
from llm.types import Completion, Usage
from memory import ACTIVE, PROPOSED, HashingEmbedder, MemoryService
from skylar_agents.coordinator import Coordinator
from skylar_agents.registry import AgentRegistry
from skylar_api.db import Database
from tools.audit import InMemoryAuditLog
from tools.builtin import default_tools
from tools.permissions import PermissionGate
from tools.registry import ToolRegistry
from tools.workspace import Workspace

# What one scripted completion reports: enough to prove the cost reaches the run.
PROMPT_TOKENS = 90
COMPLETION_TOKENS = 10
COST_PER_CALL = 0.0012


class ScriptedProvider:
    """Answers from a script and reports tokens and money for each call."""

    name = "fake"
    model = "fake-1"

    def __init__(self, *replies: str) -> None:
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
            text=self.replies.pop(0),
            model=self.model,
            provider=self.name,
            usage=Usage(
                prompt_tokens=PROMPT_TOKENS,
                completion_tokens=COMPLETION_TOKENS,
                cost_usd=COST_PER_CALL,
            ),
        )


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


def _workspace(tmp_path: Path) -> Workspace:
    root = tmp_path / "workspace"
    root.mkdir(exist_ok=True)
    return Workspace(root)


def _catalogue(tmp_path: Path, memories: MemoryService | None = None) -> tuple[Any, Any, Any]:
    fetcher = StubFetcher()
    registry = ToolRegistry()
    registry.register_all(default_tools(_workspace(tmp_path), fetcher, memory=memories))
    return registry, fetcher, PermissionGate(registry, InMemoryAuditLog())


async def _open(settings: Settings) -> Database:
    await prepare_database(settings.db_url)
    return Database(settings.db_url)


def _coordinator(
    database: Database,
    catalogue: ToolRegistry,
    gate: PermissionGate,
    model: Any,
    *,
    memories: MemoryService | None = None,
    approver: Any = None,
) -> Coordinator:
    return Coordinator(
        AgentRegistry.load(tools=catalogue),
        store=database,
        tools=catalogue,
        gate=gate,
        llm=model,
        memory=memories,
        memory_store=memories,
        approver=approver,
    )


async def test_one_request_through_each_agent_lands_its_cost_in_the_runs_table(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    workspace = _workspace(tmp_path)
    (workspace.root / "plan.md").write_text("Launch date: 3 March.\n", encoding="utf-8")
    try:
        catalogue, fetcher, gate = _catalogue(tmp_path)
        model = ScriptedProvider(
            # Research: one page, then an answer.
            _call("open_url", url="https://example.com/caching"),
            '{"answer": "A cache keeps a copy close by."}',
            # Document: one file read, then an answer.
            _call("read_file", path="plan.md"),
            '{"answer": "The launch date is 3 March (plan.md)."}',
            # Notes: one write, then an answer.
            _call("create_file", path="notes/tuesday.md", content="Buy milk.\n"),
            '{"answer": "Wrote notes/tuesday.md."}',
        )

        async def approver(approval: Any) -> bool:
            return True

        coordinator = _coordinator(database, catalogue, gate, model, approver=approver)

        research = await coordinator.handle("Research how caching works")
        document = await coordinator.handle("Read the file plan.md and tell me the launch date")
        notes = await coordinator.handle("Write a note about the shopping")

        assert (research.route.agent, research.route.reason) == ("research", "rule")
        assert (document.route.agent, document.route.reason) == ("document", "rule")
        assert (notes.route.agent, notes.route.reason) == ("notes", "rule")
        assert fetcher.urls == ["https://example.com/caching"]
        assert (workspace.root / "notes" / "tuesday.md").read_text(encoding="utf-8") == (
            "Buy milk.\n"
        )

        runs = await database.list_runs(limit=10)
        by_agent = {run.agent: run for run in runs}
        assert set(by_agent) == {"research", "document", "notes"}
        for agent, run in by_agent.items():
            # Two completions each: the tool call and the answer. The row holds
            # exactly what the provider reported, not a guess.
            assert run.status == "completed", agent
            assert run.turns == 2, agent
            assert run.tokens_in == 2 * PROMPT_TOKENS, agent
            assert run.tokens_out == 2 * COMPLETION_TOKENS, agent
            assert run.cost_usd == pytest.approx(2 * COST_PER_CALL), agent
        assert by_agent["research"].tools == {"open_url": 1}
        assert by_agent["document"].tools == {"read_file": 1}
        assert by_agent["notes"].tools == {"create_file": 1}
    finally:
        await database.dispose()


async def test_a_shared_proposal_is_approved_and_used_then_gone_for_both_readers(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    memories = MemoryService(database, HashingEmbedder())
    workspace = _workspace(tmp_path)
    (workspace.root / "plan.md").write_text("Launch date: 3 March.\n", encoding="utf-8")
    fact = "Project Aurora ships in May."
    try:
        # One agent proposes; nothing is readable until the person reviews it.
        proposal = await memories.remember(
            fact,
            scope="shared",
            writer="agent:research",
            source="web:https://example.test/aurora",
        )
        assert proposal.status == PROPOSED
        assert await memories.search(fact, scopes=("shared",)) == []

        approved = await memories.review(proposal.id, approve=True)
        assert approved is not None and approved.status == ACTIVE

        # Another agent reads it: it is in the prompt the Document agent was given.
        catalogue, _, gate = _catalogue(tmp_path, memories)
        model = ScriptedProvider(
            _call("read_file", path="plan.md"),
            '{"answer": "plan.md says the launch is 3 March."}',
        )
        coordinator = _coordinator(database, catalogue, gate, model, memories=memories)
        request = "Read the file plan.md and check: Project Aurora ships in May."
        first = await coordinator.handle(request)

        assert (first.route.agent, first.route.reason) == ("document", "rule")
        assert fact in model.requests[0][0].content

        # The person deletes it. Neither agent's shared scope can find it again.
        assert await memories.forget(proposal.id) is True
        assert await memories.search(fact, scopes=("shared",)) == []

        second_model = ScriptedProvider(
            _call("read_file", path="plan.md"),
            '{"answer": "plan.md says the launch is 3 March."}',
        )
        second = await _coordinator(
            database, catalogue, gate, second_model, memories=memories
        ).handle(request)

        assert (second.route.agent, second.route.reason) == ("document", "rule")
        assert fact not in second_model.requests[0][0].content
    finally:
        await database.dispose()
