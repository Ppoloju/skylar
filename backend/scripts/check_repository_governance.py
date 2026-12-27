#!/usr/bin/env python
"""Check SKYLAR's repository naming and tool-independence policy.

The check reads file paths only; it never inspects document contents, so old
reports that mention a removed tool folder do not trigger a false positive.
It covers files tracked or newly added (not git-ignored) in the central
repository and in nested module repositories present under `modules/`.
It reports violations and never deletes or changes files.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

PROHIBITED_DIRS = frozenset(
    {
        ".aider",
        ".claude",
        ".cline",
        ".codex",
        ".continue",
        ".copilot",
        ".cursor",
        ".devin",
        ".gemini",
        ".junie",
        ".opencode",
        ".qodo",
        ".roo",
        ".tabnine",
        ".windsurf",
    }
)
PROHIBITED_FILES = frozenset(
    {
        ".aider.conf.yml",
        ".aider.model.settings.yml",
        ".clinerules",
        ".cursorrules",
        ".mcp.json",
        ".rooignore",
        ".windsurfrules",
        "AGENTS.md",
        "CLAUDE.local.md",
        "CLAUDE.md",
        "GEMINI.md",
        "copilot-instructions.md",
        "opencode.json",
        "opencode.jsonc",
    }
)

# Explicit, reviewed exceptions: product runtime agent prompts, not rule copies
# for external AI coding tools. Add a path here only with an approved reason.
APPROVED_EXCEPTIONS: dict[str, str] = {
    "backend/agents/document/AGENTS.md": "runtime prompt for the document agent",
    "backend/agents/memory-keeper/AGENTS.md": "runtime prompt for the memory-keeper agent",
    "backend/agents/notes/AGENTS.md": "runtime prompt for the notes agent",
    "backend/agents/research/AGENTS.md": "runtime prompt for the research agent",
    "backend/agents/verifier/AGENTS.md": "runtime prompt for the verifier agent",
}


def _git_files(repo: Path) -> list[str]:
    """Tracked and new non-ignored files, relative to the repository root."""
    completed = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        return []
    output = completed.stdout.decode("utf-8", errors="replace")
    return sorted(path for path in output.split("\0") if path)


def _prohibited_reason(relative_path: str) -> str | None:
    parts = relative_path.split("/")
    for part in parts[:-1]:
        if part in PROHIBITED_DIRS:
            return f"prohibited tool-specific directory {part}/"
    name = parts[-1]
    if name in PROHIBITED_FILES:
        return f"prohibited tool-specific file {name}"
    return None


def find_violations(root: Path) -> list[str]:
    """Return violations for the central repo and nested module repos."""
    violations: list[str] = []
    modules_root = root / "modules"
    module_repos: list[tuple[str, Path]] = []
    if modules_root.is_dir():
        for child in sorted(modules_root.iterdir()):
            if child.is_dir() and (child / ".git").exists():
                module_repos.append((f"modules/{child.name}", child))

    central_files = _git_files(root)
    nested_prefixes = tuple(f"{label}/" for label, _ in module_repos)
    for relative_path in central_files:
        if nested_prefixes and relative_path.startswith(nested_prefixes):
            continue
        if relative_path in APPROVED_EXCEPTIONS:
            continue
        reason = _prohibited_reason(relative_path)
        if reason is not None:
            violations.append(f"central:{relative_path}: {reason}")

    for label, repo in module_repos:
        for relative_path in _git_files(repo):
            reason = _prohibited_reason(relative_path)
            if reason is not None:
                violations.append(f"{label}:{relative_path}: {reason}")
    return violations


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else "")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root to check")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if not (root / ".git").exists():
        print(f"not a Git repository: {root}", file=sys.stderr)
        return 2
    violations = find_violations(root)
    if violations:
        print("repository governance check failed:", file=sys.stderr)
        for violation in violations:
            print(f"  - {violation}", file=sys.stderr)
        return 1
    print("repository governance check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
