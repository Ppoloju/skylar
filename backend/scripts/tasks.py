#!/usr/bin/env python
"""One task runner that works in every shell: cmd, PowerShell, Git Bash, WSL and macOS.

    uv run python scripts/tasks.py check

`make` is not installed on Windows, so the Makefile now just calls this file.
Each task runs the same commands the plan used to list under `make`.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from core.config import Settings
from core.errors import ConfigError

ROOT = Path(__file__).resolve().parents[1]
# Wave 0: the shared module contract kit lives outside backend/ but is project
# code, so ruff and mypy cover it beside the backend sources.
CONTRACT_TESTS = ROOT.parent / "contracts" / "modules" / "v1" / "contract_tests"
# Phase 12.2 (ADR-011): the host comes from settings, which default to
# 127.0.0.1 and refuse a non-loopback bind without SKYLAR_ALLOW_REMOTE=1 and an
# allow-list entry. There is no constant to edit by accident.
API_PORT = "8000"


def _command(name: str) -> list[str]:
    """Prefer the tool already installed in this environment, else go through uv."""
    tools = {
        "pytest": "pytest",
        "ruff": "ruff",
        "mypy": "mypy",
        "pre-commit": "pre-commit",
    }
    executable = tools.get(name, name)
    if shutil.which(executable):
        return [executable]
    if shutil.which("uv"):
        return ["uv", "run", executable]
    return [sys.executable, "-m", executable]


def execute(label: str, command: list[str], *, cwd: Path | None = None) -> bool:
    """Run one command in the project root and report whether it succeeded."""
    print(f"\n==> {label}", flush=True)
    completed = subprocess.run(command, cwd=cwd or ROOT, check=False)
    if completed.returncode != 0:
        print(f"!! {label} failed (exit {completed.returncode})", file=sys.stderr)
    return completed.returncode == 0


def run(step: str, *args: str) -> bool:
    """Run a named tool (found on PATH, else through uv) with its arguments."""
    return execute(step, [*_command(step), *args])


def governance() -> bool:
    """Check repository naming and tool-independence policy."""
    return execute("governance", [sys.executable, "scripts/check_repository_governance.py"])


def lint() -> bool:
    return run("ruff", "check", ".", str(CONTRACT_TESTS)) and run(
        "ruff", "format", "--check", ".", str(CONTRACT_TESTS)
    )


def typecheck() -> bool:
    return run("mypy")


def tests() -> bool:
    return run("pytest")


def check() -> bool:
    """Everything CONTRIBUTING.md requires before finishing."""
    return governance() and lint() and typecheck() and tests()


def coverage() -> bool:
    """The Gate 3 threshold: at least 80 percent of core, llm and tools."""
    return run(
        "pytest",
        "--cov",
        "--cov-report=term-missing",
        "--cov-fail-under=80",
    )


def setup() -> bool:
    if not shutil.which("bash"):
        print(
            "bash is required for scripts/gitleaks.sh; install Git for Windows "
            "so `bash` is on PATH.",
            file=sys.stderr,
        )
        return False
    return (
        run("uv", "sync")
        and execute("gitleaks", ["bash", "scripts/gitleaks.sh", "version"])
        and run("pre-commit", "install")
    )


def bench(*args: str) -> bool:
    """Always this interpreter: `python` on PATH may be a different install."""
    return execute("bench", [sys.executable, "scripts/bench.py", *args])


def clean() -> bool:
    for name in (".pytest_cache", ".mypy_cache", ".ruff_cache"):
        shutil.rmtree(ROOT / name, ignore_errors=True)
    for cache in ROOT.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)
    print("Caches removed.")
    return True


def migrate() -> bool:
    """Bring the database up to date with the Alembic migrations."""
    return run("alembic", "-c", "api/alembic.ini", "upgrade", "head")


def clean_check() -> bool:
    """Phase 11.1: install and start a fresh export of HEAD, end to end."""
    return execute("clean-check", [sys.executable, "scripts/clean_check.py"])


def network_allowed() -> bool:
    """The one switch that allows outbound calls."""
    return os.environ.get("SKYLAR_NETWORK_ALLOWED", "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def security() -> bool:
    """Phase 11.4: audit the Python and npm dependencies against known advisories."""
    if not network_allowed():
        print("security audits skipped (network disabled)")
        return True
    python_ok = execute("pip-audit", ["uv", "run", "--with", "pip-audit", "pip-audit"])
    npm = shutil.which("npm")
    if npm is None:
        print("!! npm is not on PATH; the frontend audit was not run", file=sys.stderr)
        return False
    frontend = ROOT.parent / "frontend"
    npm_ok = execute("npm audit", [npm, "audit", "--omit=dev"], cwd=frontend)
    return python_ok and npm_ok


def module_updates() -> bool:
    """Check module repositories for updates when the network switch is on."""
    return execute("module-updates", [sys.executable, "scripts/module_updates.py"])


def serve() -> bool:
    """Migrate, then start the API on its bind host (127.0.0.1 by default).

    Phase 12.3: when SKYLAR_TLS_CERT and SKYLAR_TLS_KEY are set, serve HTTPS so
    a phone browser allows the microphone.
    """
    try:
        settings = Settings.from_env()
    except ConfigError as error:
        print(f"!! {error}", file=sys.stderr)
        return False
    command = [
        "uvicorn",
        "skylar_api.main:create_app",
        "--factory",
        "--host",
        settings.bind_host,
        "--port",
        API_PORT,
    ]
    if settings.tls_cert is not None and settings.tls_key is not None:
        command += [
            "--ssl-certfile",
            str(settings.tls_cert),
            "--ssl-keyfile",
            str(settings.tls_key),
        ]
    return migrate() and run(*command)


TASKS: dict[str, str] = {
    "setup": "install dependencies, gitleaks and the git hooks",
    "test": "run the test suite",
    "lint": "ruff check and format check",
    "governance": "check repository naming and tool-independence policy",
    "typecheck": "mypy",
    "format": "fix formatting in place",
    "check": "lint, typecheck and tests together",
    "coverage": "tests with coverage of core, llm and tools (at least 80 percent)",
    "migrate": "apply the database migrations (alembic upgrade head)",
    "run": "migrate, then start the API (http://127.0.0.1:8000 by default; HTTPS when TLS is set)",
    "clean-check": "prove a clean export of HEAD installs and serves (Phase 11.1)",
    "security": "pip-audit and npm audit (Phase 11.4)",
    "module-updates": "check module repositories for updates (needs network)",
    "bench": "measure local models (numbers recorded in idea.md Appendix L)",
    "clean": "remove tool caches",
}


def main(argv: Sequence[str]) -> int:
    task = argv[0] if argv else "check"
    if task in {"-h", "--help", "help"}:
        print("usage: uv run python scripts/tasks.py <task>\n")
        for name, description in TASKS.items():
            print(f"  {name:<10} {description}")
        return 0
    match task:
        case "setup":
            ok = setup()
        case "test":
            ok = tests()
        case "lint":
            ok = lint()
        case "governance":
            ok = governance()
        case "typecheck":
            ok = typecheck()
        case "format":
            ok = run("ruff", "check", "--fix", ".", str(CONTRACT_TESTS)) and run(
                "ruff", "format", ".", str(CONTRACT_TESTS)
            )
        case "check":
            ok = check()
        case "coverage":
            ok = coverage()
        case "migrate":
            ok = migrate()
        case "run":
            ok = serve()
        case "clean-check":
            ok = clean_check()
        case "security":
            ok = security()
        case "module-updates":
            ok = module_updates()
        case "bench":
            ok = bench(*argv[1:])
        case "clean":
            ok = clean()
        case _:
            print(f"unknown task: {task}", file=sys.stderr)
            return 2
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
