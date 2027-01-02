"""One network switch gates every outbound call."""

from __future__ import annotations

import asyncio
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from core.config import Settings
from llm import build_router
from memory import HashingEmbedder
from research.devpilot_adapter import M12Adapter, is_enabled

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str) -> Any:
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"skylar_{name}", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_router_blocks_ollama_without_network() -> None:
    blocked = build_router(Settings(provider="ollama", model="llama3.2:1b"))
    assert blocked.name == "fake"
    allowed = build_router(Settings(provider="ollama", model="llama3.2:1b", network_allowed=True))
    assert allowed.name == "ollama"


def test_embeddings_use_hashing_without_network(
    monkeypatch: pytest.MonkeyPatch, settings_factory: Any
) -> None:
    import skylar_api.main as main_module

    calls: list[str] = []

    def fake_embedder(*args: object, **kwargs: object) -> Any:
        calls.append("ollama")
        return HashingEmbedder()

    monkeypatch.setattr(main_module, "OllamaEmbedder", fake_embedder)
    main_module.create_app(settings_factory(embedding_provider="ollama", network_allowed=False))
    assert calls == []
    main_module.create_app(settings_factory(embedding_provider="ollama", network_allowed=True))
    assert calls == ["ollama"]


def test_module_adapter_is_gated_by_network() -> None:
    assert M12Adapter(settings=Settings(use_module_m12=True)).enabled is False
    assert M12Adapter(settings=Settings(use_module_m12=True, network_allowed=True)).enabled is True
    assert is_enabled(env={"USE_MODULE_M12": "1", "SKYLAR_NETWORK_ALLOWED": "0"}) is False


def test_security_audits_are_skipped_without_network(monkeypatch: pytest.MonkeyPatch) -> None:
    tasks = _load("tasks")
    calls: list[str] = []
    monkeypatch.setattr(tasks, "execute", lambda label, command, **kw: calls.append(label) or True)
    monkeypatch.setattr(tasks.shutil, "which", lambda name: "npm")

    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "0")
    assert tasks.security() is True
    assert calls == []

    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "1")
    assert tasks.security() is True
    assert calls == ["pip-audit", "npm audit"]


def test_clean_check_frontend_checks_are_skipped_without_network(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clean_check = _load("clean_check")
    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "0")
    assert clean_check.network_allowed() is False
    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "1")
    assert clean_check.network_allowed() is True


def test_module_update_check_is_skipped_without_network(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    updates = _load("module_updates")
    calls: list[list[str]] = []
    monkeypatch.setattr(updates, "module_repos", lambda root=None: [Path("mod")])
    monkeypatch.setattr(
        updates.subprocess,
        "run",
        lambda command, **kw: calls.append(command) or SimpleNamespace(returncode=0),
    )

    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "0")
    assert updates.main() == 0
    assert calls == []

    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "1")
    assert updates.main() == 0
    assert calls and calls[0][-1] == "--dry-run"


def test_doctor_skips_network_checks_without_network(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    import httpx

    def fail(*args: object, **kwargs: object) -> Any:
        raise AssertionError("doctor used the network")

    monkeypatch.setattr(httpx, "AsyncClient", fail)
    monkeypatch.setenv("SKYLAR_DATABASE", str(tmp_path / "doctor.db"))
    monkeypatch.setenv("SKYLAR_ACCESS_TOKEN", "test-token-0123456789abcdef0123")
    monkeypatch.setenv("SKYLAR_PROVIDER", "fake")
    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "0")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    doctor = _load("doctor")
    assert asyncio.run(doctor.main()) == 0
    out = capsys.readouterr().out
    assert out.count("skipped (network disabled)") == 3
    assert "[PASS] llm module - skipped (network disabled)" in out


def test_doctor_reports_module_capability_contract(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    import httpx

    from skylar_api.adapters import devpilot

    class FakeResponse:
        status_code = 200

    class FakeClient:
        async def __aenter__(self) -> FakeClient:
            return self

        async def __aexit__(self, *args: object) -> bool:
            return False

        async def get(self, *args: object, **kwargs: object) -> FakeResponse:
            return FakeResponse()

    class FakeAdapter:
        def __init__(self, **kwargs: object) -> None:
            self.enabled = True

        async def health(self) -> dict[str, object]:
            return {"version": "0.1.0"}

        async def capabilities(self) -> dict[str, object]:
            return {"contract": {"major": 1}}

    monkeypatch.setattr(httpx, "AsyncClient", lambda *a, **k: FakeClient())
    monkeypatch.setattr(devpilot, "M12Adapter", FakeAdapter)
    monkeypatch.setenv("SKYLAR_DATABASE", str(tmp_path / "doctor.db"))
    monkeypatch.setenv("SKYLAR_ACCESS_TOKEN", "test-token-0123456789abcdef0123")
    monkeypatch.setenv("SKYLAR_PROVIDER", "fake")
    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "1")
    monkeypatch.setenv("USE_MODULE_M12", "1")
    monkeypatch.setenv("USE_MODULE_LLM", "0")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    doctor = _load("doctor")
    assert asyncio.run(doctor.main()) == 0
    out = capsys.readouterr().out
    assert "m12 capabilities" in out
    assert "contract major 1" in out


def test_doctor_reports_llm_module_capability_contract(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    import httpx

    from skylar_api.adapters import llm

    class FakeResponse:
        status_code = 200

    class FakeClient:
        async def __aenter__(self) -> FakeClient:
            return self

        async def __aexit__(self, *args: object) -> bool:
            return False

        async def get(self, *args: object, **kwargs: object) -> FakeResponse:
            return FakeResponse()

    class FakeAdapter:
        def __init__(self, **kwargs: object) -> None:
            self.enabled = True

        async def health(self) -> dict[str, object]:
            return {"version": "0.1.0"}

        async def capabilities(self) -> dict[str, object]:
            return {"contract": {"major": 1}}

    monkeypatch.setattr(httpx, "AsyncClient", lambda *a, **k: FakeClient())
    monkeypatch.setattr(llm, "LLMAdapter", FakeAdapter)
    monkeypatch.setenv("SKYLAR_DATABASE", str(tmp_path / "doctor.db"))
    monkeypatch.setenv("SKYLAR_ACCESS_TOKEN", "test-token-0123456789abcdef0123")
    monkeypatch.setenv("SKYLAR_PROVIDER", "fake")
    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "1")
    monkeypatch.setenv("USE_MODULE_LLM", "1")
    monkeypatch.setenv("USE_MODULE_M12", "0")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    doctor = _load("doctor")
    assert asyncio.run(doctor.main()) == 0
    out = capsys.readouterr().out
    assert "[PASS] llm module - version 0.1.0, contract 1" in out
    assert "[PASS] llm capabilities - contract major 1" in out


def test_airgap_bundle_verify_detects_a_changed_file(tmp_path: Path) -> None:
    bundle = _load("airgap_bundle")
    target = tmp_path / "bundle"
    bundle.build(target)
    assert bundle.verify(target) == []
    tampered = target / "backend" / "pyproject.toml"
    if tampered.is_file():
        tampered.write_text("changed\n", encoding="utf-8")
        assert any("hash mismatch" in item for item in bundle.verify(target))
