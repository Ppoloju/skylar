"""Generic HTTP route for calling any enabled registry module capability."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import pytest
import yaml
from fastapi.testclient import TestClient
from support import AUTH, FakeClient, FakeResponse, module_record, module_registry, prepare_database

from skylar_api.main import create_app
from skylar_api.modules.router import ModuleCallError, ModuleRouter, ModuleUnavailableError

TOKEN_HASH = "a" * 64


def _module(module_id: str, *, scopes: list[str], enabled: bool = True) -> dict[str, Any]:
    return {
        "id": module_id,
        "repo": f"skylar-module-{module_id}",
        "version": "0.1.0",
        "contract": ">=1.0 <2.0",
        "enabled": enabled,
        "transport": "http",
        "base_url": "http://127.0.0.1:8801",
        "auth": {
            "token_env": f"SKYLAR_MODULE_{module_id.upper()}_TOKEN",
            "token_hash": TOKEN_HASH,
            "scopes": scopes,
        },
    }


class _RouterStub:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []
        self.error: Exception | None = None

    async def execute(
        self,
        module_id: str,
        capability: str,
        input: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        self.calls.append(
            {"module_id": module_id, "capability": capability, "input": input, **kwargs}
        )
        if self.error is not None:
            raise self.error
        return {"status": "succeeded", "capability": capability, "output": {"ok": True}}

    async def task_status(self, module_id: str, task_id: str) -> dict[str, Any]:
        self.calls.append({"module_id": module_id, "task_id": task_id})
        if self.error is not None:
            raise self.error
        return {"task_id": task_id, "status": "succeeded", "output": {"ok": True}}


def _make_app(
    settings_factory: Any,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    modules: list[dict[str, Any]],
) -> tuple[Any, _RouterStub]:
    path = tmp_path / "modules.yaml"
    path.write_text(
        yaml.safe_dump({"version": 1, "modules": modules}, sort_keys=False),
        encoding="utf-8",
    )
    monkeypatch.setattr("skylar_api.modules.registry.REGISTRY_PATH", path)
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings)
    stub = _RouterStub()
    app.state.module_router = stub
    return app, stub


def test_generic_execute_unknown_module_returns_404(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, stub = _make_app(settings_factory, tmp_path, monkeypatch, [])
    client = TestClient(app, headers=AUTH)
    response = client.post(
        "/api/modules/missing/execute", json={"capability": "x.read", "input": {}}
    )
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"
    assert stub.calls == []


def test_generic_execute_denies_missing_scope_and_hides_input(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, stub = _make_app(
        settings_factory,
        tmp_path,
        monkeypatch,
        [_module("llm", scopes=["llm.complete"])],
    )
    client = TestClient(app, headers=AUTH)
    response = client.post(
        "/api/modules/llm/execute",
        json={"capability": "llm.embed", "input": {"secret": "private words"}},
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"
    assert "llm.embed" in response.json()["error"]["message"]
    assert "private words" not in response.text
    assert stub.calls == []
    events = client.get("/api/audit").json()["events"]
    assert any(
        event["tool"] == "module.llm.authorization"
        and event["state"] == "denied"
        and event["inputs_summary"] == "llm.embed"
        for event in events
    )
    assert "private words" not in str(events)


def test_generic_execute_forwards_arguments_and_returns_output(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, stub = _make_app(
        settings_factory,
        tmp_path,
        monkeypatch,
        [_module("m12", scopes=["repo.scan"])],
    )
    client = TestClient(app, headers=AUTH)
    response = client.post(
        "/api/modules/m12/execute",
        json={
            "capability": "repo.scan",
            "input": {"repo": "sample"},
            "mode": "async",
            "request_id": "req-1",
            "context": {"origin": "typed"},
        },
        headers={"Idempotency-Key": "idem-1"},
    )
    assert response.status_code == 200
    assert response.json() == {
        "status": "succeeded",
        "capability": "repo.scan",
        "output": {"ok": True},
    }
    call = stub.calls[0]
    assert call["module_id"] == "m12"
    assert call["capability"] == "repo.scan"
    assert call["input"] == {"repo": "sample"}
    assert call["mode"] == "async"
    assert call["request_id"] == "req-1"
    assert call["idempotency_key"] == "idem-1"
    assert call["context"] == {"origin": "typed"}


def test_generic_execute_rejects_unknown_fields_and_bad_capability(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, _stub = _make_app(
        settings_factory,
        tmp_path,
        monkeypatch,
        [_module("m12", scopes=["repo.scan"])],
    )
    client = TestClient(app, headers=AUTH)
    extra = client.post(
        "/api/modules/m12/execute",
        json={"capability": "repo.scan", "input": {}, "extra": 1},
    )
    assert extra.status_code == 400
    bad = client.post(
        "/api/modules/m12/execute",
        json={"capability": "Bad Name", "input": {}},
    )
    assert bad.status_code == 400


def test_generic_execute_disabled_module_returns_503(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, stub = _make_app(
        settings_factory,
        tmp_path,
        monkeypatch,
        [_module("m12", scopes=["repo.scan"], enabled=False)],
    )
    client = TestClient(app, headers=AUTH)
    response = client.post(
        "/api/modules/m12/execute", json={"capability": "repo.scan", "input": {}}
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "unavailable"
    assert stub.calls == []


def test_generic_execute_maps_router_errors(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, stub = _make_app(
        settings_factory,
        tmp_path,
        monkeypatch,
        [_module("m12", scopes=["repo.scan"])],
    )
    client = TestClient(app, headers=AUTH)
    stub.error = ModuleUnavailableError("module down")
    unavailable = client.post(
        "/api/modules/m12/execute", json={"capability": "repo.scan", "input": {}}
    )
    assert unavailable.status_code == 503
    stub.error = ModuleCallError("module error 400: bad input")
    failed = client.post("/api/modules/m12/execute", json={"capability": "repo.scan", "input": {}})
    assert failed.status_code == 502
    assert failed.json()["error"]["code"] == "bad_gateway"


def test_generic_task_status_route(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, stub = _make_app(
        settings_factory,
        tmp_path,
        monkeypatch,
        [_module("m12", scopes=["repo.scan"])],
    )
    client = TestClient(app, headers=AUTH)
    response = client.get("/api/modules/m12/status/task-1")
    assert response.status_code == 200
    assert response.json()["task_id"] == "task-1"
    assert response.json()["status"] == "succeeded"
    assert stub.calls[0] == {"module_id": "m12", "task_id": "task-1"}
    stub.error = ModuleUnavailableError("module down")
    down = client.get("/api/modules/m12/status/task-1")
    assert down.status_code == 503
    missing = client.get("/api/modules/missing/status/task-1")
    assert missing.status_code == 404


def test_router_task_status_reads_module_endpoint() -> None:
    reg = module_registry(module_record("m1", "http://127.0.0.1:8810"))
    client = FakeClient(
        {"http://127.0.0.1:8810/v1/status/t1": FakeResponse(200, {"status": "succeeded"})}
    )
    router = ModuleRouter(reg, client=client, token="tok")
    result = asyncio.run(router.task_status("m1", "t1"))
    assert result == {"status": "succeeded"}
    with pytest.raises(ModuleCallError, match="unknown module"):
        asyncio.run(router.task_status("missing", "t1"))
