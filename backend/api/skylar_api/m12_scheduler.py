"""Small background scheduler for periodic M12 scans."""

from __future__ import annotations

import asyncio
import contextlib
from collections.abc import Callable
from typing import Any

from skylar_api.adapters.m12 import M12Adapter


class M12ScanScheduler:
    def __init__(
        self,
        adapter_factory: Callable[[], M12Adapter],
        repo: str,
        interval_s: float,
        db: Any,
    ) -> None:
        self.adapter_factory = adapter_factory
        self.repo = repo
        self.interval_s = max(1.0, float(interval_s))
        self.db = db
        self._task: asyncio.Task[None] | None = None
        self._stopped = False

    async def start(self) -> None:
        self._stopped = False
        self._task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        self._stopped = True
        if self._task is not None:
            self._task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._task
            self._task = None

    async def _run(self) -> None:
        while not self._stopped:
            try:
                adapter = self.adapter_factory()
                if adapter.enabled:
                    result = await adapter.scan(self.repo)
                    await self.db.add_audit_event(
                        tool="module.m12.scheduled_scan",
                        state="ok",
                        run_id=str(result.get("run_id", "")),
                        inputs_summary=self.repo,
                        decided_by="scheduler",
                    )
            except Exception:
                with contextlib.suppress(Exception):
                    await self.db.add_audit_event(
                        tool="module.m12.scheduled_scan",
                        state="failed",
                        inputs_summary=self.repo,
                        decided_by="scheduler",
                    )
            await asyncio.sleep(self.interval_s)
