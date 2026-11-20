"""Settings read from environment variables, with safe local defaults.

A `.env` file in the project root is loaded first, without overriding a variable
that is already set, so `uv run` and a real shell both behave the same. Phase 3
replaces this with validated settings; for now it is a frozen dataclass so nothing
can change a value halfway through a request.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def load_env_file(path: Path) -> None:
    """Read `KEY=value` lines into the environment, never overriding a real variable.

    Deliberately small: no interpolation, no line continuation, no dependency. A
    value wrapped in single or double quotes loses the quotes, and blank lines and
    `#` comments are skipped, which is everything `.env.example` uses.
    """
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _default_database() -> Path:
    return PROJECT_ROOT / "data" / "skylar.db"


@dataclass(frozen=True)
class Settings:
    """Everything the skeleton needs, and nothing else."""

    provider: str = "ollama"
    # Chosen from docs/benchmarks.md: the only model measured as responsive on this CPU.
    model: str = "llama3.2:1b"
    ollama_url: str = "http://127.0.0.1:11434"
    database_path: Path = field(default_factory=_default_database)
    access_token: str = ""

    @classmethod
    def from_env(cls) -> Settings:
        """Read the same variable names that `.env.example` lists."""
        load_env_file(PROJECT_ROOT / ".env")
        # `or` rather than a default: `.env.example` lists these names with empty
        # values, and an empty SKYLAR_DATABASE would otherwise mean "the current
        # folder" instead of the database file.
        return cls(
            provider=os.environ.get("SKYLAR_PROVIDER") or "ollama",
            model=os.environ.get("OLLAMA_MODEL") or cls.model,
            ollama_url=os.environ.get("OLLAMA_BASE_URL") or "http://127.0.0.1:11434",
            database_path=Path(os.environ.get("SKYLAR_DATABASE") or _default_database()),
            access_token=os.environ.get("SKYLAR_ACCESS_TOKEN") or "",
        )
