"""Per-module circuit breaker.

A circuit breaker stops calls to a module that is failing repeatedly. It has
three states:

- ``closed``: calls are allowed. Failures are counted.
- ``open``: calls are blocked for a recovery window.
- ``half_open``: one trial call is allowed; success closes, failure reopens.

State is kept in memory per module id.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class CircuitState(StrEnum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


@dataclass
class CircuitBreaker:
    """Track failures for one module."""

    failure_threshold: int = 5
    recovery_timeout_s: float = 30.0
    state: CircuitState = CircuitState.CLOSED
    failures: int = 0
    opened_at: float = 0.0
    _lock_time: float = field(default=0.0, repr=False)

    def allow_request(self, now: float | None = None) -> bool:
        """Return True when a call may be attempted."""
        now = time.monotonic() if now is None else now
        if self.state is CircuitState.CLOSED:
            return True
        if self.state is CircuitState.OPEN:
            if now - self.opened_at >= self.recovery_timeout_s:
                self.state = CircuitState.HALF_OPEN
                return True
            return False
        # half-open: allow one trial
        return True

    def record_success(self) -> None:
        self.state = CircuitState.CLOSED
        self.failures = 0
        self.opened_at = 0.0

    def record_failure(self, now: float | None = None) -> None:
        now = time.monotonic() if now is None else now
        self.failures += 1
        if self.state is CircuitState.HALF_OPEN:
            self.state = CircuitState.OPEN
            self.opened_at = now
            return
        if self.failures >= self.failure_threshold:
            self.state = CircuitState.OPEN
            self.opened_at = now

    def reset(self) -> None:
        self.state = CircuitState.CLOSED
        self.failures = 0
        self.opened_at = 0.0

    def snapshot(self) -> dict[str, Any]:
        return {
            "state": self.state.value,
            "failures": self.failures,
            "opened_at": self.opened_at,
        }


class CircuitBreakerRegistry:
    """Hold one breaker per module id."""

    def __init__(
        self,
        *,
        failure_threshold: int = 5,
        recovery_timeout_s: float = 30.0,
    ) -> None:
        self.failure_threshold = failure_threshold
        self.recovery_timeout_s = recovery_timeout_s
        self._breakers: dict[str, CircuitBreaker] = {}

    def get(self, module_id: str) -> CircuitBreaker:
        breaker = self._breakers.get(module_id)
        if breaker is None:
            breaker = CircuitBreaker(
                failure_threshold=self.failure_threshold,
                recovery_timeout_s=self.recovery_timeout_s,
            )
            self._breakers[module_id] = breaker
        return breaker

    def all(self) -> dict[str, CircuitBreaker]:
        return dict(self._breakers)
