"""Module registry loader, child process token injection and secret-leak checks."""

from __future__ import annotations

import io
import json
import logging
import os
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import yaml
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.logging import JsonFormatter
from core.module_tokens import (
    clear_runtime_token,
    hash_module_token,
    read_runtime_token,
    write_runtime_token,
)
from skylar_api.db import Database
from skylar_api.main import create_app
from skylar_api.modules.process import ModuleProcessError, start_module
from skylar_api.modules.registry import ModuleRegistryError, load_registry
from skylar_api.modules.tokens import ModuleTokenService

TOKEN = "skylar-module-example-token-0123456789abcdef01234567"
TOKEN_HASH = hash_module_token(TOKEN)


def _config(token_hash: str = TOKEN_HASH) -> dict[str, Any]:
    return {
        "version": 1,
        "modules": [
            {
                "id": "example",
                "repo": "skylar-module-example",
                "version": "0.1.0",
                "contract": ">=1.0 <2.0",
                "enabled": True,
                "transport": "http",
                "base_url": "http://127.0.0.1:8801/",
                "start": {
                    "command": ["uv", "run", "skylar-module-example"],
                    "working_dir": "${SKYLAR_HOME}/modules/example",
                    "on_demand": True,
                    "idle_stop_s": 600,
                    "heavy": False,
                    "env_file": "${SKYLAR_HOME}/modules/example/.env",
                },
                "auth": {
                    "token_env": "SKYLAR_MODULE_EXAMPLE_TOKEN",
                    "token_hash": token_hash,
                    "scopes": ["example.read"],
                },
                "permissions": {
                    "egress": {"allowed_hosts": []},
                    "data": {"send": ["user_request_text"], "receive": []},
                },
                "limits": {"timeout_s": 120, "max_retries": 1, "max_concurrent_tasks": 1},
            }
        ],
    }


def _write_config(path: Path, config: dict[str, Any]) -> Path:
    path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    return path


def _registry_records(tmp_path: Path, token_hash: str = TOKEN_HASH) -> Any:
    path = _write_config(tmp_path / "modules.yaml", _config(token_hash))
    registry = load_registry(path, skylar_home=tmp_path)
    record = registry.get("example")
    assert record is not None
    return registry, record


def test_registry_loads_hash_only_record(tmp_path: Path) -> None:
    registry, record = _registry_records(tmp_path)

    assert registry.version == 1
    assert registry.enabled() == (record,)
    assert record.id == "example"
    assert record.base_url == "http://127.0.0.1:8801"
    assert record.auth.token_env == "SKYLAR_MODULE_EXAMPLE_TOKEN"
    assert record.auth.token_hash == TOKEN_HASH
    assert record.auth.scopes == ("example.read",)
    assert record.start is not None
    assert record.start.command == ("uv", "run", "skylar-module-example")
    assert record.start.working_dir == tmp_path / "modules" / "example"
    assert record.start.env_file == tmp_path / "modules" / "example" / ".env"
    assert record.permissions.egress.allowed_hosts == ()
    assert record.permissions.data.send == ("user_request_text",)
    assert record.limits.timeout_s == 120.0
    assert TOKEN not in repr(registry)


def test_registry_defaults_token_env_name(tmp_path: Path) -> None:
    config = _config()
    auth = config["modules"][0]["auth"]
    del auth["token_env"]
    path = _write_config(tmp_path / "modules.yaml", config)

    record = load_registry(path, skylar_home=tmp_path).get("example")

    assert record is not None
    assert record.auth.token_env == "SKYLAR_MODULE_EXAMPLE_TOKEN"


