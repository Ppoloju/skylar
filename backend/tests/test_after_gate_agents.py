"""Phase 10.13: the Memory Keeper and the Verifier, proven through the coordinator.

The Memory Keeper lists the proposal queue, approves the one proposal that cites a
page and rejects the one that does not. The Verifier opens the page a claim cites
and reports whether that page supports it. Both go through the coordinator, so the
task, the run record, the audit log and the sources are the app's own.

The keeper has one rule the tests pin: it may approve only a proposal whose source
is a page or a document. A proposal with no such source is the person's own memory,
so an approval attempt fails, the entry stays `proposed`, and the model is told why.
"""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from support import ScriptedModel, prepare_database

from core.config import Settings
from core.types import Message
from core.untrusted import UntrustedText
from llm.types import Completion
from memory import ACTIVE, ARCHIVED, PROPOSED, HashingEmbedder, MemoryService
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


_FENCE = re.compile(r'<untrusted source="[^"]*">(.*?)</untrusted>', re.S)


def _fenced(text: str) -> str:
    """Only the quoted source text, so a claim in the question cannot be mistaken for one."""
    return "\n".join(_FENCE.findall(text))


class PageCheckingModel:
    """A model whose verdict follows the page the coordinator handed it.

    The first turn asks for the cited page, as the Verifier's prompt says. After
    that it looks only inside the untrusted fence: a claim that is not there gets
    the "not in the source" verdict, which is what a model that checked would say.
    """

    model = "scripted-1"

    def __init__(self, claim: str, url: str) -> None:
        self.claim = claim
        self.url = url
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
        if len(self.requests) == 1:
            return Completion(
                text=_call("open_url", url=self.url), model=self.model, provider="scripted"
            )
        if self.claim in _fenced(messages[-1].content):
            answer = f"Supported by {self.url}: {self.claim}"
        else:
            answer = f'Not in the source: {self.url} does not contain "{self.claim}".'
        return Completion(
            text=json.dumps({"answer": answer}), model=self.model, provider="scripted"
        )


def _catalogue(
    tmp_path: Path, memories: MemoryService | None = None
) -> tuple[ToolRegistry, StubFetcher, PermissionGate]:
    """The shipped tools with a real memory service, the app's gate, and the fetcher."""
    fetcher = StubFetcher()
    registry = ToolRegistry()
    registry.register_all(
        default_tools(Workspace(tmp_path / "workspace"), fetcher, memory=memories)
    )
    return registry, fetcher, PermissionGate(registry, InMemoryAuditLog())


async def _open(settings: Settings) -> Database:
    await prepare_database(settings.db_url)
    return Database(settings.db_url)


