"""Central adapter proof for the M12 DevPilot module.

The adapter is the only place in SKYLAR that speaks HTTP to M12. It is gated
by a feature flag and stays off by default, so the module remains standalone
until the flag is turned on. Old central behaviour is untouched when it is off.
"""

from __future__ import annotations

import asyncio
import json
import os
import time
import uuid
from collections.abc import AsyncIterator, Mapping
from typing import Any

import httpx

from core.config import Settings
from core.module_tokens import read_runtime_token

DEFAULT_BASE_URL = "http://127.0.0.1:8823"
DEFAULT_TIMEOUT_S = 30.0


class ModuleDisabled(RuntimeError):
    """Raised when the M12 adapter is disabled by its feature flag."""


class ModuleUnavailable(RuntimeError):
    """Raised when M12 cannot be reached or returns an error."""

    def __init__(self, status_code: int, detail: Any = "") -> None:
        super().__init__(f"M12 unavailable ({status_code}): {detail}")
        self.status_code = status_code
        self.detail = detail


def _env_bool(source: Mapping[str, str] | None, names: tuple[str, ...]) -> bool:
    for name in names:
        value = _lookup(source, name)
        if value is None:
            continue
        return value.strip().lower() in {"1", "true", "yes", "on"}
    return False


def _env_str(source: Mapping[str, str] | None, names: tuple[str, ...], default: str) -> str:
    for name in names:
        value = _lookup(source, name)
        if value is not None and value.strip() != "":
            return value.strip()
    return default


def _env_float(source: Mapping[str, str] | None, names: tuple[str, ...], default: float) -> float:
    for name in names:
        value = _lookup(source, name)
        if value is None or value.strip() == "":
            continue
        try:
            return float(value)
        except ValueError:
            continue
    return default


def _lookup(source: Mapping[str, str] | None, name: str) -> str | None:
    if source is not None and name in source:
        return source[name]
    value = os.environ.get(name)
    return value


def _resolve_settings(settings: Settings | None, env: Mapping[str, str] | None) -> Settings | None:
    if settings is not None:
        return settings
    try:
        return Settings.from_env(dict(env) if env is not None else None)
    except Exception:  # adapter must not crash on bad config
        return None


