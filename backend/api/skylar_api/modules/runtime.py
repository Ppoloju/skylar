"""Start and stop enabled registry modules for the central app lifetime."""

from __future__ import annotations

import logging
import subprocess
from contextlib import suppress
from pathlib import Path

from skylar_api.modules.process import ModuleProcessError, start_module
from skylar_api.modules.registry import ModuleRegistry

__all__ = ["ModuleProcesses", "start_module"]

log = logging.getLogger("skylar.modules.runtime")
_STOP_TIMEOUT_S = 5.0


class ModuleProcesses:
    """Own child processes for enabled registry records."""

    def __init__(self, registry: ModuleRegistry, token_dir: Path) -> None:
        self.registry = registry
        self.token_dir = token_dir
        self.processes: dict[str, subprocess.Popen[bytes]] = {}

    def start_enabled(self) -> list[str]:
        """Start every enabled record that has a start block."""
        started: list[str] = []
        for record in self.registry.enabled():
            if record.start is None:
                continue
            existing = self.processes.get(record.id)
            if existing is not None and existing.poll() is None:
                continue
            try:
                process = start_module(record, token_dir=self.token_dir)
            except ModuleProcessError as error:
                log.warning("module did not start: %s", error, extra={"module_id": record.id})
                continue
            self.processes[record.id] = process
            started.append(record.id)
        if started:
            log.info("registry modules started", extra={"module_ids": started})
        return started

    def stop_all(self) -> None:
        """Stop child processes started by this app and clear the map."""
        for module_id, process in list(self.processes.items()):
            self._stop_one(module_id, process)
        self.processes.clear()

    def _stop_one(self, module_id: str, process: subprocess.Popen[bytes]) -> None:
        if process.poll() is not None:
            return
        with suppress(OSError):
            process.terminate()
        try:
            process.wait(timeout=_STOP_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            with suppress(OSError):
                process.kill()
            try:
                process.wait(timeout=_STOP_TIMEOUT_S)
            except subprocess.TimeoutExpired:
                log.warning("module process did not stop", extra={"module_id": module_id})
                return
        log.info("module process stopped", extra={"module_id": module_id})
