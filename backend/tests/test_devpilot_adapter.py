"""Central adapter proof for the M12 DevPilot module."""

from __future__ import annotations

import httpx
import pytest

from core.config import Settings
from research.devpilot_adapter import (
    M12Adapter,
    ModuleDisabled,
    ModuleUnavailable,
    is_enabled,
)


class FakeResponse:
    def __init__(self, status_code: int, body: object, text: str = "") -> None:
        self.status_code = status_code
        self._body = body
        self.text = text

    def json(self) -> object:
        return self._body


class FakeClient:
    def __init__(
        self,
        *,
        status_code: int = 200,
        body: object = None,
        exc: Exception | None = None,
    ) -> None:
        self.status_code = status_code
        self.body = {} if body is None else body
        self.exc = exc
        self.calls: list[dict[str, object]] = []

    async def request(
        self,
        method: str,
        url: str,
        *,
        json: object = None,
        headers: dict[str, str] | None = None,
        timeout: float | None = None,
    ) -> FakeResponse:
        self.calls.append(
            {"method": method, "url": url, "json": json, "headers": headers, "timeout": timeout}
        )
        if self.exc is not None:
            raise self.exc
        return FakeResponse(self.status_code, self.body)


@pytest.mark.asyncio
async def test_adapter_is_disabled_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    # A local backend/.env must not turn the adapter on for this default check.
    monkeypatch.setenv("USE_MODULE_M12", "0")
    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "0")
    adapter = M12Adapter()
    assert adapter.enabled is False
    assert is_enabled() is False
    with pytest.raises(ModuleDisabled):
        await adapter.health()


@pytest.mark.asyncio
async def test_adapter_enabled_by_env() -> None:
    adapter = M12Adapter(env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"})
    assert adapter.enabled is True
    assert is_enabled(env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}) is True


@pytest.mark.asyncio
async def test_adapter_enabled_by_settings(tmp_path) -> None:
    settings = Settings(
        use_module_m12=True,
        network_allowed=True,
        m12_base_url="http://example.test",
        m12_token="tok",
        module_token_dir=tmp_path / "tokens",
    )
    adapter = M12Adapter(settings=settings)
    assert adapter.enabled is True
    assert adapter.base_url == "http://example.test"
    assert adapter.token == "tok"


@pytest.mark.asyncio
async def test_health_sends_token_and_returns_body() -> None:
    client = FakeClient(body={"status": "ok"})
    adapter = M12Adapter(
        env={
            "USE_MODULE_M12": "1",
            "SKYLAR_NETWORK_ALLOWED": "1",
            "SKYLAR_MODULE_M12_TOKEN": "secret-token",
        },
        client=client,
    )
    result = await adapter.health()
    assert result == {"status": "ok"}
    assert len(client.calls) == 1
    call = client.calls[0]
    assert call["method"] == "GET"
    assert call["url"] == "http://127.0.0.1:8823/health"
    assert call["headers"]["Authorization"] == "Bearer secret-token"


@pytest.mark.asyncio
async def test_disabled_adapter_does_not_call_client(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("USE_MODULE_M12", "0")
    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "0")
    client = FakeClient(body={"status": "ok"})
    adapter = M12Adapter(client=client)
    with pytest.raises(ModuleDisabled):
        await adapter.health()
    assert client.calls == []


@pytest.mark.asyncio
async def test_module_down_raises_503() -> None:
    client = FakeClient(exc=httpx.ConnectError("boom"))
    adapter = M12Adapter(env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}, client=client)
    with pytest.raises(ModuleUnavailable) as exc_info:
        await adapter.health()
    assert exc_info.value.status_code == 503


