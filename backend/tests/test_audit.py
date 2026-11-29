"""Phase 3.10: every call and every decision lands in an append-only audit log."""

from __future__ import annotations

from core.logging import register_secrets
from tools.audit import AuditEvent, InMemoryAuditLog, summarise_arguments
from tools.types import AuditState


def test_a_summary_masks_sensitive_keys() -> None:
    # A placeholder, not a key: the secret scanner treats key-shaped literals as leaks.
    summary = summarise_arguments({"api_key": "placeholder value", "note": "hello"})

    assert "placeholder value" not in summary
    assert "***" in summary
    assert "hello" in summary


def test_a_registered_secret_is_masked_even_inside_text() -> None:
    register_secrets(["super-secret-token"])

    summary = summarise_arguments({"text": "prefix super-secret-token suffix"})

    assert "super-secret-token" not in summary


def test_a_summary_is_short_enough_to_review() -> None:
    summary = summarise_arguments({"text": "x" * 500}, limit=50)

    assert len(summary) == 50
    assert summary.endswith("...")


def test_events_are_kept_in_order_and_never_replaced() -> None:
    log = InMemoryAuditLog()

    first = log.record(tool="echo", state=AuditState.SUGGESTED, run_id="run-1")
    second = log.record(tool="echo", state=AuditState.ATTEMPTED, run_id="run-1")

    assert isinstance(first, AuditEvent)
    assert log.events == (first, second)
    assert len(log) == 2
    assert log.states("echo") == (AuditState.SUGGESTED, AuditState.ATTEMPTED)
    assert log.for_tool("other") == ()
