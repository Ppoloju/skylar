"""Periodic health polling for registry modules.

The poller asks each enabled module for ``/health`` and stores the last
result. It runs as a background task during the app lifespan.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
from dataclasses import dataclass
from typing import Any

import httpx

from skylar_api.modules.registry import ModuleRegistry

log = logging.getLogger("skylar.modules.health")

__all__ = ["HealthPoller", "ModuleHealth"]


@dataclass
class ModuleHealth:
    module_id: str
    status: str = "unknown"  # ok | degraded | down | unknown
    http_status: int | None = None
    detail: Any = None
    last_checked: float | None = None


class HealthPoller:
    """Poll module /health endpoints on a fixed interval."""

    def __init__(
        self,
        registry: ModuleRegistry,
        *,
        interval_s: float = 30.0,
        timeout_s: float = 5.0,
        client: Any | None = None,
    ) -> None:
        self.registry = registry
        self.interval_s = interval_s
        self.timeout_s = timeout_s
        self.client = client
        self._health: dict[str, ModuleHealth] = {}
        self._task: asyncio.Task[None] | None = None
        self._stop = asyncio.Event()

    def status(self, module_id: str) -> ModuleHealth:
        if module_id not in self._health:
            self._health[module_id] = ModuleHealth(module_id=module_id)
        return self._health[module_id]

    def all_status(self) -> dict[str, ModuleHealth]:
        return {mid: self.status(mid) for mid in self._ids()}

    def _ids(self) -> list[str]:
        return [m.id for m in self.registry.enabled()]

    async def poll_once(self) -> None:
        for record in self.registry.enabled():
            await self._poll_one(record.id, record.base_url)

    async def _poll_one(self, module_id: str, base_url: str) -> None:
        import time

        owns = self.client is None
        client = (
            self.client if self.client is not None else httpx.AsyncClient(timeout=self.timeout_s)
        )
        try:
            try:
                response = await client.get(
                    base_url.rstrip("/") + "/health", timeout=self.timeout_s
                )
            except Exception as exc:
                self._health[module_id] = ModuleHealth(
                    module_id=module_id,
                    status="down",
                    http_status=None,
                    detail=str(exc),
                    last_checked=time.monotonic(),
                )
                return
            status_code = int(getattr(response, "status_code", 0))
            if status_code == 200 or 200 <= status_code < 300:
                status = "ok"
            elif status_code == 503:
                status = "degraded"
            else:
                status = "down"
            try:
                detail = response.json()
            except Exception:
                detail = getattr(response, "text", "")
            self._health[module_id] = ModuleHealth(
                module_id=module_id,
                status=status,
                http_status=status_code,
                detail=detail,
                last_checked=time.monotonic(),
            )
        finally:
            if owns and hasattr(client, "aclose"):
                await client.aclose()

    async def run(self) -> None:
        self._stop.clear()
        while not self._stop.is_set():
            try:
                await self.poll_once()
            except Exception:
                log.exception("health poll failed")
            try:
                await asyncio.wait_for(self._stop.wait(), timeout=self.interval_s)
            except TimeoutError:
                continue

    def start(self) -> None:
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self.run())

    async def stop(self) -> None:
        self._stop.set()
        if self._task is not None:
            with contextlib.suppress(Exception):
                await self._task
            self._task = None