class M12Adapter:
    """Small HTTP client that delegates work to the M12 module."""

    def __init__(
        self,
        *,
        settings: Settings | None = None,
        env: Mapping[str, str] | None = None,
        enabled: bool | None = None,
        base_url: str | None = None,
        token: str | None = None,
        timeout_s: float | None = None,
        client: Any | None = None,
        max_retries: int = 2,
        circuit_failure_threshold: int = 3,
        circuit_cooldown_s: float = 30.0,
    ) -> None:
        resolved = _resolve_settings(settings, env)
        self.settings = resolved
        if enabled is None:
            if resolved is not None:
                enabled = bool(resolved.use_module_m12)
            else:
                enabled = _env_bool(env, ("USE_MODULE_M12", "SKYLAR_USE_MODULE_M12"))
        if base_url is None:
            if resolved is not None and resolved.m12_base_url:
                base_url = str(resolved.m12_base_url)
            else:
                base_url = _env_str(
                    env,
                    (
                        "SKYLAR_MODULE_M12_URL",
                        "MODULE_SOFTWARE_ENGINEERING_URL",
                        "M12_BASE_URL",
                    ),
                    DEFAULT_BASE_URL,
                )
                port = _lookup(env, "MODULE_SOFTWARE_ENGINEERING_PORT")
                if (
                    base_url == DEFAULT_BASE_URL
                    and port
                    and _lookup(env, "SKYLAR_MODULE_M12_URL") is None
                    and _lookup(env, "MODULE_SOFTWARE_ENGINEERING_URL") is None
                    and _lookup(env, "M12_BASE_URL") is None
                ):
                    base_url = f"http://127.0.0.1:{port}"
        runtime_token: str | None = None
        if (
            token is None
            and resolved is not None
            and (
                settings is not None
                or env is None
                or (env is not None and "SKYLAR_MODULE_TOKEN_DIR" in env)
            )
        ):
            runtime_token = read_runtime_token(resolved.module_token_dir, "m12")
        if token is None and runtime_token is not None:
            token = runtime_token
        if token is None:
            if resolved is not None and resolved.m12_token.get_secret_value():
                token = resolved.m12_token.get_secret_value()
            else:
                token = _env_str(
                    env,
                    (
                        "SKYLAR_MODULE_M12_TOKEN",
                        "MODULE_SOFTWARE_ENGINEERING_TOKEN",
                        "M12_TOKEN",
                    ),
                    "",
                )
        if timeout_s is None:
            if resolved is not None:
                timeout_s = float(resolved.m12_timeout_s)
            else:
                timeout_s = _env_float(
                    env,
                    (
                        "SKYLAR_MODULE_M12_TIMEOUT_S",
                        "MODULE_SOFTWARE_ENGINEERING_TIMEOUT_S",
                        "M12_TIMEOUT_S",
                    ),
                    DEFAULT_TIMEOUT_S,
                )
        network_allowed = (
            bool(resolved.network_allowed)
            if resolved is not None
            else _env_bool(env, ("SKYLAR_NETWORK_ALLOWED", "NETWORK_ALLOWED"))
        )
        # Module calls are outbound too: keep them off unless the switch is on.
        self.enabled = bool(enabled) and network_allowed
        self.base_url = str(base_url).rstrip("/")
        self.token = str(token or "")
        self.timeout_s = float(timeout_s)
        self.client = client
        self.max_retries = max(0, int(max_retries))
        self.circuit_failure_threshold = max(1, int(circuit_failure_threshold))
        self.circuit_cooldown_s = float(circuit_cooldown_s)
        self._failure_count = 0
        self._circuit_opened_until = 0.0

    def _ensure_enabled(self) -> None:
        if not self.enabled:
            raise ModuleDisabled("M12 adapter is disabled by feature flag")

    def _headers(self, idempotency_key: str | None) -> dict[str, str]:
        headers: dict[str, str] = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        return headers

    def _circuit_open(self) -> bool:
        return time.monotonic() < self._circuit_opened_until

    def _record_success(self) -> None:
        self._failure_count = 0
        self._circuit_opened_until = 0.0

    def _record_failure(self) -> None:
        self._failure_count += 1
        if self._failure_count >= self.circuit_failure_threshold:
            self._circuit_opened_until = time.monotonic() + self.circuit_cooldown_s

    async def _request(
        self,
        method: str,
        path: str,
        *,
        json_body: Any = None,
        idempotency_key: str | None = None,
    ) -> Any:
        self._ensure_enabled()
        if self._circuit_open():
            raise ModuleUnavailable(503, "circuit breaker open")
        url = self.base_url + path
        headers = self._headers(idempotency_key)
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            owns_client = self.client is None
            client = (
                self.client
                if self.client is not None
                else httpx.AsyncClient(timeout=self.timeout_s)
            )
            try:
                response = await client.request(
                    method,
                    url,
                    json=json_body,
                    headers=headers,
                    timeout=self.timeout_s,
                )
            except Exception as exc:  # transport or protocol failure
                if owns_client and hasattr(client, "aclose"):
                    await client.aclose()
                self._record_failure()
                last_error = ModuleUnavailable(503, str(exc))
                if attempt < self.max_retries:
                    continue
                raise last_error from exc
            if owns_client and hasattr(client, "aclose"):
                await client.aclose()
            status = int(getattr(response, "status_code", 0))
            if status >= 400:
                detail: Any
                try:
                    detail = response.json()
                except Exception:
                    detail = getattr(response, "text", "")
                if status >= 500:
                    status = 503
                    self._record_failure()
                    if attempt < self.max_retries:
                        continue
                raise ModuleUnavailable(status, detail)
            try:
                self._record_success()
                return response.json()
            except Exception as exc:
                self._record_failure()
                raise ModuleUnavailable(503, "invalid JSON response") from exc

        raise ModuleUnavailable(503, str(last_error) if last_error else "request failed")

    async def health(self) -> Any:
        return await self._request("GET", "/health")

    async def capabilities(self) -> Any:
        return await self._request("GET", "/capabilities")

    async def execute(
        self,
        capability: str,
        input: Mapping[str, Any] | None = None,
        *,
        idempotency_key: str | None = None,
        mode: str = "sync",
        request_id: str | None = None,
        timeout_s: int | None = None,
        caller: str | None = None,
        context: Mapping[str, Any] | None = None,
    ) -> Any:
        payload: dict[str, Any] = {
            "request_id": request_id or str(uuid.uuid4()),
            "capability": capability,
            "input": dict(input or {}),
            "mode": mode,
        }
        if timeout_s is not None:
            payload["timeout_s"] = timeout_s
        if caller is not None:
            payload["caller"] = caller
        if context is not None:
            payload["context"] = dict(context)
        key = idempotency_key
        if key is None and capability == "repo.scan":
            key = str(uuid.uuid4())
        return await self._request("POST", "/v1/execute", json_body=payload, idempotency_key=key)

    async def stream_execute(
        self,
        capability: str,
        input: Mapping[str, Any] | None = None,
        *,
        idempotency_key: str | None = None,
        request_id: str | None = None,
    ) -> AsyncIterator[dict[str, Any]]:
        """Yield the module's stream events for one capability call."""
        self._ensure_enabled()
        if self._circuit_open():
            raise ModuleUnavailable(503, "circuit breaker open")
        payload: dict[str, Any] = {
            "request_id": request_id or str(uuid.uuid4()),
            "capability": capability,
            "input": dict(input or {}),
            "mode": "stream",
        }
        headers = self._headers(idempotency_key)
        owns_client = self.client is None
        client = (
            self.client if self.client is not None else httpx.AsyncClient(timeout=self.timeout_s)
        )
        try:
            async with client.stream(
                "POST",
                self.base_url + "/v1/execute",
                json=payload,
                headers=headers,
                timeout=self.timeout_s,
            ) as response:
                status = int(getattr(response, "status_code", 0))
                if status >= 400:
                    self._record_failure()
                    raise ModuleUnavailable(status, "stream request failed")
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    try:
                        event = json.loads(line[6:])
                    except ValueError:
                        continue
                    if isinstance(event, dict):
                        yield event
            self._record_success()
        except ModuleUnavailable:
            raise
        except Exception as exc:
            self._record_failure()
            raise ModuleUnavailable(503, str(exc)) from exc
        finally:
            if owns_client and hasattr(client, "aclose"):
                await client.aclose()

    async def task_status(self, task_id: str) -> Any:
        return await self._request("GET", f"/v1/status/{task_id}")

    async def wait_for_task(self, task_id: str, *, timeout_s: float | None = None) -> Any:
        """Poll a module task until it finishes and return its output."""
        deadline = time.monotonic() + (timeout_s if timeout_s is not None else self.timeout_s + 5)
        while True:
            status = await self.task_status(task_id)
            state = status.get("status") if isinstance(status, dict) else None
            if state == "succeeded":
                return status.get("output", status) if isinstance(status, dict) else status
            if state in ("failed", "cancelled"):
                error = status.get("error") if isinstance(status, dict) else None
                detail = error.get("message") if isinstance(error, dict) else state
                raise ModuleUnavailable(503, str(detail or state))
            if time.monotonic() >= deadline:
                raise ModuleUnavailable(504, "module task timed out")
            await asyncio.sleep(0.1)

    async def _completed(self, response: Any) -> Any:
        if isinstance(response, dict) and response.get("task_id"):
            return await self.wait_for_task(str(response["task_id"]))
        return response

    async def cancel_task(self, task_id: str) -> Any:
        return await self._request("POST", f"/v1/tasks/{task_id}/cancel")

    async def start_scan(
        self,
        repo: str,
        *,
        label: str | None = None,
        idempotency_key: str | None = None,
        changed_only: bool = False,
        base_commit: str | None = None,
        head_commit: str | None = None,
    ) -> Any:
        payload: dict[str, Any] = {"repo": repo}
        if label is not None:
            payload["label"] = label
        if changed_only:
            payload["changed_only"] = True
        if base_commit and head_commit:
            payload["base_commit"] = base_commit
            payload["head_commit"] = head_commit
        return await self.execute(
            "repo.scan", payload, idempotency_key=idempotency_key, mode="async"
        )

    async def scan(
        self,
        repo: str,
        *,
        label: str | None = None,
        idempotency_key: str | None = None,
        changed_only: bool = False,
        base_commit: str | None = None,
        head_commit: str | None = None,
    ) -> Any:
        return await self._completed(
            await self.start_scan(
                repo,
                label=label,
                idempotency_key=idempotency_key,
                changed_only=changed_only,
                base_commit=base_commit,
                head_commit=head_commit,
            )
        )

    async def report(self, run_id: str, *, format: str = "json") -> Any:
        response = await self.execute("repo.report", {"run_id": run_id, "format": format})
        if isinstance(response, dict) and isinstance(response.get("output"), dict):
            return response["output"]
        return response

    async def compare(self, base_run_id: str, head_run_id: str) -> Any:
        accepted = await self.execute(
            "repo.compare",
            {"base_run_id": base_run_id, "head_run_id": head_run_id},
            mode="async",
        )
        return await self._completed(accepted)

    async def analyse_session(
        self,
        claims: list[Mapping[str, Any]],
        *,
        repo: str | None = None,
    ) -> Any:
        payload: dict[str, Any] = {"claims": [dict(claim) for claim in claims]}
        if repo is not None:
            payload["repo"] = repo
        return await self.execute("session.analyse", payload, mode="async")

    async def next_tasks(self, run_id: str, *, limit: int | None = None) -> Any:
        payload: dict[str, Any] = {"run_id": run_id}
        if limit is not None:
            payload["limit"] = limit
        return await self.execute("repo.next", payload)

    async def contract_check(self, repo: str) -> Any:
        return await self.execute("contract.check", {"repo": repo})

    def is_enabled(self) -> bool:
        return self.enabled


def is_enabled(
    settings: Settings | None = None,
    env: Mapping[str, str] | None = None,
) -> bool:
    adapter = M12Adapter(settings=settings, env=env, enabled=None)
    return adapter.enabled


__all__ = [
    "DEFAULT_BASE_URL",
    "DEFAULT_TIMEOUT_S",
    "M12Adapter",
    "ModuleDisabled",
    "ModuleUnavailable",
    "is_enabled",
]
