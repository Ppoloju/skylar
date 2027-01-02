"""Generic router that sends a capability call to the right module.

Unlike the hand-written E03 and M12 adapters, this router works from the
registry alone: it looks up the module record, checks its health and circuit
breaker, then calls ``POST /v1/execute``.
"""

from __future__ import annotations

import asyncio
import contextlib
import inspect
import time
import uuid
from typing import Any

import httpx

from core.module_tokens import read_runtime_token
from skylar_api.limits import RateLimiter
from skylar_api.modules.circuit import CircuitBreaker, CircuitBreakerRegistry
from skylar_api.modules.health import HealthPoller
from skylar_api.modules.idempotency import IdempotencyStore
from skylar_api.modules.registry import ModuleRecord, ModuleRegistry

__all__ = ["ModuleCallError", "ModuleRouter", "ModuleUnavailableError"]


class ModuleCallError(RuntimeError):
    """Raised when a module call fails."""


class ModuleUnavailableError(ModuleCallError):
    """Raised when a module is unavailable and may be replaced by a fallback."""


class ModuleRouter:
    def __init__(
        self,
        registry: ModuleRegistry,
        *,
        token_dir: Any = None,
        health: HealthPoller | None = None,
        scheduler: Any = None,
        idempotency: IdempotencyStore | None = None,
        rate_limiters: dict[str, RateLimiter] | None = None,
        audit: Any = None,
        circuits: CircuitBreakerRegistry | None = None,
        timeout_s: float = 30.0,
        client: Any | None = None,
        token: str | None = None,
    ) -> None:
        self.registry = registry
        self.token_dir = token_dir
        self.health = health
        self.scheduler = scheduler
        self.idempotency = idempotency
        self.rate_limiters = rate_limiters
        self.audit = audit
        self._metrics: dict[str, dict[str, float]] = {}
        self.circuits = circuits or CircuitBreakerRegistry()
        self._index: dict[str, list[str]] = {}
        self.timeout_s = timeout_s
        self.client = client
        self.token = token
        self._caps_cache: dict[str, dict[str, Any]] = {}

    def _record(self, module_id: str) -> ModuleRecord | None:
        return self.registry.get(module_id)

    async def refresh_index(self) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for record in self.registry.enabled():
            try:
                if self.scheduler is not None:
                    await self.scheduler.ensure_started(record.id)
                data = await self.capabilities(record.id)
            except Exception:
                data = {}
            caps = data.get("capabilities", []) if isinstance(data, dict) else []
            names: list[str] = []
            for cap in caps:
                name = cap.get("name") if isinstance(cap, dict) else cap
                if isinstance(name, str):
                    names.append(name)
            result[record.id] = names
        self._index = result
        return result

    def providers(self, capability: str) -> list[str]:
        return [mid for mid, caps in self._index.items() if capability in caps]

    async def cancel_task(self, module_id: str, task_id: str) -> dict[str, Any]:
        record = self._record(module_id)
        if record is None:
            raise ModuleCallError(f"unknown module: {module_id}")
        token = self._token_for(module_id)
        owns = self.client is None
        client = (
            self.client if self.client is not None else httpx.AsyncClient(timeout=self.timeout_s)
        )
        try:
            response = await client.post(
                record.base_url.rstrip("/") + f"/v1/tasks/{task_id}/cancel",
                headers={"Authorization": f"Bearer {token}"} if token else {},
                timeout=self.timeout_s,
            )
        except Exception as exc:
            if owns and hasattr(client, "aclose"):
                await client.aclose()
            raise ModuleCallError(f"module unreachable: {exc}") from exc
        if owns and hasattr(client, "aclose"):
            await client.aclose()
        if int(getattr(response, "status_code", 0)) >= 400:
            raise ModuleCallError(f"cancel failed: {response.status_code}")
        try:
            raw = response.json()
        except Exception:
            return {}
        result: dict[str, Any] = raw if isinstance(raw, dict) else {}
        return result

    async def task_status(self, module_id: str, task_id: str) -> dict[str, Any]:
        """Read one async task's status from the module that runs it."""
        record = self._record(module_id)
        if record is None:
            raise ModuleCallError(f"unknown module: {module_id}")
        if not record.enabled:
            raise ModuleUnavailableError(f"module disabled: {module_id}")
        token = self._token_for(module_id)
        owns = self.client is None
        client = (
            self.client if self.client is not None else httpx.AsyncClient(timeout=self.timeout_s)
        )
        try:
            response = await client.get(
                record.base_url.rstrip("/") + f"/v1/status/{task_id}",
                headers={"Authorization": f"Bearer {token}"} if token else {},
                timeout=self.timeout_s,
            )
        except Exception as exc:
            if owns and hasattr(client, "aclose"):
                await client.aclose()
            raise ModuleUnavailableError(f"module unreachable: {exc}") from exc
        if owns and hasattr(client, "aclose"):
            await client.aclose()
        code = int(getattr(response, "status_code", 0))
        if code >= 500:
            raise ModuleUnavailableError(f"status failed: {code}")
        if code >= 400:
            raise ModuleCallError(f"status failed: {code}")
        try:
            raw = response.json()
        except Exception as exc:
            raise ModuleCallError("invalid status response") from exc
        result: dict[str, Any] = raw if isinstance(raw, dict) else {}
        return result

    def _token_for(self, module_id: str) -> str:
        if self.token is not None:
            return self.token
        if self.token_dir is not None:
            try:
                value = read_runtime_token(self.token_dir, module_id)
                if value:
                    return value
            except Exception:
                pass
        record = self.registry.get(module_id)
        if record is not None and record.auth.token_env:
            import os

            return os.environ.get(record.auth.token_env, "")
        return ""

    def circuit(self, module_id: str) -> CircuitBreaker:
        return self.circuits.get(module_id)

    async def capabilities(self, module_id: str) -> dict[str, Any]:
        if module_id in self._caps_cache:
            return self._caps_cache[module_id]
        record = self._record(module_id)
        if record is None:
            raise ModuleCallError(f"unknown module: {module_id}")
        if self.scheduler is not None:
            await self.scheduler.ensure_started(module_id)
        token = self._token_for(module_id)
        owns = self.client is None
        client = (
            self.client if self.client is not None else httpx.AsyncClient(timeout=self.timeout_s)
        )
        try:
            response = await client.get(
                record.base_url.rstrip("/") + "/capabilities",
                headers={"Authorization": f"Bearer {token}"} if token else {},
                timeout=self.timeout_s,
            )
        except Exception as exc:
            if owns and hasattr(client, "aclose"):
                await client.aclose()
            raise ModuleCallError(f"module unreachable: {exc}") from exc
        if owns and hasattr(client, "aclose"):
            await client.aclose()
        if int(getattr(response, "status_code", 0)) >= 400:
            raise ModuleCallError(f"capabilities failed: {response.status_code}")
        try:
            raw = response.json()
        except Exception as exc:
            raise ModuleCallError("invalid capabilities response") from exc
        data: dict[str, Any] = raw if isinstance(raw, dict) else {}
        self._caps_cache[module_id] = data
        return data

    def _metric(self, module_id: str) -> dict[str, float]:
        if module_id not in self._metrics:
            self._metrics[module_id] = {
                "calls": 0.0,
                "errors": 0.0,
                "total_latency_ms": 0.0,
            }
        return self._metrics[module_id]

    def metrics(self) -> dict[str, dict[str, float]]:
        out: dict[str, dict[str, float]] = {}
        for mid, m in self._metrics.items():
            calls = m["calls"]
            out[mid] = {
                "calls": calls,
                "errors": m["errors"],
                "avg_latency_ms": (m["total_latency_ms"] / calls) if calls else 0.0,
            }
        return out

    async def execute(
        self,
        module_id: str,
        capability: str,
        input: dict[str, Any] | None = None,
        *,
        mode: str = "sync",
        request_id: str | None = None,
        idempotency_key: str | None = None,
        context: dict[str, Any] | None = None,
        allow_degraded: bool = False,
    ) -> dict[str, Any]:
        # Best-effort capability index for fallback routing.
        if not self._index:
            with contextlib.suppress(Exception):
                await self.refresh_index()
        primary_record = self._record(module_id)
        if primary_record is None:
            started = time.monotonic()
            try:
                result = await self._execute_one(
                    module_id,
                    capability,
                    input,
                    mode=mode,
                    request_id=request_id,
                    idempotency_key=idempotency_key,
                    context=context,
                )
            except ModuleCallError:
                self._metric(module_id)["errors"] += 1
                self._metric(module_id)["calls"] += 1
                self._metric(module_id)["total_latency_ms"] += (time.monotonic() - started) * 1000
                raise
            self._metric(module_id)["calls"] += 1
            self._metric(module_id)["total_latency_ms"] += (time.monotonic() - started) * 1000
            return result
        candidates = [module_id] + [p for p in self.providers(capability) if p != module_id]
        last_error: ModuleCallError | None = None
        for index, candidate in enumerate(candidates):
            started = time.monotonic()
            try:
                result = await self._execute_one(
                    candidate,
                    capability,
                    input,
                    mode=mode,
                    request_id=request_id if index == 0 else None,
                    idempotency_key=idempotency_key if index == 0 else None,
                    context=context,
                )
                m = self._metric(candidate)
                m["calls"] += 1
                m["total_latency_ms"] += (time.monotonic() - started) * 1000
                return result
            except ModuleCallError as exc:
                m = self._metric(candidate)
                m["errors"] += 1
                m["calls"] += 1
                m["total_latency_ms"] += (time.monotonic() - started) * 1000
                last_error = exc
                is_unavailable = isinstance(exc, ModuleUnavailableError)
                no_fallback = (not is_unavailable) or (index + 1 >= len(candidates))
                if not allow_degraded and no_fallback:
                    raise
                continue
        if last_error is not None:
            if allow_degraded:
                return {"status": "degraded", "error": str(last_error)}
            raise last_error
        if allow_degraded:
            return {"status": "degraded", "error": f"no module available for: {capability}"}
        raise ModuleCallError(f"no module available for: {capability}")

    async def _execute_one(
        self,
        module_id: str,
        capability: str,
        input: dict[str, Any] | None = None,
        *,
        mode: str = "sync",
        request_id: str | None = None,
        idempotency_key: str | None = None,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        record = self._record(module_id)
        if record is None:
            raise ModuleCallError(f"unknown module: {module_id}")
        if not record.enabled:
            raise ModuleUnavailableError(f"module disabled: {module_id}")
        if self.scheduler is not None:
            await self.scheduler.ensure_started(module_id)
            self.scheduler.touch(module_id)
        if self.rate_limiters is not None:
            limiter = self.rate_limiters.get(module_id)
            if limiter is not None and limiter.retry_after(module_id) > 0:
                raise ModuleCallError(f"rate limited: {module_id}")
        breaker = self.circuit(module_id)
        if not breaker.allow_request():
            raise ModuleUnavailableError(f"circuit open for module: {module_id}")
        if self.health is not None:
            h = self.health.status(module_id)
            if h.status == "down":
                raise ModuleUnavailableError(f"module down: {module_id}")
        token = self._token_for(module_id)
        payload: dict[str, Any] = {
            "request_id": request_id or str(uuid.uuid4()),
            "capability": capability,
            "input": dict(input or {}),
            "mode": mode,
        }
        if context is not None:
            payload["context"] = dict(context)
        if self.idempotency is not None and idempotency_key:
            if self.idempotency.conflict(idempotency_key, input):
                raise ModuleCallError("idempotency conflict: same key, different body")
            cached = self.idempotency.get(idempotency_key)
            if cached is not None:
                cached_result: dict[str, Any] = (
                    cached.response if isinstance(cached.response, dict) else {}
                )
                return cached_result
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        owns = self.client is None
        max_attempts = max(1, int(getattr(record.limits, "max_retries", 1)) + 1)
        timeout = float(getattr(record.limits, "timeout_s", self.timeout_s))
        response = None
        for attempt in range(max_attempts):
            client = self.client if self.client is not None else httpx.AsyncClient(timeout=timeout)
            try:
                response = await client.post(
                    record.base_url.rstrip("/") + "/v1/execute",
                    json=payload,
                    headers=headers,
                    timeout=timeout,
                )
            except Exception as exc:
                if owns and hasattr(client, "aclose"):
                    await client.aclose()
                if attempt + 1 < max_attempts:
                    await asyncio.sleep(0.2 * (2**attempt))
                    continue
                breaker.record_failure()
                raise ModuleUnavailableError(f"module unreachable: {exc}") from exc
            if owns and hasattr(client, "aclose"):
                await client.aclose()
            status_code = int(getattr(response, "status_code", 0))
            if status_code >= 500 and attempt + 1 < max_attempts:
                await asyncio.sleep(0.2 * (2**attempt))
                continue
            if status_code >= 400:
                breaker.record_failure()
                try:
                    detail = response.json()
                except Exception:
                    detail = getattr(response, "text", "")
                exc_cls = ModuleUnavailableError if status_code >= 500 else ModuleCallError
                raise exc_cls(f"module error {status_code}: {detail}")
            break
        breaker.record_success()
        if response is None:
            raise ModuleCallError("invalid response")
        try:
            raw = response.json()
        except Exception as exc:
            breaker.record_failure()
            raise ModuleCallError("invalid response") from exc
        result: dict[str, Any] = raw if isinstance(raw, dict) else {}
        if self.idempotency is not None and idempotency_key:
            self.idempotency.put(idempotency_key, input, result)
        if self.audit is not None:
            with contextlib.suppress(Exception):
                outcome = self.audit(module_id, capability, "ok")
                if inspect.iscoroutine(outcome):
                    await outcome
        return result
