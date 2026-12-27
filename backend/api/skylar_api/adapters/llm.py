"""Small central adapter for the E03 LLM module status and stream routes.

It reads health and capabilities, and can pass one streamed `llm.complete`
request through to the module. The module stays off unless `USE_MODULE_LLM=1`
and the network gate is on.
"""

from __future__ import annotations

import json
import os
import uuid
from collections.abc import AsyncIterator, Mapping
from pathlib import Path
from typing import Any

import httpx

from core.config import DEFAULT_LLM_BASE_URL, Settings
from core.module_tokens import read_runtime_token
from research.devpilot_adapter import ModuleDisabled, ModuleUnavailable

DEFAULT_URL = DEFAULT_LLM_BASE_URL
DEFAULT_STREAM_TIMEOUT_S = 60.0


class LLMAdapter:
    def __init__(
        self,
        *,
        settings: Settings | None = None,
        env: Mapping[str, str] | None = None,
        enabled: bool | None = None,
        base_url: str | None = None,
        token: str | None = None,
        timeout_s: float = 5.0,
        stream_timeout_s: float = DEFAULT_STREAM_TIMEOUT_S,
        client: Any | None = None,
    ) -> None:
        source = env if env is not None else os.environ
        if enabled is None:
            if settings is not None:
                enabled = bool(settings.use_module_llm)
            else:
                raw = source.get("USE_MODULE_LLM", "0").strip().lower()
                enabled = raw in {"1", "true", "yes", "on"}
        network_allowed = (
            settings.network_allowed
            if settings is not None
            else (
                source.get("SKYLAR_NETWORK_ALLOWED", "0").strip().lower()
                in {"1", "true", "yes", "on"}
            )
        )
        self.enabled = bool(enabled) and network_allowed
        if base_url is None:
            if settings is not None:
                base_url = settings.llm_base_url
            else:
                base_url = source.get("SKYLAR_MODULE_LLM_URL") or DEFAULT_URL
        self.base_url = base_url.rstrip("/")
        runtime_token: str | None = None
        if token is None and (
            settings is not None or env is None or "SKYLAR_MODULE_TOKEN_DIR" in source
        ):
            token_dir: Path | None = None
            if settings is not None:
                token_dir = settings.module_token_dir
            else:
                try:
                    token_dir = Settings.from_env(dict(source)).module_token_dir
                except Exception:
                    token_dir = None
            if token_dir is not None:
                runtime_token = read_runtime_token(token_dir, "llm")
        if token is None:
            if runtime_token is not None:
                token = runtime_token
            elif settings is not None:
                token = settings.llm_token.get_secret_value()
            else:
                token = source.get("SKYLAR_MODULE_LLM_TOKEN", "")
        self.token = token if token is not None else ""
        self.timeout_s = timeout_s
        self.stream_timeout_s = stream_timeout_s
        self.client = client

    async def _get(self, path: str) -> Any:
        if not self.enabled:
            raise ModuleDisabled("LLM adapter is disabled by feature flag")
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        owns_client = self.client is None
        client = (
            self.client if self.client is not None else httpx.AsyncClient(timeout=self.timeout_s)
        )
        try:
            response = await client.get(
                self.base_url + path, headers=headers, timeout=self.timeout_s
            )
        except Exception as exc:
            raise ModuleUnavailable(503, str(exc)) from exc
        finally:
            if owns_client and hasattr(client, "aclose"):
                await client.aclose()
        status = int(getattr(response, "status_code", 0))
        if status >= 400:
            try:
                detail = response.json()
            except Exception:
                detail = getattr(response, "text", "")
            raise ModuleUnavailable(status, detail)
        return response.json()

    async def health(self) -> Any:
        return await self._get("/health")

    async def capabilities(self) -> Any:
        return await self._get("/capabilities")

    async def cancel_task(self, task_id: str) -> Any:
        """Ask the module to cancel one streaming task."""
        if not self.enabled:
            raise ModuleDisabled("LLM adapter is disabled by feature flag")
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        owns_client = self.client is None
        client = (
            self.client if self.client is not None else httpx.AsyncClient(timeout=self.timeout_s)
        )
        try:
            response = await client.post(
                self.base_url + f"/v1/tasks/{task_id}/cancel",
                headers=headers,
                timeout=self.timeout_s,
            )
        except Exception as exc:
            raise ModuleUnavailable(503, str(exc)) from exc
        finally:
            if owns_client and hasattr(client, "aclose"):
                await client.aclose()
        status = int(getattr(response, "status_code", 0))
        if status >= 400:
            raise ModuleUnavailable(status, "cancel request failed")
        return response.json()

    async def stream_complete(
        self, prompt: str, *, model: str | None = None, request_id: str | None = None
    ) -> AsyncIterator[dict[str, Any]]:
        """Yield the module's stream events for one `llm.complete` call."""
        if not self.enabled:
            raise ModuleDisabled("LLM adapter is disabled by feature flag")
        input_fields: dict[str, Any] = {"prompt": prompt}
        if model is not None:
            input_fields["model"] = model
        payload: dict[str, Any] = {
            "request_id": request_id or str(uuid.uuid4()),
            "capability": "llm.complete",
            "input": input_fields,
            "mode": "stream",
        }
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        owns_client = self.client is None
        client = (
            self.client
            if self.client is not None
            else httpx.AsyncClient(timeout=self.stream_timeout_s)
        )
        try:
            async with client.stream(
                "POST",
                self.base_url + "/v1/execute",
                json=payload,
                headers=headers,
                timeout=self.stream_timeout_s,
            ) as response:
                status = int(getattr(response, "status_code", 0))
                if status >= 400:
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
        except ModuleUnavailable:
            raise
        except Exception as exc:
            raise ModuleUnavailable(503, str(exc)) from exc
        finally:
            if owns_client and hasattr(client, "aclose"):
                await client.aclose()


__all__ = ["LLMAdapter"]
