"""Central gateway scope checks for configured modules."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import PROJECT_ROOT
from skylar_api.main import create_app
from skylar_api.modules.authorization import ModuleScopeDenied, authorize_module_scope
from skylar_api.modules.registry import REGISTRY_PATH, load_registry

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


def _write_registry(tmp_path: Path, modules: list[dict[str, Any]]) -> Path:
    path = tmp_path / "modules.yaml"
    path.write_text(
        yaml.safe_dump({"version": 1, "modules": modules}, sort_keys=False),
        encoding="utf-8",
    )
    return path


class _FakeLLM:
    def __init__(self, settings: object = None, **kwargs: object) -> None:
        del settings, kwargs
        self.enabled = True

    async def health(self) -> dict[str, object]:
        return {"status": "ok", "version": "0.1.0", "service": "skylar-module-llm"}

    async def capabilities(self) -> dict[str, object]:
        return {"capabilities": [{"name": "llm.complete"}]}

    async def stream_complete(self, prompt: str, *, model=None, request_id=None):
        yield {"type": "started", "request_id": request_id, "task_id": None}
        yield {"type": "done", "task_id": "t1", "output": {"text": prompt}}


class _FakeM12:
    def __init__(self, settings: object = None, **kwargs: object) -> None:
        del settings, kwargs
        self.enabled = True

    async def health(self) -> dict[str, object]:
        return {"status": "ok", "version": "0.1.0"}

    async def capabilities(self) -> dict[str, object]:
        return {"capabilities": [{"name": "repo.scan"}]}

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
        del label, idempotency_key, changed_only, base_commit, head_commit
        return {"run_id": "run-auth", "repo": repo, "finding_count": 0}

    async def report(self, run_id: str, *, format: str = "json") -> dict[str, object]:
        raise AssertionError(f"report should not be called: {run_id} {format}")


def _make_app(
    settings_factory: Any,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    modules: list[dict[str, Any]],
    *,
    use_module_llm: bool = True,
    use_module_m12: bool = True,
):
    import skylar_api.main as main_module

    path = _write_registry(tmp_path, modules)
    monkeypatch.setattr("skylar_api.modules.registry.REGISTRY_PATH", path)
    monkeypatch.setattr(main_module, "LLMAdapter", _FakeLLM)
    monkeypatch.setattr(main_module, "M12Adapter", _FakeM12)
    settings = settings_factory(
        use_module_llm=use_module_llm,
        use_module_m12=use_module_m12,
        network_allowed=True,
    )
    asyncio.run(prepare_database(settings.db_url))
    return create_app(settings)


def test_module_scope_policy_unit(tmp_path: Path) -> None:
    path = _write_registry(
        tmp_path,
        [
            _module("m12", scopes=["repo.scan"]),
            _module("disabled", scopes=["x.read"], enabled=False),
        ],
    )
    registry = load_registry(path, skylar_home=tmp_path)

    authorize_module_scope(registry, "m12", "repo.scan")
    authorize_module_scope(registry, "unregistered", "anything.read")
    with pytest.raises(ModuleScopeDenied, match=r"missing from auth\.scopes"):
        authorize_module_scope(registry, "m12", "repo.report")
    with pytest.raises(ModuleScopeDenied, match="registry record is disabled"):
        authorize_module_scope(registry, "disabled", "x.read")


def test_live_registry_enables_llm_and_m12_with_scopes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SKYLAR_MODULE_LLM_TOKEN_HASH", "a" * 64)
    monkeypatch.setenv("SKYLAR_MODULE_M12_TOKEN_HASH", "b" * 64)
    registry = load_registry(REGISTRY_PATH, skylar_home=PROJECT_ROOT.parent)
    llm = registry.get("llm")
    m12 = registry.get("m12")
    assert llm is not None and m12 is not None
    assert llm.enabled is True and m12.enabled is True
    assert llm.base_url == "http://127.0.0.1:8801"
    assert m12.base_url == "http://127.0.0.1:8823"
    assert llm.auth.token_env == "SKYLAR_MODULE_LLM_TOKEN"
    assert m12.auth.token_env == "SKYLAR_MODULE_M12_TOKEN"
    assert llm.auth.token_hash == "a" * 64
    assert m12.auth.token_hash == "b" * 64
    assert set(llm.auth.scopes) == {
        "llm.complete",
        "llm.route",
        "llm.catalog",
        "llm.embed",
        "llm.batch",
        "llm.reset",
    }
    assert set(m12.auth.scopes) == {
        "repo.scan",
        "repo.report",
        "repo.compare",
        "session.analyse",
        "repo.next",
        "contract.check",
    }
    assert llm.start is not None and m12.start is not None
    assert llm.start.working_dir.name == "skylar-module-llm"
    assert m12.start.working_dir.name == "skylar-module-software-engineering"
    authorize_module_scope(registry, "llm", "llm.complete")
    authorize_module_scope(registry, "m12", "repo.scan")
    with pytest.raises(ModuleScopeDenied):
        authorize_module_scope(registry, "llm", "repo.scan")


def test_gateway_enforces_registry_scopes_for_llm_and_m12(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app = _make_app(
        settings_factory,
        tmp_path,
        monkeypatch,
        [
            _module("llm", scopes=["llm.catalog"]),
            _module("m12", scopes=["repo.scan"]),
        ],
    )
    client = TestClient(app, headers=AUTH)

    assert client.get("/api/modules/llm/health").status_code == 200
    assert client.get("/api/modules/m12/health").status_code == 200

    allowed = client.post("/api/modules/m12/scan", json={"repo": "sample"})
    assert allowed.status_code == 200
    assert allowed.json()["run_id"] == "run-auth"

    denied_report = client.post("/api/modules/m12/report", json={"run_id": "run-auth"})
    assert denied_report.status_code == 403
    assert denied_report.json()["error"]["code"] == "forbidden"
    assert "repo.report" in denied_report.json()["error"]["message"]

    denied_stream = client.post(
        "/api/modules/llm/complete/stream", json={"prompt": "private prompt words"}
    )
    assert denied_stream.status_code == 403
    assert denied_stream.json()["error"]["code"] == "forbidden"
    assert "llm.complete" in denied_stream.json()["error"]["message"]
    assert "private prompt words" not in denied_stream.text

    events = client.get("/api/audit").json()["events"]
    assert any(
        event["tool"] == "module.m12.authorization"
        and event["state"] == "denied"
        and event["inputs_summary"] == "repo.report"
        for event in events
    )
    assert any(
        event["tool"] == "module.llm.authorization"
        and event["state"] == "denied"
        and event["inputs_summary"] == "llm.complete"
        for event in events
    )
    dumped = json.dumps(events)
    assert "private prompt words" not in dumped
    assert TOKEN_HASH not in dumped


def test_gateway_enforces_disabled_registry_records(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app = _make_app(
        settings_factory,
        tmp_path,
        monkeypatch,
        [_module("m12", scopes=["repo.scan"], enabled=False)],
        use_module_llm=False,
    )
    client = TestClient(app, headers=AUTH)
    denied = client.post("/api/modules/m12/scan", json={"repo": "sample"})
    assert denied.status_code == 403
    assert denied.json()["error"]["code"] == "forbidden"
    assert "disabled" in denied.json()["error"]["message"]


def test_gateway_allows_configured_llm_scope_and_audits_without_prompt(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app = _make_app(
        settings_factory,
        tmp_path,
        monkeypatch,
        [_module("llm", scopes=["llm.complete"])],
        use_module_m12=False,
    )
    client = TestClient(app, headers=AUTH)
    with client.stream(
        "POST",
        "/api/modules/llm/complete/stream",
        json={"prompt": "private prompt words", "model": "llama3.2:1b"},
    ) as response:
        assert response.status_code == 200
        body = "".join(response.iter_text())
    events = [json.loads(line[6:]) for line in body.splitlines() if line.startswith("data: ")]
    assert [event["type"] for event in events] == ["started", "done"]

    audit = client.get("/api/audit").json()["events"]
    assert any(
        event["tool"] == "module.llm.stream"
        and event["state"] == "ok"
        and event["inputs_summary"] == "llama3.2:1b"
        for event in audit
    )
    dumped = json.dumps(audit)
    assert "private prompt words" not in dumped
    assert TOKEN_HASH not in dumped
