"""Typed settings, read from the environment and validated before anything starts.

Names are the ones `.env.example` lists; blank values mean "use the default", so
copying the example file still works. An invalid value raises `ConfigError` with
the variable name in the message instead of a Pydantic traceback, because a
start-up failure is the first thing a new user sees.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationInfo, field_validator
from pydantic import ValidationError as PydanticValidationError

from core.errors import ConfigError

__all__ = [
    "PROJECT_ROOT",
    "Settings",
    "load_env_file",
]

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_PROVIDER: Literal["ollama", "fake"] = "ollama"
# Chosen from docs/benchmarks.md: the only model measured as responsive on this CPU.
DEFAULT_MODEL = "llama3.2:1b"
DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_CLOUD_BASE_URL = "https://api.openai.com/v1"
DEFAULT_CLOUD_MODEL = "gpt-4o-mini"

# Which environment variable feeds which field. Used for defaults and messages.
ENV_NAMES: dict[str, str] = {
    "provider": "SKYLAR_PROVIDER",
    "model": "OLLAMA_MODEL",
    "ollama_url": "OLLAMA_BASE_URL",
    "cloud_base_url": "OPENAI_BASE_URL",
    "cloud_model": "OPENAI_MODEL",
    "llm_mode": "LLM_MODE",
    "monthly_cloud_budget": "MONTHLY_CLOUD_BUDGET",
    "database_path": "SKYLAR_DATABASE",
    "workspace_dir": "WORKSPACE_DIR",
    "searxng_url": "SEARXNG_URL",
    "access_token": "SKYLAR_ACCESS_TOKEN",
    "openai_api_key": "OPENAI_API_KEY",
    "anthropic_api_key": "ANTHROPIC_API_KEY",
}


def load_env_file(path: Path, *, env: dict[str, str] | None = None) -> None:
    """Read `KEY=value` lines into the environment, never overriding a real variable.

    Deliberately small: no interpolation, no line continuation, no dependency. A
    value wrapped in single or double quotes loses the quotes, and blank lines and
    `#` comments are skipped, which is everything `.env.example` uses.
    """
    if not path.is_file():
        return
    target = os.environ if env is None else env
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in target:
            target[key] = value


def _default_database() -> Path:
    return PROJECT_ROOT / "data" / "skylar.db"


def _default_workspace() -> Path:
    return PROJECT_ROOT / "workspace"


def _value(source: Mapping[str, str], name: str, default: str) -> str:
    """The variable's value, or the default when it is unset or blank."""
    return source.get(name, "").strip() or default


def _readable_errors(error: PydanticValidationError) -> str:
    """One line per problem, using the environment variable name a user can fix."""
    lines: list[str] = []
    for problem in error.errors():
        field = str(problem["loc"][0]) if problem["loc"] else "settings"
        name = ENV_NAMES.get(field, field)
        lines.append(f"  - {name}: {problem['msg']}")
    return "Invalid configuration:\n" + "\n".join(lines)


class Settings(BaseModel):
    """Everything the assistant reads at start-up. Frozen: no mid-request changes."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    provider: Literal["ollama", "fake"] = DEFAULT_PROVIDER
    model: str = DEFAULT_MODEL
    ollama_url: str = DEFAULT_OLLAMA_URL
    cloud_base_url: str = DEFAULT_CLOUD_BASE_URL
    cloud_model: str = DEFAULT_CLOUD_MODEL
    # Local-only is the free default. A zero budget also means "never call the cloud".
    llm_mode: Literal["local-only", "cloud"] = "local-only"
    monthly_cloud_budget: float = Field(default=0.0, ge=0)
    database_path: Path = Field(default_factory=_default_database)
    workspace_dir: Path = Field(default_factory=_default_workspace)
    searxng_url: str = ""
    # Secrets, so that printing or logging the settings object cannot leak them.
    access_token: SecretStr = SecretStr("")
    openai_api_key: SecretStr = SecretStr("")
    anthropic_api_key: SecretStr = SecretStr("")

    @field_validator("model")
    @classmethod
    def _model_must_be_named(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name a model, for example llama3.2:1b")
        return value

    @field_validator("ollama_url", "cloud_base_url")
    @classmethod
    def _url_must_be_http(cls, value: str) -> str:
        value = value.strip().rstrip("/")
        if not value.startswith(("http://", "https://")):
            raise ValueError("must start with http:// or https://")
        return value

    @field_validator("database_path", "workspace_dir", mode="before")
    @classmethod
    def _blank_path_means_default(cls, value: object, info: ValidationInfo) -> object:
        if isinstance(value, str) and value.strip():
            return value
        if value is None or (isinstance(value, str) and not value.strip()):
            if info.field_name == "database_path":
                return _default_database()
            return _default_workspace()
        return value

    def secret_values(self) -> list[str]:
        """The plain values of every configured secret, for the log redactor."""
        return [
            secret.get_secret_value()
            for secret in (self.access_token, self.openai_api_key, self.anthropic_api_key)
            if secret.get_secret_value()
        ]

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """Load `.env` (never overriding the shell), then read and validate.

        `env` lets tests pass a fixed environment instead of the real one.
        """
        source: dict[str, str] = dict(os.environ if env is None else env)
        load_env_file(PROJECT_ROOT / ".env", env=source)
        values: dict[str, object] = {
            "provider": _value(source, "SKYLAR_PROVIDER", DEFAULT_PROVIDER),
            "model": _value(source, "OLLAMA_MODEL", DEFAULT_MODEL),
            "ollama_url": _value(source, "OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL),
            "cloud_base_url": _value(source, "OPENAI_BASE_URL", DEFAULT_CLOUD_BASE_URL),
            "cloud_model": _value(source, "OPENAI_MODEL", DEFAULT_CLOUD_MODEL),
            "llm_mode": _value(source, "LLM_MODE", "local-only"),
            "monthly_cloud_budget": _value(source, "MONTHLY_CLOUD_BUDGET", "0"),
            "database_path": _value(source, "SKYLAR_DATABASE", str(_default_database())),
            "workspace_dir": _value(source, "WORKSPACE_DIR", str(_default_workspace())),
            "searxng_url": _value(source, "SEARXNG_URL", ""),
            "access_token": _value(source, "SKYLAR_ACCESS_TOKEN", ""),
            "openai_api_key": _value(source, "OPENAI_API_KEY", ""),
            "anthropic_api_key": _value(source, "ANTHROPIC_API_KEY", ""),
        }
        try:
            return cls.model_validate(values)
        except PydanticValidationError as error:
            raise ConfigError(_readable_errors(error)) from error
