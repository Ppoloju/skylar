"""Phase 11 hardening task 11: the lethal trio, refused inside one run.

Three things are safe apart and dangerous together: private data about the person,
text this app did not write, and a tool that can send something away. A hostile
page that reaches a run which has already read a private file could otherwise
write the file's contents into a request, a command or an email.

Each tool declares a `ToolTaint`; the loop keeps what one run has already held.
Before an `outbound` tool runs, `refusal` names the clash, the loop records a
denial in the audit log and the run stops. A run that holds only one of the two
inputs keeps working, which is what makes this narrow enough to live with.
"""

from __future__ import annotations

from tools.types import ToolTaint

__all__ = ["LETHAL_TRIO_REASON", "RunTaint"]

LETHAL_TRIO_REASON = (
    "refused: this run holds private data and untrusted text, so an outbound tool "
    "could send the private data out"
)


class RunTaint:
    """What one run has already read, and whether the next call may go out."""

    def __init__(self) -> None:
        self._held: set[ToolTaint] = set()

    def record(self, taint: ToolTaint) -> None:
        """Remember what a finished tool result was. `none` changes nothing."""
        if taint is not ToolTaint.NONE:
            self._held.add(taint)

    def holds(self, taint: ToolTaint) -> bool:
        return taint in self._held

    @property
    def held(self) -> tuple[ToolTaint, ...]:
        """The tags this run holds, sorted, for a run record or a test."""
        return tuple(sorted(self._held, key=str))

    def refusal(self, taint: ToolTaint) -> str:
        """The reason this call may not run, or an empty string when it may."""
        if taint is not ToolTaint.OUTBOUND:
            return ""
        if self.holds(ToolTaint.PRIVATE) and self.holds(ToolTaint.UNTRUSTED):
            return LETHAL_TRIO_REASON
        return ""
