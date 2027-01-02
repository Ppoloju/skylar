"""Small central adapter for the E03 LLM module status and stream routes.

It reads health and capabilities, and can pass one streamed `llm.complete`
request through to the module. The module stays off unless `USE_MODULE_LLM=1`
and the network gate is on.
"""

from __future__ import annotations

import json
import os
import uuid
from collections.abc import AsyncIterator, Mapping, Sequence
from pathlib import Path
from typing import Any

import httpx

from core.config import DEFAULT_LLM_BASE_URL, Settings
from core.errors import ProviderError
from core.module_tokens import read_runtime_token
from core.types import Message
from llm.providers import LLMProvider
from llm.types import Completion, Usage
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

    async def _execute_sync(
        self,
        capability: str,
        input_fields: dict[str, Any],
        *,
        request_id: str | None = None,
        timeout_s: float | None = None,
    ) -> dict[str, Any]:
        """Run one synchronous module capability and return its output block."""
        if not self.enabled:
            raise ModuleDisabled("LLM adapter is disabled by feature flag")
        payload: dict[str, Any] = {
            "request_id": request_id or str(uuid.uuid4()),
            "capability": capability,
            "input": input_fields,
            "mode": "sync",
        }
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        wait_s = timeout_s if timeout_s is not None else self.timeout_s
        owns_client = self.client is None
        client = self.client if self.client is not None else httpx.AsyncClient(timeout=wait_s)
        try:
            response = await client.post(
                self.base_url + "/v1/execute", json=payload, headers=headers, timeout=wait_s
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
        try:
            data = response.json()
        except Exception as exc:
            raise ModuleUnavailable(502, "invalid module response") from exc
        output = data.get("output") if isinstance(data, dict) else None
        if not isinstance(output, dict):
            raise ModuleUnavailable(502, "invalid module response")
        return output

    async def complete_prompt(
        self, prompt: str, *, model: str | None = None, request_id: str | None = None
    ) -> dict[str, Any]:
        """Run one synchronous `llm.complete` call and return its output block."""
        fields: dict[str, Any] = {"prompt": prompt}
        if model is not None:
            fields["model"] = model
        return await self._execute_sync(
            "llm.complete",
            fields,
            request_id=request_id,
            # Wait a little longer than the module's own 60 s sync ceiling.
            timeout_s=max(self.stream_timeout_s, self.timeout_s) + 5.0,
        )

    async def catalog(self) -> dict[str, Any]:
        """Ask the module which models it can answer with."""
        return await self._execute_sync("llm.catalog", {})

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


def _prompt_from_messages(messages: Sequence[Message]) -> str:
    """Turn chat messages into the single prompt the E03 `llm.complete` takes."""
    lines = [f"{message.role}: {message.content}" for message in messages]
    return "\n\n".join(lines)[:32000]


def _usage_from_block(block: Any) -> Usage:
    if not isinstance(block, dict):
        return Usage()

    def _count(key: str) -> int:
        value = block.get(key, 0)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return 0
        return int(value)

    raw_cost = block.get("cost_usd", 0.0)
    cost = (
        float(raw_cost)
        if isinstance(raw_cost, (int, float)) and not isinstance(raw_cost, bool)
        else 0.0
    )
    return Usage(
        prompt_tokens=_count("tokens_in"),
        completion_tokens=_count("tokens_out"),
        cost_usd=cost,
    )


class ModuleLLMProvider(LLMProvider):
    """Chat provider that calls the E03 LLM module over its HTTP contract.

    It gives the central chat path the same `stream`/`complete` interface as a
    local provider, so E03 can own model routing (ADR-028) while the module
    still runs on its own.
    """

    name = "e03"
    is_local = True

    def __init__(self, adapter: LLMAdapter, model: str = "") -> None:
        super().__init__(model)
        self.adapter = adapter

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        del temperature, max_tokens
        try:
            output = await self.adapter.complete_prompt(
                _prompt_from_messages(messages), model=self.model or None
            )
        except (ModuleDisabled, ModuleUnavailable) as exc:
            raise ProviderError(
                str(exc), provider=self.name, retryable=isinstance(exc, ModuleUnavailable)
            ) from exc
        usage = _usage_from_block(output.get("usage"))
        self.last_usage = usage
        return Completion(
            text=str(output.get("text", "")),
            model=str(output.get("model") or self.model or self.name),
            provider=self.name,
            usage=usage,
        )

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        del temperature, max_tokens
        prompt = _prompt_from_messages(messages)
        emitted = False
        final_text = ""
        try:
            async for event in self.adapter.stream_complete(prompt, model=self.model or None):
                kind = event.get("type")
                if kind == "delta":
                    delta = event.get("delta")
                    if isinstance(delta, str) and delta:
                        emitted = True
                        yield delta
                elif kind == "error":
                    raw = event.get("error")
                    detail = raw.get("message") if isinstance(raw, dict) else None
                    raise ProviderError(
                        str(detail) if detail else "the model module failed",
                        provider=self.name,
                        retryable=False,
                    )
                elif kind == "done":
                    output = event.get("output")
                    if isinstance(output, dict):
                        final_text = str(output.get("text") or final_text)
                    usage_block = event.get("usage")
                    if usage_block is None and isinstance(output, dict):
                        usage_block = output.get("usage")
                    self.last_usage = _usage_from_block(usage_block)
        except (ModuleDisabled, ModuleUnavailable) as exc:
            raise ProviderError(
                str(exc), provider=self.name, retryable=isinstance(exc, ModuleUnavailable)
            ) from exc
        if not emitted and final_text:
            yield final_text

    async def available_models(self) -> list[str]:
        try:
            output = await self.adapter.catalog()
        except Exception:
            return [self.model] if self.model else []
        raw = output.get("models")
        models: list[str] = []
        if isinstance(raw, list):
            for item in raw:
                if isinstance(item, str):
                    models.append(item)
                elif isinstance(item, dict):
                    name = item.get("name") or item.get("model") or item.get("id")
                    if isinstance(name, str) and name not in models:
                        models.append(name)
        return models or ([self.model] if self.model else [])


__all__ = ["LLMAdapter", "ModuleLLMProvider"]
