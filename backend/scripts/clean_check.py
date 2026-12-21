#!/usr/bin/env python
"""Phase 11.1: prove a clean checkout installs and starts with one command.

The check exports the committed tree (`git archive HEAD`) into a temporary folder,
installs the backend there, points `DATABASE_URL` at a fresh SQLite file, migrates
and starts the API exactly as `tasks.py run` does, then asks the page, the data
routes and one streamed chat for an answer. With npm available it also runs the
README's `npm ci` and `npm run build` first, so the page served is the real build.

Nothing in the working tree is touched, and nothing leaves the machine: the
provider is `fake`, embeddings are the hashing stand-in and voice is off.

    uv run python scripts/clean_check.py            # full check
    uv run python scripts/clean_check.py --keep     # keep the temp folder
    uv run python scripts/clean_check.py --database-url postgresql+asyncpg://...
"""

from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
TOKEN = "clean-check-token-0123456789"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}


def _run(command: list[str], *, cwd: Path, env: dict[str, str]) -> None:
    """Run one step, printing it, and stop with its exit code when it fails."""
    print(f"==> {' '.join(command[:3])} …", flush=True)
    completed = subprocess.run(command, cwd=cwd, env=env, check=False)
    if completed.returncode != 0:
        raise SystemExit(f"step failed ({completed.returncode}): {' '.join(command)}")


def _export(destination: Path) -> None:
    """The committed tree, without the working tree's local state."""
    print("==> git archive HEAD", flush=True)
    archive = subprocess.run(
        ["git", "archive", "--format=tar", "HEAD"],
        cwd=REPO,
        check=True,
        capture_output=True,
    )
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(destination, filter="data")


def _json(body: str) -> dict[str, object]:
    """The body as JSON, or an empty object when it is not one."""
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


# A proxy set in the environment must not see a loopback check.
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _get(url: str, *, token: bool = True, timeout: float = 10.0) -> tuple[int, str]:
    request = urllib.request.Request(url, headers=HEADERS if token else {})
    try:
        with _OPENER.open(request, timeout=timeout) as response:
            return response.status, response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode("utf-8", errors="replace")


def _post(url: str, payload: dict[str, object]) -> tuple[int, str]:
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode(), headers=HEADERS, method="POST"
    )
    with _OPENER.open(request, timeout=60) as response:
        return response.status, response.read().decode("utf-8", errors="replace")


def _wait_for(
    base: str, process: subprocess.Popen[bytes], log: Path, seconds: float = 90.0
) -> None:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if process.poll() is not None:
            output = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
            raise SystemExit(f"the API exited before it answered:\n{output[-2000:]}")
        try:
            status, body = _get(f"{base}/health", timeout=3.0)
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError):
            time.sleep(0.2)
            continue
        if status == 200 and _json(body).get("status") == "ok":
            return
        time.sleep(0.2)
    output = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    raise SystemExit(f"the API did not answer /health within its deadline:\n{output[-2000:]}")


def _start(
    python: Path, backend: Path, env: dict[str, str], port: int, log: Path
) -> tuple[subprocess.Popen[bytes], Path]:
    """Start uvicorn the way `tasks.py run` does, logging to a file."""
    with log.open("wb") as output:
        process = subprocess.Popen(
            [
                str(python),
                "-m",
                "uvicorn",
                "skylar_api.main:create_app",
                "--factory",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ],
            cwd=backend,
            env=env,
            stdout=output,
            stderr=subprocess.STDOUT,
        )
    return process, log