def test_registry_rejects_plain_token_and_bad_hash_without_echo(tmp_path: Path) -> None:
    plain_config = _config()
    plain_config["modules"][0]["auth"]["token"] = TOKEN
    path = _write_config(tmp_path / "plain.yaml", plain_config)
    with pytest.raises(ModuleRegistryError) as caught:
        load_registry(path, skylar_home=tmp_path)
    message = str(caught.value)
    assert "auth" in message
    assert "token_hash" in message
    assert TOKEN not in message
    assert TOKEN_HASH not in message

    bad_hash = _config()
    bad_hash["modules"][0]["auth"]["token_hash"] = TOKEN
    path = _write_config(tmp_path / "bad-hash.yaml", bad_hash)
    with pytest.raises(ModuleRegistryError) as caught:
        load_registry(path, skylar_home=tmp_path)
    message = str(caught.value)
    assert "token_hash" in message
    assert TOKEN not in message

    upper = _config(TOKEN_HASH.upper())
    path = _write_config(tmp_path / "upper.yaml", upper)
    with pytest.raises(ModuleRegistryError, match="lowercase SHA-256"):
        load_registry(path, skylar_home=tmp_path)

    empty = _config("")
    path = _write_config(tmp_path / "empty.yaml", empty)
    with pytest.raises(ModuleRegistryError, match="required when the module is enabled"):
        load_registry(path, skylar_home=tmp_path)


def test_registry_rejects_unsafe_urls_paths_version_and_limits(tmp_path: Path) -> None:
    def reject(config: dict[str, Any], match: str, name: str) -> None:
        path = _write_config(tmp_path / f"{name}.yaml", config)
        with pytest.raises(ModuleRegistryError, match=match):
            load_registry(path, skylar_home=tmp_path)

    for name, url, match in (
        ("credentials", "http://user:secret@127.0.0.1:8801", "credentials"),
        ("query", "http://127.0.0.1:8801/?x=1", "query or fragment"),
        ("plain-remote", "http://example.org:8801", "loopback"),
        ("bad-port", "http://127.0.0.1:notaport", "http or https URL"),
    ):
        config = _config()
        config["modules"][0]["base_url"] = url
        reject(config, match, name)

    outside_dir = _config()
    outside_dir["modules"][0]["start"]["working_dir"] = "${SKYLAR_HOME}/modules/../outside"
    reject(outside_dir, "must stay under", "outside-dir")

    outside_env = _config()
    outside_env["modules"][0]["start"]["env_file"] = (
        "${SKYLAR_HOME}/modules/example/../../secret.env"
    )
    reject(outside_env, "must stay under", "outside-env")

    bool_version = _config()
    bool_version["version"] = True
    reject(bool_version, "must be 1", "bool-version")

    nan_timeout = _config()
    nan_timeout["modules"][0]["limits"]["timeout_s"] = float("nan")
    reject(nan_timeout, "number greater than zero", "nan-timeout")

    https_config = _config()
    https_config["modules"][0]["base_url"] = "https://example.org:8801"
    https_config["modules"][0]["start"]["working_dir"] = "${SKYLAR_HOME}/modules/example/subdir"
    path = _write_config(tmp_path / "https.yaml", https_config)
    record = load_registry(path, skylar_home=tmp_path).get("example")
    assert record is not None
    assert record.base_url == "https://example.org:8801"
    assert record.start is not None
    assert record.start.working_dir == tmp_path / "modules" / "example" / "subdir"

    repo_dir = _config()
    repo_dir["modules"][0]["start"]["working_dir"] = "${SKYLAR_HOME}/modules/skylar-module-example"
    repo_dir["modules"][0]["start"]["env_file"] = (
        "${SKYLAR_HOME}/modules/skylar-module-example/.env"
    )
    path = _write_config(tmp_path / "repo-dir.yaml", repo_dir)
    record = load_registry(path, skylar_home=tmp_path).get("example")
    assert record is not None
    assert record.start is not None
    assert record.start.working_dir == tmp_path / "modules" / "skylar-module-example"
    assert record.start.env_file == tmp_path / "modules" / "skylar-module-example" / ".env"

    other_repo = _config()
    other_repo["modules"][0]["start"]["working_dir"] = "${SKYLAR_HOME}/modules/other"
    reject(other_repo, "must stay under", "other-repo-dir")

    bad_repo = _config()
    bad_repo["modules"][0]["repo"] = "../outside"
    reject(bad_repo, "must be lowercase", "bad-repo")


