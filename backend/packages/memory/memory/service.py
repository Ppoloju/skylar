"""The rules of memory, independent of where it is stored.

`MemoryService` owns the decisions the plan makes explicit: which scope a write
lands in, when a write becomes a proposal, what may be read, and what is safe to
put in a prompt. Storage is a `MemoryRepository` — the API's database object
implements it — so this module has no SQL and can be tested on its own.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from typing import Any, Protocol

from memory.embed import Embedder, EmbeddingError
from memory.retrieval import fit_budget, hybrid_rank
from memory.types import ACTIVE, ARCHIVED, PROPOSED, SHARED, USER, MemoryEntry
from memory.writes import plan_write

__all__ = [
    "MemoryRepository",
    "MemoryService",
    "explicit_memory",
]

log = logging.getLogger("skylar.memory")

MAX_TEXT = 4000

# Phrases the user can say to save something on purpose. Longest first, so
# "remember that" is not read as "remember" plus a fact beginning with "that".
_REMEMBER_PREFIXES = (
    "please remember that ",
    "please remember ",
    "remember that ",
    "remember: ",
    "remember ",
)


class MemoryRepository(Protocol):
    """What the service needs from a store; the database is the only implementer."""

    async def insert_memory(
        self,
        *,
        scope: str,
        text: str,
        source: str,
        status: str,
        untrusted: bool,
        supersedes_id: str | None,
        embedding: Sequence[float],
    ) -> MemoryEntry:  # pragma: no cover
        ...

    async def list_memories(
        self,
        *,
        scope: str | None = None,
        status: str | None = None,
        contains: str | None = None,
        limit: int = 200,
    ) -> list[MemoryEntry]:  # pragma: no cover
        ...

    async def get_memory(self, memory_id: str) -> MemoryEntry | None:  # pragma: no cover
        ...

    async def update_memory(
        self,
        memory_id: str,
        *,
        text: str | None = None,
        status: str | None = None,
        embedding: Sequence[float] | None = None,
    ) -> MemoryEntry | None:  # pragma: no cover
        ...

    async def delete_memory(self, memory_id: str) -> bool:  # pragma: no cover
        ...

    async def memory_vectors(
        self, *, scopes: Sequence[str], status: str = ACTIVE
    ) -> list[tuple[MemoryEntry, list[float]]]:  # pragma: no cover
        ...


class MemoryService:
    """Scoped memory with the plan's write and read rules applied."""

    def __init__(self, repository: MemoryRepository, embedder: Embedder) -> None:
        self.repository = repository
        self.embedder = embedder

    async def _embed(self, text: str) -> list[float]:
        """The vector, or empty when the model is down: a memory still gets saved."""
        try:
            vectors = await self.embedder.embed([text])
        except EmbeddingError as error:
            log.warning("saved a memory without an embedding: %s", error)
            return []
        return vectors[0] if vectors else []

    async def remember(
        self,
        text: str,
        *,
        scope: str = USER,
        source: str = "",
        writer: str = USER,
        task_id: str = "",
        approved: bool = False,
        untrusted: bool = False,
        supersedes_id: str | None = None,
    ) -> MemoryEntry:
        """Save a fact under the Phase 10.7 rules.

        A write to `shared` becomes a proposal, never active (ADR-007), and an
        agent writes its own notes and its task's notes only. A write to `user`
        by an agent needs the person's approval; `approved` is that answer, and no
        agent-facing path sets it. A `web:` or `document:` source is always
        stored `untrusted`, because that is where the text came from.
        """
        cleaned = " ".join(text.split()).strip()
        if not cleaned:
            raise ValueError("a memory needs some text")
        if len(cleaned) > MAX_TEXT:
            raise ValueError(f"a memory must be at most {MAX_TEXT} characters")
        plan = plan_write(
            scope=scope,
            writer=writer,
            source=source,
            task_id=task_id,
            approved=approved,
        )
        embedding = await self._embed(cleaned)
        return await self.repository.insert_memory(
            scope=plan.scope,
            text=cleaned,
            source=plan.source[:200],
            status=plan.status,
            untrusted=untrusted or plan.untrusted,
            supersedes_id=supersedes_id,
            embedding=embedding,
        )

    async def search(
        self,
        query: str,
        *,
        scopes: Sequence[str] = (USER, SHARED),
        limit: int = 20,
        min_score: float = 0.1,
        status: str = ACTIVE,
    ) -> list[MemoryEntry]:
        """Semantic search inside the scopes the reader is allowed to see."""
        cleaned = query.strip()
        if not cleaned or not scopes:
            return []
        candidates = await self.repository.memory_vectors(scopes=scopes, status=status)
        if not candidates:
            return []
        try:
            vectors = await self.embedder.embed([cleaned])
        except EmbeddingError as error:
            # Words still work when the embedding model is down; only the dense
            # half of the hybrid ranking is lost, not retrieval itself.
            log.warning("memory search is using words only: %s", error)
            vectors = []
        vector = vectors[0] if vectors else []
        return hybrid_rank(candidates, cleaned, vector, min_score=min_score, limit=limit)

    async def recall(
        self,
        query: str,
        *,
        scopes: Sequence[str] = (USER, SHARED),
        token_budget: int = 600,
        limit: int = 6,
        min_score: float = 0.15,
    ) -> list[MemoryEntry]:
        """The memories that will go in the prompt, already inside the budget."""
        hits = await self.search(
            query, scopes=scopes, limit=limit, min_score=min_score, status=ACTIVE
        )
        return fit_budget(hits, token_budget)

    async def edit(self, memory_id: str, text: str) -> MemoryEntry | None:
        """Change the text and re-embed it, so search follows the edit."""
        cleaned = " ".join(text.split()).strip()
        if not cleaned:
            raise ValueError("a memory needs some text")
        if len(cleaned) > MAX_TEXT:
            raise ValueError(f"a memory must be at most {MAX_TEXT} characters")
        return await self.repository.update_memory(
            memory_id, text=cleaned, embedding=await self._embed(cleaned)
        )

    async def forget(self, memory_id: str) -> bool:
        """Delete an entry and its embedding; retrieval can no longer find it."""
        return await self.repository.delete_memory(memory_id)

    async def proposals(self, *, limit: int = 50) -> list[MemoryEntry]:
        """The entries waiting in the review queue, newest first.

        This is what the Memory Keeper lists: a proposal is a memory some writer
        (the person or an agent) put forward, and only a review makes a shared
        one readable by every agent.
        """
        return await self.repository.list_memories(status=PROPOSED, limit=limit)

    async def review(self, memory_id: str, *, approve: bool) -> MemoryEntry | None:
        """Accept a proposed entry, or archive it. Only proposals can be reviewed.

        This is the one way a proposed `shared` fact (or an agent's proposed
        `user` fact) becomes readable by every agent.
        """
        entry = await self.repository.get_memory(memory_id)
        if entry is None or entry.status != PROPOSED:
            return None
        return await self.repository.update_memory(
            memory_id, status=ACTIVE if approve else ARCHIVED
        )

    async def export(self) -> dict[str, Any]:
        """Everything, as JSON the user can keep, in a stable order."""
        entries = await self.repository.list_memories(limit=10_000)
        return {
            "version": 1,
            "count": len(entries),
            "memories": [entry.to_dict() for entry in entries],
        }


def explicit_memory(message: str) -> str | None:
    """The fact in "remember that …", or None when the user did not ask.

    Only a message that opens with the phrase counts, so "do you remember when
    we talked about X?" stays a question instead of silently saving a fact.
    """
    text = message.strip()
    lowered = text.lower()
    for prefix in _REMEMBER_PREFIXES:
        if lowered.startswith(prefix):
            fact = text[len(prefix) :].strip().rstrip(".").strip()
            if not fact or fact.lower() in {"that", "this", "it"}:
                return None
            return fact[:MAX_TEXT]
    return None