@pytest.mark.asyncio
async def test_http_error_status_preserved() -> None:
    client = FakeClient(status_code=401, body={"error": "unauthorized"})
    adapter = M12Adapter(env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}, client=client)
    with pytest.raises(ModuleUnavailable) as exc_info:
        await adapter.health()
    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_scan_generates_idempotency_key() -> None:
    client = FakeClient(body={"run_id": "run-1", "finding_count": 2})
    adapter = M12Adapter(env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}, client=client)
    result = await adapter.scan("sample", label="other")
    assert result["run_id"] == "run-1"
    call = client.calls[0]
    assert call["method"] == "POST"
    assert call["url"].endswith("/v1/execute")
    body = call["json"]
    assert body["capability"] == "repo.scan"
    assert body["input"] == {"repo": "sample", "label": "other"}
    assert body["mode"] == "async"
    assert "Idempotency-Key" in call["headers"]

    changed_client = FakeClient(body={"run_id": "run-2", "finding_count": 1})
    changed_adapter = M12Adapter(
        env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}, client=changed_client
    )
    await changed_adapter.scan("sample", changed_only=True)
    assert changed_client.calls[0]["json"]["input"] == {"repo": "sample", "changed_only": True}


@pytest.mark.asyncio
async def test_start_scan_and_task_control() -> None:
    class ControlClient(FakeClient):
        async def request(
            self,
            method: str,
            url: str,
            *,
            json: object = None,
            headers: dict[str, str] | None = None,
            timeout: float | None = None,
        ) -> FakeResponse:
            self.calls.append({"method": method, "url": url, "json": json})
            if url.endswith("/v1/execute"):
                return FakeResponse(202, {"status": "accepted", "task_id": "tsk_1"})
            if url.endswith("/v1/status/tsk_1"):
                return FakeResponse(200, {"task_id": "tsk_1", "status": "running"})
            return FakeResponse(202, {"task_id": "tsk_1", "status": "cancelling"})

    client = ControlClient()
    adapter = M12Adapter(env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}, client=client)
    started = await adapter.start_scan("sample")
    assert started["task_id"] == "tsk_1"
    assert (await adapter.task_status("tsk_1"))["status"] == "running"
    assert (await adapter.cancel_task("tsk_1"))["status"] == "cancelling"
    assert client.calls[1]["url"].endswith("/v1/status/tsk_1")
    assert client.calls[2]["url"].endswith("/v1/tasks/tsk_1/cancel")


@pytest.mark.asyncio
async def test_scan_and_compare_wait_for_async_tasks() -> None:
    class PollClient(FakeClient):
        async def request(
            self,
            method: str,
            url: str,
            *,
            json: object = None,
            headers: dict[str, str] | None = None,
            timeout: float | None = None,
        ) -> FakeResponse:
            if url.endswith("/v1/execute"):
                return FakeResponse(202, {"status": "accepted", "task_id": "tsk_1"})
            return FakeResponse(200, {"status": "succeeded", "output": {"run_id": "run-1"}})

    adapter = M12Adapter(
        env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}, client=PollClient()
    )
    assert (await adapter.scan("sample"))["run_id"] == "run-1"
    assert (await adapter.compare("a", "b"))["run_id"] == "run-1"


@pytest.mark.asyncio
async def test_capabilities_and_execute() -> None:
    client = FakeClient(body={"capabilities": []})
    adapter = M12Adapter(env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}, client=client)
    result = await adapter.capabilities()
    assert result == {"capabilities": []}

    client2 = FakeClient(body={"ok": True})
    adapter2 = M12Adapter(
        env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}, client=client2
    )
    result2 = await adapter2.execute("contract.check", {"repo": "sample"})
    assert result2 == {"ok": True}
    assert client2.calls[0]["json"]["capability"] == "contract.check"


@pytest.mark.asyncio
async def test_server_error_mapped_to_503() -> None:
    client = FakeClient(status_code=500, body={"error": "boom"})
    adapter = M12Adapter(env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "1"}, client=client)
    with pytest.raises(ModuleUnavailable) as exc_info:
        await adapter.contract_check("sample")
    assert exc_info.value.status_code == 503
