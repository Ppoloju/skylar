"""Central route that exposes the M12 adapter behind its feature flag."""

from __future__ import annotations

import asyncio
import json

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from skylar_api.main import create_app


class _FakeAdapter:
    def __init__(self, settings=None, **kwargs) -> None:
        self.enabled = True

    async def health(self) -> dict[str, object]:
        return {"status": "ok"}

    async def scan(
        self,
        repo: str,
        *,
        label: str | None = None,
        idempotency_key: str | None = None,
        changed_only: bool = False,
        base_commit: str | None = None,
        head_commit: str | None = None,
    ) -> dict[str, object]:
        return {
            "run_id": "run-1",
            "repo": repo,
            "label": label,
            "finding_count": 1,
            "base_commit": base_commit,
            "head_commit": head_commit,
        }

    async def start_scan(
        self,
        repo: str,
        *,
        label: str | None = None,
        idempotency_key: str | None = None,
        changed_only: bool = False,
        base_commit: str | None = None,
        head_commit: str | None = None,
    ) -> dict[str, object]:
        return {
            "status": "accepted",
            "task_id": "tsk-1",
            "capability": "repo.scan",
            "base_commit": base_commit,
            "head_commit": head_commit,
        }

    async def task_status(self, task_id: str) -> dict[str, object]:
        return {
            "task_id": task_id,
            "status": "succeeded",
            "output": {"run_id": "run-2", "repo": "sample", "finding_count": 2},
        }

    async def cancel_task(self, task_id: str) -> dict[str, object]:
        return {"task_id": task_id, "status": "cancelling"}

    async def stream_execute(
        self,
        capability: str,
        input: dict[str, object] | None = None,
        *,
        idempotency_key: str | None = None,
        request_id: str | None = None,
    ):
        yield {"type": "started", "request_id": "req-1", "task_id": "tsk-1"}
        yield {"type": "delta", "task_id": "tsk-1", "delta": "scanned 1/2"}
        yield {
            "type": "done",
            "task_id": "tsk-1",
            "output": {
                "run_id": "run-3",
                "repo": (input or {}).get("repo"),
                "key": idempotency_key,
            },
        }

    async def report(self, run_id: str, *, format: str = "json") -> dict[str, object]:
        return {"run_id": run_id, "format": format, "report": {"ok": True}}

    async def compare(self, base_run_id: str, head_run_id: str) -> dict[str, object]:
        return {
            "base_run_id": base_run_id,
            "head_run_id": head_run_id,
            "counts": {"new": 0, "resolved": 0, "persistent": 0},
        }


@pytest.mark.asyncio
async def test_m12_health_disabled_by_default(settings_factory) -> None:
    settings = settings_factory()
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)
    response = client.get("/api/modules/m12/health")
    assert response.status_code == 200
    assert response.json() == {"enabled": False, "status": "disabled"}


@pytest.mark.asyncio
async def test_m12_scan_disabled_returns_clean_503(settings_factory) -> None:
    settings = settings_factory()
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)
    response = client.post("/api/modules/m12/scan", json={"repo": "sample"})
    assert response.status_code == 503
    body = response.json()
    assert body["error"]["code"] == "unavailable"


