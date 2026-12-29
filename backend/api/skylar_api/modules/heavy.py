"""Guard that allows only one heavy workload at a time.

Weak CPUs cannot run two heavy tasks together. This guard is an async mutex
with a bounded queue and a 429-style busy answer.
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import Any


class HeavyBusyError(RuntimeError):
    """Raised when a heavy slot cannot be acquired."""


class HeavyWorkloadGuard:
    def __init__(self, *, max_concurrent: int = 1, queue_size: int = 0) -> None:
        self.max_concurrent = max(1, max_concurrent)
        self.queue_size = max(0, queue_size)
        self._semaphore = asyncio.Semaphore(self.max_concurrent)
        self._waiting = 0
        self._lock = asyncio.Lock()

    async def acquire(self, *, timeout: float | None = None) -> None:
        async with self._lock:
            if self._waiting >= self.queue_size and self._semaphore.locked():
                raise HeavyBusyError("heavy workload slot is busy")
            self._waiting += 1
        try:
            if timeout is None:
                await self._semaphore.acquire()
            else:
                await asyncio.wait_for(self._semaphore.acquire(), timeout=timeout)
        except Exception:
            async with self._lock:
                self._waiting -= 1
            raise
        async with self._lock:
            self._waiting -= 1

    def release(self) -> None:
        self._semaphore.release()

    @asynccontextmanager
    async def slot(self, *, timeout: float | None = None) -> Any:
        await self.acquire(timeout=timeout)
        try:
            yield
        finally:
            self.release()

    def is_busy(self) -> bool:
        return self._semaphore.locked()
