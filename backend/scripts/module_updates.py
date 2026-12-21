"""Check optional module repositories for updates.

Run: uv run python scripts/module_updates.py

This is an outbound check. It runs only when SKYLAR_NETWORK_ALLOWED is on.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def network_allowed() -> bool:
    return os.environ.get("SKYLAR_NETWORK_ALLOWED", "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def module_repos(root: Path | None = None) -> list[Path]:
    base = (root or ROOT) / "modules"
    if not base.is_dir():
        return []
    return sorted(path for path in base.iterdir() if (path / ".git").is_dir())


def main() -> int:
    if not network_allowed():
        print("module updates skipped (network disabled)")
        return 0
    repos = module_repos()
    if not repos:
        print("no module repositories found")
        return 0
    failed = False
    for repo in repos:
        completed = subprocess.run(
            ["git", "-C", str(repo), "fetch", "--dry-run"],
            check=False,
        )
        if completed.returncode != 0:
            failed = True
            print(f"update check failed: {repo.name}")
    print("module update check complete")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