def network_allowed() -> bool:
    return os.environ.get("SKYLAR_NETWORK_ALLOWED", "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _venv_python(backend: Path) -> Path:
    scripts = backend / ".venv" / ("Scripts" if os.name == "nt" else "bin")
    return scripts / ("python.exe" if os.name == "nt" else "python")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database-url", default="")
    parser.add_argument("--keep", action="store_true", help="keep the temporary checkout")
    parser.add_argument("--no-frontend", action="store_true", help="skip npm ci and build")
    parser.add_argument("--tests", action="store_true", help="run the whole suite in the export")
    options = parser.parse_args(argv)

    temp = Path(tempfile.mkdtemp(prefix="skylar-clean-"))
    process: subprocess.Popen[bytes] | None = None
    try:
        _export(temp)
        backend = temp / "backend"
        frontend = temp / "frontend"
        database_url = options.database_url or os.environ.get("DATABASE_URL", "")
        if not database_url:
            database = (temp / "skylar.db").as_posix()
            database_url = f"sqlite+aiosqlite:///{database}"

        env = {
            **os.environ,
            "SKYLAR_ACCESS_TOKEN": TOKEN,
            "SKYLAR_ALLOW_UNAUTHENTICATED": "0",
            "SKYLAR_PROVIDER": "fake",
            "EMBEDDING_PROVIDER": "hashing",
            "VOICE_ENABLED": "0",
            "DATABASE_URL": database_url,
            "PYTHONUNBUFFERED": "1",
        }
        _run(["uv", "sync", "--all-packages"], cwd=backend, env=env)

        python = _venv_python(backend)
        if options.tests:
            # A test must not inherit the check's temporary database or settings.
            test_env = {
                key: value
                for key, value in env.items()
                if key
                not in {
                    "DATABASE_URL",
                    "EMBEDDING_PROVIDER",
                    "SKYLAR_ACCESS_TOKEN",
                    "SKYLAR_ALLOW_UNAUTHENTICATED",
                    "SKYLAR_PROVIDER",
                    "VOICE_ENABLED",
                }
            }
            _run([str(python), "-m", "pytest", "-q"], cwd=backend, env=test_env)
        _run(
            [str(python), "-m", "alembic", "-c", "api/alembic.ini", "upgrade", "head"],
            cwd=backend,
            env=env,
        )

        built = False
        npm = shutil.which("npm")
        network_on = network_allowed()
        if not network_on and not options.no_frontend:
            print("frontend checks skipped (network disabled)", flush=True)
        if npm and network_on and not options.no_frontend:
            _run([npm, "ci", "--no-audit", "--no-fund"], cwd=frontend, env=env)
            _run([npm, "run", "build"], cwd=frontend, env=env)
            built = True
        elif not npm and not options.no_frontend:
            print("!! npm is not on PATH; checking the API with its fallback page", flush=True)

        port = _free_port()
        base = f"http://127.0.0.1:{port}"
        process, server_log = _start(python, backend, env, port, temp / "server-1.log")
        _wait_for(base, process, server_log)

        status, health = _get(f"{base}/health")
        assert status == 200 and _json(health).get("provider") == "fake", health

        status, page = _get(f"{base}/", token=False)
        assert status == 200 and "SKYLAR" in page, "the page did not load"
        assert ("assets/" in page) == built, "the page is not the build the check made"

        assert _get(f"{base}/api/conversations", token=False)[0] == 401
        assert _get(f"{base}/api/conversations")[0] == 200

        status, settings = _get(f"{base}/api/settings")
        assert status == 200 and _json(settings).get("llm_mode") == "local-only", settings

        status, stream = _post(f"{base}/api/chat", {"message": "hello from the clean check"})
        assert status == 200 and '"done":true' in stream.replace(" ", ""), stream[-500:]

        # Restart the same install: the answer has to survive it.
        process.terminate()
        process.wait(timeout=10)
        process, server_log = _start(python, backend, env, port, temp / "server-2.log")
        _wait_for(base, process, server_log)
        status, messages = _get(f"{base}/api/messages")
        assert status == 200 and "hello from the clean check" in messages, messages[-500:]

        print("\nclean checkout: OK", flush=True)
        print("  install        uv sync --all-packages in a fresh export of HEAD")
        print("  database       DATABASE_URL set, migrations applied with alembic")
        print(f"  page           {'React build from npm run build' if built else 'fallback page'}")
        print("  data routes    401 without the token, 200 with it")
        print("  cloud off      /api/settings reports local-only, the free default")
        print("  chat           streamed, then ended with done")
        print("  restart        the saved message was still there after a restart")
        if options.tests:
            print("  tests          the whole suite passed in the fresh export")
        return 0
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
        if options.keep:
            print(f"kept: {temp}", flush=True)
        else:
            shutil.rmtree(temp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
