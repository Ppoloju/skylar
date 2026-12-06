"""Phase 9.4: a pending approval as a record, and as a request waiting for a person.

The gate decides and stores; this module carries that decision between the run
that is waiting and the page that answers. `ApprovalDesk.ask` is the loop's
approver: it waits until someone clicks Approve or Deny, or until the approval's
own lifetime runs out. On expiry the gate records the denial itself, so an
ignored request and a refused one end the run the same way.

`DBAuditLog` keeps the gate's synchronous log and writes it to `audit_events`
after a request, so the Activity view shows the decisions this panel made. The
gate cannot await a database write, so the events queue here and are flushed by
the endpoint that knows when the request is over. `ApprovalDesk.answer` flushes
the decision before it releases the waiting run, so the log can never show a
tool running before the person's `approved` row was written.
"""

from __future__ import annotations

import asyncio
import contextlib
from collections.abc import Awaitable, Callable

from core.errors import PermissionDenied, ValidationError
from core.types import utc_now
from skylar_api.db import Database
from tools.audit import AuditEvent
from tools.permissions import Approval, PermissionGate
from tools.types import AuditState

__all__ = ["ApprovalDesk", "DBAuditLog"]


class DBAuditLog:
    """The gate's log, queued here and written to the stored table on demand."""

    def __init__(self, db: Database) -> None:
        self._db = db
        self._queued: list[AuditEvent] = []

    def record(
        self,
        *,
        tool: str,
        state: AuditState,
        run_id: str = "",
        inputs_summary: str = "",
        decided_by: str = "",
    ) -> AuditEvent:
        """Keep one event; nothing reaches the database until `flush()`."""
        event = AuditEvent(
            tool=tool,
            state=state,
            run_id=run_id,
            inputs_summary=inputs_summary,
            decided_by=decided_by,
        )
        self._queued.append(event)
        return event

    @property
    def events(self) -> tuple[AuditEvent, ...]:
        """Everything not yet flushed, oldest first."""
        return tuple(self._queued)

    async def flush(self) -> int:
        """Write the queue once and empty it; returns how many events were written."""
        queued, self._queued = self._queued, []
        for event in queued:
            await self._db.add_audit_event(
                tool=event.tool,
                state=event.state.value,
                run_id=event.run_id,
                inputs_summary=event.inputs_summary,
                decided_by=event.decided_by,
            )
        return len(queued)


class ApprovalDesk:
    """The bridge between a run waiting on `ask` and the endpoints a person calls."""

    def __init__(self, gate: PermissionGate) -> None:
        self._gate = gate
        # One future per waiting run, with the loop that owns it: the decision
        # arrives on a different request, which may run on its own loop (the test
        # client does), so the future is resolved in the waiting loop's thread.
        self._waiting: dict[str, tuple[asyncio.AbstractEventLoop, asyncio.Future[bool]]] = {}

    @property
    def gate(self) -> PermissionGate:
        return self._gate

    def pending(self) -> tuple[Approval, ...]:
        """What the panel lists: answers the clock first, so a stale row disappears."""
        self._gate.expire()
        return self._gate.pending()

    async def ask(self, approval: Approval, *, stop: asyncio.Event | None = None) -> bool:
        """Wait for the person's answer, until the approval expires, or until `stop`.

        This is the loop's `approver`. The request that started the run stays open
        while it waits, which is what makes the decision reach the run that asked
        for it rather than a run that has already finished. `stop` is the run's
        own Stop flag: pressing it ends the wait as a denial, so a held run is not
        something a person has to wait five minutes for.
        """
        loop = asyncio.get_running_loop()
        answer: asyncio.Future[bool] = loop.create_future()
        self._waiting[approval.id] = (loop, answer)
        try:
            while True:
                remaining = (approval.expires_at - utc_now()).total_seconds()
                if remaining <= 0:
                    # Nobody answered in time. The gate turns the request into a
                    # denial and records it, the same outcome as a person's "no".
                    self._gate.expire()
                    return False
                if stop is not None and stop.is_set():
                    self._deny(approval, by="stopped")
                    return False
                # A short poll, so a Stop set on another loop is noticed; `wait`
                # leaves the future intact, unlike a timeout on `wait_for`.
                done, _ = await asyncio.wait({answer}, timeout=min(remaining, 0.2))
                if answer in done:
                    return answer.result()
        finally:
            self._waiting.pop(approval.id, None)

    def _deny(self, approval: Approval, *, by: str) -> None:
        """Record a denial the person did not make, such as a stop."""
        with contextlib.suppress(PermissionDenied):
            self._gate.deny(approval.id, by=by)

    async def answer(
        self,
        approval_id: str,
        *,
        approved: bool,
        by: str = "user",
        before_release: Callable[[], Awaitable[object]] | None = None,
    ) -> Approval:
        """Record an answer, write it down, then release the waiting run.

        `before_release` runs once the decision is recorded and before the run is
        woken, so the person's `approved` or `denied` row reaches the stored log
        before the tool it allows can run: the activity view never shows an
        `attempted` above the decision that permitted it.

        Raises `LookupError` for an id the gate never issued and `PermissionDenied`
        for one that is no longer pending (already answered, used or expired).
        """
        try:
            decision = (
                self._gate.approve(approval_id, by=by)
                if approved
                else self._gate.deny(approval_id, by=by)
            )
        except ValidationError as error:
            raise LookupError(str(error)) from error
        if before_release is not None:
            await before_release()
        waiting = self._waiting.get(approval_id)
        if waiting is not None:
            waiting_loop, future = waiting
            # The loop may already be closed if the run gave up; that is not an
            # error, because its own wait ended and the decision is recorded.
            with contextlib.suppress(RuntimeError):
                waiting_loop.call_soon_threadsafe(_release, future, approved)
        return decision


def _release(future: asyncio.Future[bool], approved: bool) -> None:
    """Resolve a waiting run's future once, in the loop that is awaiting it."""
    if not future.done():
        future.set_result(approved)