def _coordinator(
    database: Database,
    catalogue: ToolRegistry,
    gate: PermissionGate,
    model: ScriptedModel,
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


async def test_the_memory_keeper_lists_then_reviews_each_proposal(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    memories = MemoryService(database, HashingEmbedder())
    try:
        cited = await memories.remember(
            "A cache keeps a copy close by.",
            scope="shared",
            writer="user",
            source="web:https://example.com/caching",
        )
        uncited = await memories.remember(
            "The team likes tea in the morning.", scope="shared", writer="user"
        )
        assert cited.status == PROPOSED and uncited.status == PROPOSED

        catalogue, _, gate = _catalogue(tmp_path, memories)
        model = ScriptedModel(
            _call("list_proposals"),
            _call("review_memory", memory_id=cited.id, approve=True),
            _call("review_memory", memory_id=uncited.id, approve=False),
            '{"answer": "Approved the cited proposal and rejected the other."}',
        )
        approvals: list[str] = []

        async def approver(approval: Any) -> bool:
            # A review writes, so the default policy asks; listing only reads.
            approvals.append(approval.tool)
            return True

        coordinator = _coordinator(
            database, catalogue, gate, model, memories=memories, approver=approver
        )

        result = await coordinator.handle("Review the memory proposals and decide each one")

        assert (result.route.agent, result.route.reason) == ("memory-keeper", "rule")
        assert result.answer == "Approved the cited proposal and rejected the other."
        assert result.run is not None
        assert result.run.tools == {"list_proposals": 1, "review_memory": 2}
        assert result.task.status == "done"
        # Only the two reviews needed a person; the listing ran without one.
        assert approvals == ["review_memory", "review_memory"]

        approved = await memories.repository.get_memory(cited.id)
        rejected = await memories.repository.get_memory(uncited.id)
        assert approved is not None and approved.status == ACTIVE
        assert rejected is not None and rejected.status == ARCHIVED
        assert await memories.proposals() == []

        # The quoted page arrived as the citable proposal, so the model could choose.
        listing = model.requests[1][-1].content
        assert cited.id in listing and uncited.id in listing
        assert "cited" in listing and "no page or document" in listing
        assert gate.audit.states("review_memory") == (
            AuditState.SUGGESTED,
            AuditState.APPROVED,
            AuditState.ATTEMPTED,
            AuditState.COMPLETED,
            AuditState.SUGGESTED,
            AuditState.APPROVED,
            AuditState.ATTEMPTED,
            AuditState.COMPLETED,
        )
    finally:
        await database.dispose()


async def test_the_memory_keeper_cannot_approve_a_proposal_with_no_source(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    memories = MemoryService(database, HashingEmbedder())
    try:
        uncited = await memories.remember(
            "The team likes tea in the morning.", scope="shared", writer="user"
        )
        catalogue, _, gate = _catalogue(tmp_path, memories)
        model = ScriptedModel(
            _call("review_memory", memory_id=uncited.id, approve=True),
            '{"answer": "I left it for you: it cites no page or document."}',
        )

        async def approver(approval: Any) -> bool:
            return True

        coordinator = _coordinator(
            database, catalogue, gate, model, memories=memories, approver=approver
        )

        result = await coordinator.handle("Approve the proposal that is waiting")

        assert (result.route.agent, result.route.reason) == ("memory-keeper", "rule")
        # The failure is told to the model, and the run still answers.
        assert "person has to approve it" in model.requests[-1][-1].content
        assert result.answer == "I left it for you: it cites no page or document."
        kept = await memories.repository.get_memory(uncited.id)
        assert kept is not None and kept.status == PROPOSED
        assert [entry.id for entry in await memories.proposals()] == [uncited.id]
        assert gate.audit.states("review_memory") == (
            AuditState.SUGGESTED,
            AuditState.APPROVED,
            AuditState.ATTEMPTED,
            AuditState.FAILED,
        )
    finally:
        await database.dispose()


async def test_the_verifier_checks_a_claim_against_the_page_it_cites(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    try:
        catalogue, fetcher, gate = _catalogue(tmp_path)
        model = ScriptedModel(
            _call("open_url", url="https://example.com/caching"),
            '{"answer": "Supported by https://example.com/caching: a cache keeps a '
            'copy of a page close by."}',
        )
        approvals: list[str] = []

        async def approver(approval: Any) -> bool:
            approvals.append(approval.tool)
            return True

        coordinator = _coordinator(database, catalogue, gate, model, approver=approver)

        result = await coordinator.handle(
            "Verify this claim: a cache keeps a copy close by (https://example.com/caching)"
        )

        assert (result.route.agent, result.route.reason) == ("verifier", "rule")
        assert approvals == ["open_url"]
        assert fetcher.urls == ["https://example.com/caching"]
        assert result.answer.startswith("Supported by https://example.com/caching")
        assert result.sources == (Source(kind="page", ref="https://example.com/caching"),)
        assert result.run is not None and result.run.tools == {"open_url": 1}
        assert result.task.status == "done"
        # The page reached the checker inside one untrusted fence, as data.
        last = model.requests[-1][-1].content
        assert '<untrusted source="https://example.com/caching">' in last
        assert "A cache keeps a copy of a page close by." in last
    finally:
        await database.dispose()


async def test_the_verifier_reports_a_claim_the_page_does_not_make(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    database = await _open(settings)
    claim = "A cache stores every request forever."
    url = "https://example.com/caching"
    try:
        catalogue, fetcher, gate = _catalogue(tmp_path)
        model = PageCheckingModel(claim, url)

        async def approver(approval: Any) -> bool:
            return True

        coordinator = _coordinator(database, catalogue, gate, model, approver=approver)

        result = await coordinator.handle(f"Verify this claim: {claim} ({url})")

        assert (result.route.agent, result.route.reason) == ("verifier", "rule")
        assert fetcher.urls == [url]
        # The page was read, and the verdict follows what it says.
        fenced = _fenced(model.requests[-1][-1].content)
        assert "A cache keeps a copy of a page close by." in fenced
        assert claim not in fenced
        assert result.answer.startswith("Not in the source")
        assert result.sources == (Source(kind="page", ref=url),)
        assert result.run is not None and result.run.tools == {"open_url": 1}
        assert result.task.status == "done"
        assert gate.audit.states("open_url")[-1] is AuditState.COMPLETED
    finally:
        await database.dispose()