def test_registry_expands_token_hash_from_env(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = _config("${SKYLAR_MODULE_EXAMPLE_TOKEN_HASH}")
    path = _write_config(tmp_path / "env-hash.yaml", config)

    monkeypatch.delenv("SKYLAR_MODULE_EXAMPLE_TOKEN_HASH", raising=False)
    unset = load_registry(path, skylar_home=tmp_path).get("example")
    assert unset is not None
    assert unset.auth.token_hash == ""

    monkeypatch.setenv("SKYLAR_MODULE_EXAMPLE_TOKEN_HASH", TOKEN_HASH)
    loaded = load_registry(path, skylar_home=tmp_path).get("example")
    assert loaded is not None
    assert loaded.auth.token_hash == TOKEN_HASH

    monkeypatch.setenv("SKYLAR_MODULE_EXAMPLE_TOKEN_HASH", TOKEN)
    with pytest.raises(ModuleRegistryError, match="lowercase SHA-256"):
        load_registry(path, skylar_home=tmp_path)


def test_registry_default_home_uses_skylar_home_from_env_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    (tmp_path / ".env").write_text(f"SKYLAR_HOME={home}\n", encoding="utf-8")
    config = _config()
    config["modules"][0]["start"]["working_dir"] = "${SKYLAR_HOME}/modules/skylar-module-example"
    path = _write_config(tmp_path / "modules.yaml", config)
    monkeypatch.setattr("skylar_api.modules.registry.PROJECT_ROOT", tmp_path)
    monkeypatch.delenv("SKYLAR_HOME", raising=False)

    record = load_registry(path).get("example")
    assert record is not None
    assert record.start is not None
    assert record.start.working_dir == home / "modules" / "skylar-module-example"


def test_registry_rejects_bad_shape_duplicates_and_bad_yaml_without_echo(
    tmp_path: Path,
) -> None:
    duplicate = _config()
    duplicate["modules"].append(dict(duplicate["modules"][0]))
    path = _write_config(tmp_path / "duplicate.yaml", duplicate)
    with pytest.raises(ModuleRegistryError, match="duplicate module id"):
        load_registry(path, skylar_home=tmp_path)

    bad_id = _config()
    bad_id["modules"][0]["id"] = "Bad Module"
    path = _write_config(tmp_path / "bad-id.yaml", bad_id)
    with pytest.raises(ModuleRegistryError, match="lowercase letters"):
        load_registry(path, skylar_home=tmp_path)

    broken = tmp_path / "broken.yaml"
    broken.write_text(f"token: {TOKEN}\n  bad: [unclosed\n", encoding="utf-8")
    with pytest.raises(ModuleRegistryError) as caught:
        load_registry(broken, skylar_home=tmp_path)
    assert TOKEN not in str(caught.value)
    assert TOKEN_HASH not in str(caught.value)

    missing = tmp_path / "missing.yaml"
    with pytest.raises(ModuleRegistryError, match="not found"):
        load_registry(missing, skylar_home=tmp_path)


class _FakePopen:
    pid = 4321


def test_start_module_injects_token_only_in_child_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    token_dir = tmp_path / "tokens"
    write_runtime_token(token_dir, "example", "live-1", TOKEN)
    env_dir = tmp_path / "modules" / "example"
    env_dir.mkdir(parents=True)
    (env_dir / ".env").write_text(
        "MODULE_EXAMPLE_MODE=standalone\n"
        "MODULE_EXAMPLE_TOKEN_HASH=module-own-hash\n"
        "SKYLAR_ACCESS_TOKEN=from-module-env-0123456789\n"
        "SKYLAR_MODULE_M12_TOKEN=from-module-env-0123456789\n",
        encoding="utf-8",
    )
    _, record = _registry_records(tmp_path)

    captured: dict[str, Any] = {}

    def fake_popen(command: list[str], **kwargs: Any) -> _FakePopen:
        captured["command"] = list(command)
        captured.update(kwargs)
        return _FakePopen()

    monkeypatch.setattr("skylar_api.modules.process.subprocess.Popen", fake_popen)
    base_env = {
        "PATH": os.environ.get("PATH", ""),
        "DATABASE_URL": "postgresql://user:db-secret@127.0.0.1/skylar",
        "SKYLAR_ACCESS_TOKEN": "central-master-secret-0123456789",
        "SKYLAR_BACKUP_PASSPHRASE": "backup-secret-0123456789",
        "SKYLAR_PROVIDER": "fake",
        "OPENAI_API_KEY": "sk-central-secret",
        "MODULE_LLM_TOKEN_HASH": "other-module-hash",
        "SKYLAR_MODULE_M12_TOKEN": "another-module-token-0123456789",
        "SKYLAR_MODULE_OTHER_TOKEN": "other-module-token-0123456789",
    }
    process = start_module(record, token_dir=token_dir, base_env=base_env)

    assert process.pid == 4321
    assert captured["command"] == ["uv", "run", "skylar-module-example"]
    assert TOKEN not in " ".join(captured["command"])
    assert TOKEN_HASH not in " ".join(captured["command"])
    assert captured["cwd"] == tmp_path / "modules" / "example"
    child_env = captured["env"]
    assert child_env["SKYLAR_MODULE_EXAMPLE_TOKEN"] == TOKEN
    assert child_env["MODULE_EXAMPLE_MODE"] == "standalone"
    assert child_env["MODULE_EXAMPLE_TOKEN_HASH"] == "module-own-hash"
    assert "DATABASE_URL" not in child_env
    assert "SKYLAR_ACCESS_TOKEN" not in child_env
    assert "SKYLAR_BACKUP_PASSPHRASE" not in child_env
    assert "SKYLAR_PROVIDER" not in child_env
    assert "OPENAI_API_KEY" not in child_env
    assert "MODULE_LLM_TOKEN_HASH" not in child_env
    assert "SKYLAR_MODULE_M12_TOKEN" not in child_env
    assert "SKYLAR_MODULE_OTHER_TOKEN" not in child_env
    assert TOKEN not in str(captured["cwd"])
    assert TOKEN_HASH not in str(captured["cwd"])


def test_start_module_passes_token_to_real_child_process(tmp_path: Path) -> None:
    token_dir = tmp_path / "tokens"
    write_runtime_token(token_dir, "example", "live-1", TOKEN)
    config = _config()
    seen = tmp_path / "child-token.txt"
    command = [
        sys.executable,
        "-c",
        (
            "import os, pathlib; "
            f"pathlib.Path({str(seen)!r}).write_text("
            "os.environ.get('SKYLAR_MODULE_EXAMPLE_TOKEN', ''), encoding='utf-8')"
        ),
    ]
    config["modules"][0]["start"]["command"] = command
    del config["modules"][0]["start"]["env_file"]
    working_dir = tmp_path / "modules" / "example"
    working_dir.mkdir(parents=True)
    path = _write_config(tmp_path / "modules.yaml", config)
    record = load_registry(path, skylar_home=tmp_path).get("example")
    assert record is not None

    process = start_module(
        record, token_dir=token_dir, base_env={"PATH": os.environ.get("PATH", "")}
    )
    process.wait(timeout=10)

    assert seen.read_text(encoding="utf-8") == TOKEN
    assert TOKEN not in " ".join(command)
    assert TOKEN_HASH not in " ".join(command)


def test_start_module_errors_do_not_include_token_or_hash(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    token_dir = tmp_path / "tokens"
    write_runtime_token(token_dir, "example", "live-1", TOKEN)
    _, record = _registry_records(tmp_path)

    other = "skylar-module-example-other-token-0123456789"
    other_hash = hash_module_token(other)
    mismatch_path = _write_config(tmp_path / "mismatch.yaml", _config(other_hash))
    mismatch = load_registry(mismatch_path, skylar_home=tmp_path).get("example")
    assert mismatch is not None
    with pytest.raises(ModuleProcessError) as caught:
        start_module(mismatch, token_dir=token_dir)
    message = str(caught.value)
    assert "does not match" in message
    for secret in (TOKEN, TOKEN_HASH, other, other_hash):
        assert secret not in message

    disabled_config = _config()
    disabled_config["modules"][0]["enabled"] = False
    disabled_path = _write_config(tmp_path / "disabled.yaml", disabled_config)
    disabled = load_registry(disabled_path, skylar_home=tmp_path).get("example")
    assert disabled is not None
    with pytest.raises(ModuleProcessError, match="disabled"):
        start_module(disabled, token_dir=token_dir)

    no_hash = replace(record, auth=replace(record.auth, token_hash=""))
    with pytest.raises(ModuleProcessError, match="no registry token_hash"):
        start_module(no_hash, token_dir=token_dir)

    clear_runtime_token(token_dir, "example")
    with pytest.raises(ModuleProcessError) as caught:
        start_module(record, token_dir=token_dir)
    assert "cleared or revoked" in str(caught.value)
    assert TOKEN not in str(caught.value)
    assert TOKEN_HASH not in str(caught.value)

    empty_dir = tmp_path / "empty-tokens"
    with pytest.raises(ModuleProcessError) as caught:
        start_module(record, token_dir=empty_dir)
    assert "no runtime token file" in str(caught.value)
    assert TOKEN not in str(caught.value)

    write_runtime_token(token_dir, "example", "live-2", TOKEN)

    def fail_popen(*args: Any, **kwargs: Any) -> Any:
        raise OSError("spawn failed")

    monkeypatch.setattr("skylar_api.modules.process.subprocess.Popen", fail_popen)
    with pytest.raises(ModuleProcessError) as caught:
        start_module(record, token_dir=token_dir)
    message = str(caught.value)
    assert "could not start module example" in message
    assert TOKEN not in message
    assert TOKEN_HASH not in message


@pytest.mark.asyncio
async def test_no_token_or_hash_leaks_in_logs_api_responses_or_error_envelopes(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    token_dir = tmp_path / "tokens"
    write_runtime_token(token_dir, "example", "leak-1", TOKEN)
    _, record = _registry_records(tmp_path)

    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger("skylar.modules.process")
    old_handlers, old_propagate, old_level = logger.handlers, logger.propagate, logger.level
    logger.handlers = [handler]
    logger.propagate = False
    logger.setLevel(logging.DEBUG)

    def fail_popen(*args: Any, **kwargs: Any) -> Any:
        raise OSError("spawn failed")

    monkeypatch.setattr("skylar_api.modules.process.subprocess.Popen", fail_popen)
    try:
        with pytest.raises(ModuleProcessError) as caught:
            start_module(record, token_dir=token_dir)
        log_text = stream.getvalue()
    finally:
        logger.handlers = old_handlers
        logger.propagate = old_propagate
        logger.level = old_level

    assert "module process failed to start" in log_text
    error_text = str(caught.value)
    lines = [json.loads(line) for line in log_text.splitlines() if line]
    assert lines[0]["module_id"] == "example"

    bad_url = _config()
    bad_url["modules"][0]["base_url"] = "ftp://127.0.0.1:8801"
    bad_path = _write_config(tmp_path / "bad-url.yaml", bad_url)
    with pytest.raises(ModuleRegistryError) as registry_error:
        load_registry(bad_path, skylar_home=tmp_path)
    registry_text = str(registry_error.value)

    settings = settings_factory()
    await prepare_database(settings.db_url)
    database = Database(settings.db_url)
    service = ModuleTokenService(database, settings.module_token_dir, settings.module_data_dirs)
    try:
        rotated = await service.rotate("m12", "leak-test")
        live = read_runtime_token(settings.module_token_dir, "m12")
        assert live
    finally:
        await database.dispose()

    client = TestClient(create_app(settings), headers=AUTH)
    response = client.get("/api/audit?limit=20")
    assert response.status_code == 200
    denied = client.get("/api/messages", headers={"Authorization": f"Bearer {TOKEN}"})
    assert denied.status_code == 401
    secrets = (TOKEN, TOKEN_HASH, live, rotated["token_hash"])
    for text in (log_text, error_text, registry_text, response.text, denied.text):
        for secret in secrets:
            assert secret not in text