@pytest.mark.asyncio
async def test_m12_health_and_scan_enabled_proxy(
    monkeypatch: pytest.MonkeyPatch, settings_factory
) -> None:
    import skylar_api.main as main_module

    monkeypatch.setattr(main_module, "M12Adapter", _FakeAdapter)
    settings = settings_factory(use_module_m12=True, network_allowed=True)
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)

    health = client.get("/api/modules/m12/health")
    assert health.status_code == 200
    assert health.json()["enabled"] is True
    assert health.json()["health"] == {"status": "ok"}

    scan = client.post(
        "/api/modules/m12/scan",
        json={"repo": "sample", "label": "other", "changed_only": True},
    )
    assert scan.status_code == 200
    expected = {
        "run_id": "run-1",
        "repo": "sample",
        "label": "other",
        "finding_count": 1,
        "base_commit": None,
        "head_commit": None,
    }
    assert scan.json() == expected
    ranged = client.post(
        "/api/modules/m12/scan",
        json={
            "repo": "sample",
            "changed_only": True,
            "base_commit": "HEAD~1",
            "head_commit": "HEAD",
        },
    )
    assert ranged.status_code == 200
    assert ranged.json()["base_commit"] == "HEAD~1"
    assert ranged.json()["head_commit"] == "HEAD"
    bad_range = client.post(
        "/api/modules/m12/scan", json={"repo": "sample", "base_commit": "HEAD~1"}
    )
    assert bad_range.status_code == 400
    assert bad_range.json()["error"]["code"] == "invalid_request"

    runs = client.get("/api/modules/m12/runs")
    assert runs.status_code == 200
    history = runs.json()["runs"]
    assert history and history[0]["run_id"] == "run-1"
    assert history[0]["repo"] == "sample"
    assert history[0]["finding_count"] == 1

    started = client.post("/api/modules/m12/scan/start", json={"repo": "sample"})
    assert started.status_code == 200
    assert started.json()["task_id"] == "tsk-1"

    status = client.get("/api/modules/m12/tasks/tsk-1")
    assert status.status_code == 200
    assert status.json()["output"]["run_id"] == "run-2"
    history = client.get("/api/modules/m12/runs").json()["runs"]
    assert history[0]["run_id"] == "run-2"
    assert history[0]["finding_count"] == 2

    cancel = client.post("/api/modules/m12/tasks/tsk-1/cancel")
    assert cancel.status_code == 200
    assert cancel.json()["status"] == "cancelling"

    report = client.post("/api/modules/m12/report", json={"run_id": "run-1", "format": "markdown"})
    assert report.status_code == 200
    assert report.json() == {
        "run_id": "run-1",
        "format": "markdown",
        "report": {"ok": True},
    }
    sarif = client.post("/api/modules/m12/report", json={"run_id": "run-1", "format": "sarif"})
    assert sarif.status_code == 200
    assert sarif.json()["format"] == "sarif"

    compare = client.post(
        "/api/modules/m12/compare",
        json={"base_run_id": "run-1", "head_run_id": "run-1"},
    )
    assert compare.status_code == 200
    assert compare.json()["base_run_id"] == "run-1"
    assert compare.json()["counts"]["new"] == 0


@pytest.mark.asyncio
async def test_m12_routes_are_gated_by_network_switch(settings_factory) -> None:
    settings = settings_factory(use_module_m12=True, network_allowed=False)
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)

    health = client.get("/api/modules/m12/health")
    assert health.json() == {"enabled": False, "status": "disabled"}

    scan = client.post("/api/modules/m12/scan", json={"repo": "sample"})
    assert scan.status_code == 503
    assert client.post("/api/modules/m12/scan/start", json={"repo": "sample"}).status_code == 503
    assert client.get("/api/modules/m12/tasks/tsk-1").status_code == 503
    assert client.post("/api/modules/m12/tasks/tsk-1/cancel").status_code == 503
    assert client.post("/api/modules/m12/scan/stream", json={"repo": "sample"}).status_code == 503


@pytest.mark.asyncio
async def test_m12_scan_stream_forwards_events(
    monkeypatch: pytest.MonkeyPatch, settings_factory
) -> None:
    import skylar_api.main as main_module

    monkeypatch.setattr(main_module, "M12Adapter", _FakeAdapter)
    settings = settings_factory(use_module_m12=True, network_allowed=True)
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)
    with client.stream(
        "POST",
        "/api/modules/m12/scan/stream",
        json={"repo": "sample"},
        headers={"Idempotency-Key": "key-1"},
    ) as response:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        body = "".join(response.iter_text())
    events = [json.loads(line[6:]) for line in body.splitlines() if line.startswith("data: ")]
    assert [event["type"] for event in events] == ["started", "delta", "done"]
    assert events[1]["delta"] == "scanned 1/2"
    assert events[2]["output"]["repo"] == "sample"
    assert events[2]["output"]["key"] == "key-1"
    runs = client.get("/api/modules/m12/runs").json()["runs"]
    assert runs[0]["run_id"] == "run-3"
    assert runs[0]["repo"] == "sample"
    audit = client.get("/api/audit").json()["events"]
    assert any(
        event.get("tool") == "module.m12.scan"
        and event.get("run_id") == "run-3"
        and event.get("state") == "ok"
        for event in audit
    )


