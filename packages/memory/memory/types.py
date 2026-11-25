"""What a memory is, and which scopes may exist.

Phase 7's first rule is that every memory belongs to exactly one scope, and the
scope decides who may read and write it (`idea/07-agents-and-shared-memory.md`):

- `user`    facts and preferences about the person, the highest trust.
- `shared`  knowledge every agent may use; written as a proposal, then reviewed.
- `agent:<id>` one agent's private notes.
- `task:<id>` working notes for one task, which expire with it.

Parsing is deliberately strict. A typo such as `agents:research` is refused at
the boundary instead of creating a scope nothing will ever read.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

__all__ = [
    "ACTIVE",
    "ARCHIVED",
    "PROPOSED",
    "MemoryEntry",
    "parse_scope",
]

# The three states an entry can be in. `proposed` is the review queue for shared
# memory; `archived` keeps a rejected or replaced entry instead of deleting it.
PROPOSED = "proposed"
ACTIVE = "active"
ARCHIVED = "archived"

STATUSES = (PROPOSED, ACTIVE, ARCHIVED)

USER = "user"
SHARED = "shared"

_PREFIXES = ("agent:", "task:")


def parse_scope(raw: str) -> str:
    """Return the canonical scope, or raise `ValueError` naming what was wrong.

    `agent:` and `task:` need a name made of letters, digits, dots, dashes or
    underscores, so a scope can never smuggle in SQL, a path or a space.
    """
    value = raw.strip()
    if value in (USER, SHARED):
        return value
    for prefix in _PREFIXES:
        if value.startswith(prefix):
            name = value[len(prefix) :].strip()
            if not name or len(name) > 48:
                raise ValueError(f"{prefix} needs a name of 1 to 48 characters")
            if not all(character.isalnum() or character in "._-" for character in name):
                raise ValueError(f"{prefix} names may use letters, digits, '.', '_' and '-' only")
            return f"{prefix}{name}"
    raise ValueError("scope must be user, shared, agent:<id> or task:<id>")


@dataclass(frozen=True)
class MemoryEntry:
    """One stored memory.

    `score` is only filled in by retrieval; a freshly saved entry has none. The
    embedding itself never leaves the store, so it is not a field here.
    """

    id: str
    scope: str
    text: str
    source: str = "user"
    status: str = ACTIVE
    untrusted: bool = False
    supersedes_id: str | None = None
    created_at: datetime | None = None
    expires_at: datetime | None = None
    score: float | None = None

    def to_dict(self) -> dict[str, Any]:
        """The JSON shape the API returns. The embedding is never included."""
        return {
            "id": self.id,
            "scope": self.scope,
            "text": self.text,
            "source": self.source,
            "status": self.status,
            "untrusted": self.untrusted,
            "supersedes_id": self.supersedes_id,
            "created_at": self.created_at.isoformat() if self.created_at else "",
            "expires_at": self.expires_at.isoformat() if self.expires_at else "",
            "score": None if self.score is None else round(self.score, 4),
        }
