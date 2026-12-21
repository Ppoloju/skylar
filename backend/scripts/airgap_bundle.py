"""Build an offline install bundle from the local checkout.

Run: uv run python scripts/airgap_bundle.py --target dist/airgap
"""

from __future__ import annotations

import argparse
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
    manifest = {"root": str(ROOT), "items": copied, "offline": True}
    (target / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="dist/airgap", help="bundle folder to create")
    args = parser.parse_args()
    target = Path(args.target)
    if not target.is_absolute():
        target = ROOT / target
    manifest = build(target)
    print(f"Bundle written to {target} ({len(manifest['items'])} item(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
