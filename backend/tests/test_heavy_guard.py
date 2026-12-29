"""Tests for the single heavy-workload guard."""

from __future__ import annotations

import asyncio

import pytest

from skylar_api.modules.heavy import HeavyBusyError, HeavyWorkloadGuard


def test_guard_allows_one_at_a_time() -> None:
    guard = HeavyWorkloadGuard(max_concurrent=1, queue_size=0)

    async def main() -> None:
        await guard.acquire()
        assert guard.is_busy() is True
        with pytest.raises(HeavyBusyError):
            await guard.acquire()
        guard.release()
        assert guard.is_busy() is False

    asyncio.run(main())


def test_guard_slot_context_manager() -> None:
    guard = HeavyWorkloadGuard(max_concurrent=1, queue_size=0)

    async def main() -> None:
        async with guard.slot():
            assert guard.is_busy() is True
        assert guard.is_busy() is False

    asyncio.run(main())


def test_guard_queue_allows_waiting() -> None:
    guard = HeavyWorkloadGuard(max_concurrent=1, queue_size=1)

    async def main() -> None:
        await guard.acquire()
        # second acquire waits in queue instead of failing
        waiter = asyncio.create_task(guard.acquire())
        await asyncio.sleep(0)
        assert not waiter.done()
        guard.release()
        await waiter
        guard.release()

    asyncio.run(main())
