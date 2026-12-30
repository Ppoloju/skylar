"""On-demand scheduler for registry modules.

Starts modules at startup (as before), stops modules that have been idle for
their configured ``idle_stop_s``, and starts a stopped module again on demand.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import time
from typing import Any

from skylar_api.modules import runtime as _runtime
from skylar_api.modules.process import ModuleProcessError
from skylar_api.modules.registry import ModuleRecord, ModuleRegistry

log = logging.getLogger("skylar.modules.scheduler")


class ModuleScheduler:
    def __init__(
        self,
        registry: ModuleRegistry,
        token_dir: Any,
        *,
        idle_check_s: float = 30.0,
        lifecycle_audit: Any = None,
    ) -> None:
        self.registry = registry
        self.token_dir = token_dir
        self.idle_check_s = idle_check_s
        self.lifecycle_audit = lifecycle_audit
        self._tasks: set[asyncio.Task[None]] = set()
        self.processes: dict[str, Any] = {}
        self.last_used: dict[str, float] = {}
        self._task: asyncio.Task[None] | None = None
        self._stop = asyncio.Event()
        self._locks: dict[str, asyncio.Lock] = {}

    def _module_lock(self, module_id: str) -> asyncio.Lock:
        lock = self._locks.get(module_id)
        if lock is None:
            lock = asyncio.Lock()
            self._locks[module_id] = lock
        return lock

    def _record(self, module_id: str) -> ModuleRecord | None:
        return self.registry.get(module_id)

    def _emit(self, tool: str, state: str) -> None:
        audit = self.lifecycle_audit
        if audit is None:
            return
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            return
        if not loop.is_running():
            return
        try:
            outcome = audit(tool, state)
            if asyncio.iscoroutine(outcome):
                task = loop.create_task(outcome)
                self._tasks.add(task)
                task.add_done_callback(self._tasks.discard)
        except Exception:
            pass

    def is_running(self, module_id: str) -> bool:
        process = self.processes.get(module_id)
        return process is not None and getattr(process, "poll", lambda: 1)() is None

    def _ordered_records(self, include_on_demand: bool) -> list[ModuleRecord]:
        enabled = [r for r in self.registry.enabled() if r.start is not None]
        if not include_on_demand:
            enabled = [r for r in enabled if not getattr(r.start, "on_demand", True)]
        by_id = {r.id: r for r in enabled}
        # Topological sort by depends_on.
        ordered: list[ModuleRecord] = []
        visited: set[str] = set()
        visiting: set[str] = set()

        def visit(rid: str) -> None:
            if rid in visited or rid not in by_id:
                return
            if rid in visiting:
                return
            visiting.add(rid)
            for dep in by_id[rid].depends_on:
                visit(dep)
            visiting.discard(rid)
            visited.add(rid)
            ordered.append(by_id[rid])

        for r in enabled:
            visit(r.id)
        return ordered

    def start_all(self, *, include_on_demand: bool = True) -> list[str]:
        started: list[str] = []
        for record in self._ordered_records(include_on_demand):
            if self.is_running(record.id):
                continue
            try:
                process = _runtime.start_module(record, token_dir=self.token_dir)
            except ModuleProcessError as error:
                log.warning("module did not start: %s", error, extra={"module_id": record.id})
                continue
            self.processes[record.id] = process
            self.last_used[record.id] = time.monotonic()
            started.append(record.id)
            self._emit(f"module.{record.id}.start", "started")
        if started:
            log.info("registry modules started", extra={"module_ids": started})
        return started

    async def ensure_started(self, module_id: str) -> bool:
        if self.is_running(module_id):
            return True
        record = self._record(module_id)
        if record is None or record.start is None or not record.enabled:
            return False
        async with self._module_lock(module_id):
            if self.is_running(module_id):
                return True
            for dep in record.depends_on:
                await self.ensure_started(dep)
            try:
                process = _runtime.start_module(record, token_dir=self.token_dir)
            except ModuleProcessError as error:
                log.warning("module did not start: %s", error, extra={"module_id": module_id})
                return False
            self.processes[module_id] = process
            self.last_used[module_id] = time.monotonic()
            log.info("module started on demand", extra={"module_id": module_id})
            return True

    def touch(self, module_id: str) -> None:
        if module_id in self.processes:
            self.last_used[module_id] = time.monotonic()

    def stop_one(self, module_id: str) -> None:
        process = self.processes.pop(module_id, None)
        self.last_used.pop(module_id, None)
        if process is None or getattr(process, "poll", lambda: 0)() is not None:
            return
        import contextlib

        with contextlib.suppress(OSError):
            process.terminate()
        try:
            process.wait(timeout=5.0)
        except Exception:
            with contextlib.suppress(OSError):
                process.kill()
            try:
                process.wait(timeout=5.0)
            except Exception:
                log.warning("module process did not stop", extra={"module_id": module_id})
                return
        log.info("module process stopped", extra={"module_id": module_id})

    def stop_idle(self) -> list[str]:
        now = time.monotonic()
        stopped: list[str] = []
        for module_id in list(self.processes):
            record = self._record(module_id)
            if record is None or record.start is None:
                continue
            idle_stop = getattr(record.start, "idle_stop_s", 0)
            if not idle_stop or idle_stop <= 0:
                continue
            last = self.last_used.get(module_id, now)
            if now - last >= idle_stop:
                self.stop_one(module_id)
                stopped.append(module_id)
                self._emit(f"module.{module_id}.stop", "stopped")
        return stopped

    def stop_all(self) -> None:
        for module_id in list(self.processes):
            self.stop_one(module_id)

    async def run(self) -> None:
        self._stop.clear()
        while not self._stop.is_set():
            try:
                self.stop_idle()
            except Exception:
                log.exception("idle stop failed")
            try:
                await asyncio.wait_for(self._stop.wait(), timeout=self.idle_check_s)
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
        self.stop_all()
