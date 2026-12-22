"""Build an offline install bundle from the local checkout.

Run: uv run python scripts/airgap_bundle.py --target dist/airgap
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Files every offline install needs.
FILES = (
    ".env.example",
    "setup/README.md",
    "backend/pyproject.toml",
    "backend/uv.lock",
)
DIRS = ("backend/prompts", "frontend/dist", "voices")
MODULE_IGNORE = shutil.ignore_patterns(
    ".venv",
    ".git",
    "data",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
)


def build(target: Path) -> dict[str, object]:
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    copied: list[str] = []
    for name in FILES:
        source = ROOT / name
        if source.is_file():
            destination = target / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            copied.append(name)
    for name in DIRS:
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, target / name)
            copied.append(name)
    modules_root = ROOT / "modules"
    if modules_root.is_dir():
        for module in sorted(modules_root.iterdir()):
            if not module.is_dir() or not (module / "pyproject.toml").is_file():
                continue
            name = f"modules/{module.name}"
            shutil.copytree(module, target / name, ignore=MODULE_IGNORE)
            copied.append(name)
    hashes = {
        path.relative_to(target).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(target.rglob("*"))
        if path.is_file()
    }
    manifest = {"root": str(ROOT), "items": copied, "hashes": hashes, "offline": True}
    (target / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def verify(target: Path) -> list[str]:
    """Return problems found in a bundle folder."""
    manifest_path = target / "manifest.json"
    if not manifest_path.is_file():
        return ["manifest.json is missing"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    hashes = manifest.get("hashes")
    if not isinstance(hashes, dict) or not hashes:
        return ["manifest has no file hashes"]
    problems: list[str] = []
    for name, expected in sorted(hashes.items()):
        path = target / name
        if not path.is_file():
            problems.append(f"missing: {name}")
            continue
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            problems.append(f"hash mismatch: {name}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="dist/airgap", help="bundle folder to create")
    parser.add_argument("--verify", action="store_true", help="check an existing bundle")
    args = parser.parse_args()
    target = Path(args.target)
    if not target.is_absolute():
        target = ROOT / target
    if args.verify:
        problems = verify(target)
        if problems:
            for problem in problems:
                print(problem)
            return 1
        print(f"Bundle verified: {target}")
        return 0
    manifest = build(target)
    print(f"Bundle written to {target} ({len(manifest['items'])} item(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