@pytest.mark.asyncio
async def test_m12_scan_stream_sends_keepalive_heartbeat(
    monkeypatch: pytest.MonkeyPatch, settings_factory
) -> None:
    import skylar_api.main as main_module

    class SlowAdapter(_FakeAdapter):
        async def stream_execute(
            self,
            capability: str,
            input: dict[str, object] | None = None,
            *,
            idempotency_key: str | None = None,
            request_id: str | None = None,
        ):
            yield {"type": "started", "request_id": "req-1", "task_id": "tsk-1"}
            await asyncio.sleep(0.05)
            yield {
                "type": "done",
                "task_id": "tsk-1",
                "output": {"run_id": "run-heart", "repo": "sample", "finding_count": 0},
            }

    monkeypatch.setattr(main_module, "M12Adapter", SlowAdapter)
    monkeypatch.setattr(main_module, "STREAM_HEARTBEAT_S", 0.01)
    settings = settings_factory(use_module_m12=True, network_allowed=True)
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)
    with client.stream("POST", "/api/modules/m12/scan/stream", json={"repo": "sample"}) as response:
        assert response.status_code == 200
        body = "".join(response.iter_text())
    assert ": keepalive" in body
    events = [json.loads(line[6:]) for line in body.splitlines() if line.startswith("data: ")]
    assert [event["type"] for event in events] == ["started", "done"]


@pytest.mark.asyncio
async def test_relay_stream_cancels_module_task_on_disconnect() -> None:
    import skylar_api.main as main_module

    cancelled: list[str] = []

    class HangingAdapter(_FakeAdapter):
        async def stream_execute(
            self,
            capability: str,
            input: dict[str, object] | None = None,
            *,
            idempotency_key: str | None = None,
            request_id: str | None = None,
        ):
            yield {"type": "started", "request_id": "req-1", "task_id": "tsk-9"}
            await asyncio.Event().wait()

    async def cancel_task(task_id: str) -> None:
        cancelled.append(task_id)

    relay = main_module._relay_stream(
        HangingAdapter().stream_execute("repo.scan", {"repo": "sample"}),
        on_cancel=cancel_task,
    )
    first = await relay.__anext__()
    assert "started" in first
    await relay.aclose()
    for _ in range(50):
        if cancelled:
            break
        await asyncio.sleep(0.01)
    assert cancelled == ["tsk-9"]


@pytest.mark.asyncio
async def test_m12_stream_execute_passes_module_sse_through() -> None:
    import httpx

    from research.devpilot_adapter import M12Adapter

    seen: list[dict[str, object]] = []
    body = (
        'data: {"type": "started", "request_id": "r1", "task_id": "t1"}\n\n'
        'data: {"type": "delta", "task_id": "t1", "delta": "scanned"}\n\n'
        'data: {"type": "done", "task_id": "t1", "output": {"run_id": "run-9"}}\n\n'
    )

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(
            200, content=body.encode(), headers={"content-type": "text/event-stream"}
        )

    adapter = M12Adapter(
        enabled=True,
        base_url="http://127.0.0.1:8823",
        token="t",
        env={"SKYLAR_NETWORK_ALLOWED": "1"},
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )
    events = [event async for event in adapter.stream_execute("repo.scan", {"repo": "sample"})]
    assert [event["type"] for event in events] == ["started", "delta", "done"]
    assert seen[0]["mode"] == "stream"
    assert seen[0]["capability"] == "repo.scan"
    assert seen[0]["input"] == {"repo": "sample"}
    await adapter.client.aclose()
