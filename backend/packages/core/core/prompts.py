"""Prompts live in `prompts/`, one file per version, never inline in code.

`prompts/chat.v1.md` is the current chat prompt. A change that could alter
behaviour gets a new version (`chat.v2.md`) instead of an edit, so a diff shows
exactly which prompt produced which answer. The loader refuses names that could
escape the folder, which keeps prompt selection from becoming a file read.
"""

from __future__ import annotations

import re
from pathlib import Path

from core.errors import ConfigError

__all__ = ["PROMPTS_DIR", "load_prompt"]

# `prompts/` sits beside `api/` and `packages/` in the backend, so the folder is
# found from this file rather than from the project root.
PROMPTS_DIR = Path(__file__).resolve().parents[3] / "prompts"

# Lowercase only, no dots or slashes: a prompt name can never be a path.
_NAME = re.compile(r"^[a-z][a-z0-9_-]*$")


def load_prompt(name: str, version: int = 1, *, directory: Path | None = None) -> str:
    """Read `<name>.v<version>.md` and return its text, or explain what is missing.

    `directory` lets tests point at a temporary folder; the real app uses `prompts/`.
    """
    if not _NAME.match(name):
        raise ConfigError(
            f"prompt name {name!r} must start with a letter and use only "
            "lowercase letters, digits, '-' or '_'"
        )
    if version < 1:
        raise ConfigError("prompt versions start at 1")

    folder = PROMPTS_DIR if directory is None else directory
    path = folder / f"{name}.v{version}.md"
    if not path.is_file():
        available = sorted(item.name for item in folder.glob("*.md")) if folder.is_dir() else []
        listing = ", ".join(available) or "none"
        raise ConfigError(
            f"prompt {name!r} version {version} not found at {path}; available: {listing}"
        )

    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise ConfigError(f"prompt file {path} is empty")
    return text
