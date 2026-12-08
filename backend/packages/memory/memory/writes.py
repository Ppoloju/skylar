"""Phase 10.7: who may write which memory, what is reviewed, what is untrusted.

Appendix H gives each scope a writer and a trust level, and this module is that
table as code. The person writes anywhere. An agent writes its own notes and its
task's working notes directly, `shared` only as a proposal a person has to accept,
and `user` not at all without that person's approval. A memory whose source is a
page or a document is marked `untrusted` whatever the caller says, because the
flag is a fact about where the text came from, not a choice.

Keeping the rules here rather than in the store means every write path — the API,
chat's "remember that …", an agent run — is checked by the same function, so a
second entry point cannot be the one that forgets.
"""

from __future__ import annotations

from dataclasses import dataclass

from core.errors import PermissionDenied, ValidationError
from memory.types import ACTIVE, PROPOSED, SHARED, USER, parse_scope

__all__ = [
    "AGENT_PREFIX",
    "DOCUMENT_SOURCE",
    "WEB_SOURCE",
    "MemoryWrite",
    "plan_write",
    "source_is_untrusted",
]

AGENT_PREFIX = "agent:"
TASK_PREFIX = "task:"

# The two source families whose content came from outside SKYLAR.
WEB_SOURCE = "web:"
DOCUMENT_SOURCE = "document:"

_UNTRUSTED_SOURCES = (WEB_SOURCE, DOCUMENT_SOURCE)

MAX_SOURCE = 200


def source_is_untrusted(source: str) -> bool:
    """True when the text came from a page or a document, so it is data to cite.

    Matching is on the prefix, because the rest of the source names the page or
    file: `web:https://example.test/a` and `document:notes.pdf` both count.
    """
    return source.strip().lower().startswith(_UNTRUSTED_SOURCES)


@dataclass(frozen=True, slots=True)
class MemoryWrite:
    """One write as the rules allow it: the scope, its status, its trust, its source."""

    scope: str
    status: str
    untrusted: bool
    source: str

    @property
    def needs_review(self) -> bool:
        return self.status == PROPOSED


def plan_write(
    *,
    scope: str,
    writer: str = USER,
    source: str = "",
    task_id: str = "",
    approved: bool = False,
) -> MemoryWrite:
    """Decide how a write lands, or refuse it with the reason.

    `writer` is who is asking: `user` for the person, `agent:<id>` for an agent
    run. `task_id` is the task the run holds, so a bare `task` (or `task:<id>`)
    can be matched against it. `approved` is a person's yes for a `user`-scope
    write; an agent's own path never sets it.
    """
    asking = parse_scope(writer)
    target = parse_scope(scope)
    if asking != USER and not asking.startswith(AGENT_PREFIX):
        raise ValidationError(f"a memory writer must be user or agent:<id>, not {writer!r}")

    cleaned_source = " ".join(source.split())[:MAX_SOURCE]
    if asking == USER:
        if cleaned_source.lower() == USER:
            cleaned_source = USER
    else:
        if cleaned_source.lower() == USER:
            raise ValidationError(f"{asking} may not claim the person as a memory's source")
        cleaned_source = cleaned_source or asking

    if asking == USER:
        status = PROPOSED if target == SHARED else ACTIVE
    elif target == SHARED:
        status = PROPOSED
    elif target == USER:
        if not approved:
            raise PermissionDenied(
                f"{asking}: saving to user memory needs your approval; propose it to shared "
                "instead, or save it yourself"
            )
        status = ACTIVE
    elif target == asking or target == _own_task(asking, task_id):
        status = ACTIVE
    else:
        allowed = asking if not task_id.strip() else f"{asking} and {_own_task(asking, task_id)}"
        raise PermissionDenied(f"{asking} may write to {allowed} only, not {target}")

    return MemoryWrite(
        scope=target,
        status=status,
        untrusted=source_is_untrusted(cleaned_source),
        source=cleaned_source or USER,
    )


def _own_task(asking: str, task_id: str) -> str:
    """The one task scope this run may write, or a name no scope can match."""
    name = task_id.strip()
    if not name or not asking.startswith(AGENT_PREFIX):
        return ""
    return f"{TASK_PREFIX}{name}"
