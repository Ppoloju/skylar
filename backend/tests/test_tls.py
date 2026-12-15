"""Phase 12.3: HTTPS with a local certificate, so a phone browser allows the microphone."""

from __future__ import annotations

import asyncio
import importlib.util
import ssl
import threading
import time
from pathlib import Path
from typing import Any

import httpx
import pytest
import uvicorn
from support import AUTH, TOKEN, prepare_database

from core.config import Settings
from core.errors import ConfigError
from llm import FakeProvider
from skylar_api.main import create_app

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point `.env` loading and relative TLS paths at an empty folder."""
    monkeypatch.setattr("core.config.PROJECT_ROOT", tmp_path)
    return tmp_path


def _script(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(f"skylar_{name}", SCRIPTS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_tls_is_off_by_default(project: Path) -> None:
    settings = Settings.from_env(env={})

    assert settings.tls_cert is None
    assert settings.tls_key is None
    assert settings.tls_enabled is False


def test_a_certificate_without_its_key_is_refused(project: Path) -> None:
    cert = project / "cert.pem"
    cert.write_text("not a real certificate", encoding="utf-8")

    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"SKYLAR_TLS_CERT": str(cert)})

    message = str(caught.value)
    assert "SKYLAR_TLS_CERT" in message
    assert "SKYLAR_TLS_KEY" in message


@pytest.mark.parametrize("missing", ["SKYLAR_TLS_CERT", "SKYLAR_TLS_KEY"])
def test_tls_files_must_exist(project: Path, missing: str) -> None:
    present = project / "present.pem"
    present.write_text("x", encoding="utf-8")
    env = {
        "SKYLAR_TLS_CERT": str(present),
        "SKYLAR_TLS_KEY": str(present),
        missing: str(project / "absent.pem"),
    }

    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env=env)

    assert missing in str(caught.value)


def test_a_relative_tls_path_is_under_the_project_root(project: Path) -> None:
    tls = project / "data" / "tls"
    tls.mkdir(parents=True)
    (tls / "cert.pem").write_text("x", encoding="utf-8")
    (tls / "key.pem").write_text("x", encoding="utf-8")

    settings = Settings.from_env(
        env={"SKYLAR_TLS_CERT": "data/tls/cert.pem", "SKYLAR_TLS_KEY": "data/tls/key.pem"}
    )

    assert settings.tls_enabled is True
    assert settings.tls_cert == tls / "cert.pem"
    assert settings.tls_key == tls / "key.pem"


def test_the_cert_script_makes_a_usable_certificate(tmp_path: Path) -> None:
    module = _script("make_local_cert")
    cert, key = module.make_certificate(["127.0.0.1", "localhost", "100.64.0.5"], tmp_path / "tls")

    assert cert.is_file() and key.is_file()
    text = cert.read_text(encoding="utf-8")
    assert "BEGIN CERTIFICATE" in text
    assert "BEGIN PRIVATE KEY" in key.read_text(encoding="utf-8")

    with pytest.raises(FileExistsError):
        module.make_certificate(["127.0.0.1"], tmp_path / "tls")
    # --force replaces the pair.
    module.make_certificate(["127.0.0.1"], tmp_path / "tls", force=True)


def test_serve_passes_the_certificate_to_uvicorn(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    cert = tmp_path / "cert.pem"
    key = tmp_path / "key.pem"
    cert.write_text("x", encoding="utf-8")
    key.write_text("x", encoding="utf-8")
    monkeypatch.setenv("SKYLAR_BIND_HOST", "127.0.0.1")
    monkeypatch.setenv("SKYLAR_TLS_CERT", str(cert))
    monkeypatch.setenv("SKYLAR_TLS_KEY", str(key))
    module = _script("tasks")

    recorded: list[list[str]] = []
    module.run = lambda name, *args: bool(recorded.append([name, *args])) or True
    module.execute = lambda label, command, **kwargs: True
    assert module.serve() is True

    command = recorded[-1]
    assert command[command.index("--ssl-certfile") + 1] == str(cert)
    assert command[command.index("--ssl-keyfile") + 1] == str(key)


def test_the_api_serves_https_with_a_local_certificate(tmp_path: Path) -> None:
    """A real TLS handshake against the app, with the local certificate trusted."""
    cert, key = _script("make_local_cert").make_certificate(["127.0.0.1"], tmp_path / "tls")
    settings = Settings(
        provider="fake",
        model="fake-1",
        database_url=f"sqlite+aiosqlite:///{(tmp_path / 'skylar.db').as_posix()}",
        access_token=TOKEN,
        embedding_provider="hashing",
        tls_cert=cert,
        tls_key=key,
    )
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings, provider=FakeProvider("ok"))
    server = uvicorn.Server(
        uvicorn.Config(
            app,
            host="127.0.0.1",
            port=0,
            log_level="warning",
            ssl_certfile=str(cert),
            ssl_keyfile=str(key),
        )
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started and time.monotonic() < deadline:
            time.sleep(0.05)
        assert server.started
        port = server.servers[0].sockets[0].getsockname()[1]
        context = ssl.create_default_context(cafile=str(cert))
        with httpx.Client(verify=context, timeout=5.0) as client:
            health = client.get(f"https://127.0.0.1:{port}/health", headers=AUTH)
            assert health.status_code == 200
            assert health.json()["status"] == "ok"
            page = client.get(f"https://127.0.0.1:{port}/")
            assert page.status_code == 200
            assert "SKYLAR" in page.text
    finally:
        server.should_exit = True
        thread.join(timeout=5)
