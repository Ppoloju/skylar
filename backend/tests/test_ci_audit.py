"""Hardening task 17: a CI audit step fails the job on a finding.

The local `tasks.py security` command already ran pip-audit and npm audit. This
proves two things: the CI workflow runs both audits as steps of their own, with
no `continue-on-error` to swallow a finding, and `security()` returns false when
either audit fails, so a failure stops the job.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from unittest.mock import patch

import yaml

_TASKS_PATH = Path(__file__).resolve().parents[1] / "scripts" / "tasks.py"
_spec = importlib.util.spec_from_file_location("skylar_tasks", _TASKS_PATH)
assert _spec is not None and _spec.loader is not None
tasks = importlib.util.module_from_spec(_spec)
sys.modules["skylar_tasks"] = tasks
_spec.loader.exec_module(tasks)

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "ci.yml"


def _jobs() -> dict[str, dict]:
    data = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    return data["jobs"]


def test_the_backend_job_audits_python_dependencies() -> None:
    steps = _jobs()["backend"]["steps"]
    runs = [str(step.get("run", "")) for step in steps]

    assert any("pip-audit" in run for run in runs), "no pip-audit step in the backend job"


def test_the_frontend_job_audits_npm_dependencies() -> None:
    steps = _jobs()["frontend"]["steps"]
    runs = [str(step.get("run", "")) for step in steps]

    assert any("npm audit" in run for run in runs), "no npm audit step in the frontend job"


def test_no_audit_step_swallows_a_finding() -> None:
    for job in _jobs().values():
        for step in job["steps"]:
            run = str(step.get("run", ""))
            if "pip-audit" in run or "npm audit" in run:
                assert step.get("continue-on-error") is not True, (
                    f"audit step {run!r} is allowed to fail without failing the job"
                )


def test_security_returns_false_when_an_audit_fails(monkeypatch: object) -> None:
    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "1")  # type: ignore[attr-defined]
    with patch("skylar_tasks.execute", return_value=False):
        assert tasks.security() is False


def test_security_returns_true_when_both_audits_pass(monkeypatch: object) -> None:
    monkeypatch.setenv("SKYLAR_NETWORK_ALLOWED", "1")  # type: ignore[attr-defined]
    with patch("skylar_tasks.execute", return_value=True):
        assert tasks.security() is True
