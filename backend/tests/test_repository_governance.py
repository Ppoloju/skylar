"""Repository naming and tool-independence policy check."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_repository_governance.py"


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def _new_repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    _git(path, "init", "-q")
    return path


def _run(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_clean_repo_and_approved_runtime_agents_pass(tmp_path: Path) -> None:
    root = _new_repo(tmp_path / "skylar")
    (root / "README.md").write_text("Mentions .cursor and .claude only as history.\n", "utf-8")
    agents = root / "backend" / "agents" / "document"
    agents.mkdir(parents=True)
    (agents / "AGENTS.md").write_text("runtime prompt\n", "utf-8")

    result = _run(root)
    assert result.returncode == 0, result.stderr
    assert "passed" in result.stdout


def test_prohibited_central_and_module_paths_fail_without_deleting(tmp_path: Path) -> None:
    root = _new_repo(tmp_path / "skylar")
    (root / "README.md").write_text("project\n", "utf-8")
    cursor = root / ".cursor"
    cursor.mkdir()
    rule = cursor / "rules.md"
    rule.write_text("tool rule\n", "utf-8")
    root_agents = root / "AGENTS.md"
    root_agents.write_text("duplicate instruction\n", "utf-8")
    gemini = root / ".gemini"
    gemini.mkdir()
    (gemini / "settings.json").write_text("{}\n", "utf-8")

    module = _new_repo(root / "modules" / "skylar-module-example")
    (module / ".claude").mkdir()
    module_rule = module / ".claude" / "settings.json"
    module_rule.write_text("{}\n", "utf-8")

    result = _run(root)
    assert result.returncode == 1
    assert "central:.cursor/rules.md" in result.stderr
    assert "central:AGENTS.md" in result.stderr
    assert "central:.gemini/settings.json" in result.stderr
    assert "modules/skylar-module-example:.claude/settings.json" in result.stderr
    assert rule.is_file()
    assert root_agents.is_file()
    assert module_rule.is_file()


def test_ignored_tool_folder_is_not_reported(tmp_path: Path) -> None:
    root = _new_repo(tmp_path / "skylar")
    (root / ".gitignore").write_text(".cursor/\n", "utf-8")
    cursor = root / ".cursor"
    cursor.mkdir()
    (cursor / "rules.md").write_text("private local tool rule\n", "utf-8")

    result = _run(root)
    assert result.returncode == 0, result.stderr


def test_non_git_root_fails_clearly(tmp_path: Path) -> None:
    result = _run(tmp_path)
    assert result.returncode == 2
    assert "not a Git repository" in result.stderr
