"""Typed settings, read from the environment and validated before anything starts.

Names are the ones `.env.example` lists; blank values mean "use the default", so
copying the example file still works. An invalid value raises `ConfigError` with
the variable name in the message instead of a Pydantic traceback, because a
start-up failure is the first thing a new user sees.
"""

from __future__ import annotations

import ipaddress
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    ValidationInfo,
    field_validator,
    model_validator,
)
from pydantic import ValidationError as PydanticValidationError

from core.errors import ConfigError
from core.module_tokens import read_runtime_token

__all__ = [
    "PROJECT_ROOT",
    "Settings",
    "address_allowed",
    "check_bind",
    "load_env_file",
    "skylar_home",
]

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _home_from_source(source: Mapping[str, str]) -> Path:
    """The SKYLAR home folder from a settings source, or the repository root."""
    raw = source.get("SKYLAR_HOME", "").strip()
    return Path(raw) if raw else PROJECT_ROOT.parent


def skylar_home() -> Path:
    """The SKYLAR home folder: `SKYLAR_HOME` from the shell or `backend/.env`."""
    raw = os.environ.get("SKYLAR_HOME", "").strip()
    if raw:
        return Path(raw)
    env: dict[str, str] = {}
    load_env_file(PROJECT_ROOT / ".env", env=env)
    return _home_from_source(env)


DEFAULT_PROVIDER: Literal["ollama", "fake"] = "fake"
# Chosen from the benchmarks in idea.md Appendix L: the only model measured as
# responsive on this CPU.
DEFAULT_MODEL = "llama3.2:1b"
DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_CLOUD_BASE_URL = "https://api.openai.com/v1"
DEFAULT_CLOUD_MODEL = "gpt-4o-mini"
DEFAULT_M12_BASE_URL = "http://127.0.0.1:8823"
DEFAULT_LLM_BASE_URL = "http://127.0.0.1:8801"

# A token below this length is a word a stranger can guess. The app refuses to
# start with one, and the message says how to make a better one.
MIN_TOKEN_LENGTH = 24

# Phase 9.3: the programs `run_command` may start, by name. Anything else is
# refused before a person is even asked. Names, not paths: a path would let a
# copy of a listed program anywhere on disk slip through.
DEFAULT_TOOL_COMMANDS: tuple[str, ...] = ("git", "python", "python3", "pytest", "uv")

# The page the API serves, plus the Vite dev server the Phase 5 UI will use.
DEFAULT_CORS_ORIGINS = (
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://127.0.0.1:8000",
    "http://localhost:8000",
)

# Which environment variable feeds which field. Used for defaults and messages.
ENV_NAMES: dict[str, str] = {
    "provider": "SKYLAR_PROVIDER",
    "model": "OLLAMA_MODEL",
    "ollama_url": "OLLAMA_BASE_URL",
    "cloud_base_url": "OPENAI_BASE_URL",
    "cloud_model": "OPENAI_MODEL",
    "llm_mode": "LLM_MODE",
    "monthly_cloud_budget": "MONTHLY_CLOUD_BUDGET",
    "first_token_timeout_s": "LLM_FIRST_TOKEN_TIMEOUT_S",
    "database_path": "SKYLAR_DATABASE",
    "database_url": "DATABASE_URL",
    "workspace_dir": "WORKSPACE_DIR",
    "tool_command_allowlist": "TOOL_COMMAND_ALLOWLIST",
    "tool_approval_ttl_s": "TOOL_APPROVAL_TTL_S",
    "cors_origins": "CORS_ORIGINS",
    "max_request_bytes": "MAX_REQUEST_BYTES",
    "rate_limit_per_minute": "RATE_LIMIT_PER_MINUTE",
    "chat_rate_limit_per_minute": "CHAT_RATE_LIMIT_PER_MINUTE",
    "device_rate_limit_per_minute": "SKYLAR_DEVICE_RATE_LIMIT_PER_MINUTE",
    "context_window": "CONTEXT_WINDOW",
    "context_max_chars": "CONTEXT_MAX_CHARS",
    "voice_enabled": "VOICE_ENABLED",
    "whisper_model": "WHISPER_MODEL",
    "whisper_device": "WHISPER_DEVICE",
    "whisper_compute_type": "WHISPER_COMPUTE_TYPE",
    "whisper_cpu_threads": "WHISPER_CPU_THREADS",
    "whisper_language": "WHISPER_LANGUAGE",
    "piper_binary": "PIPER_BINARY",
    "piper_voice": "PIPER_VOICE",
    "voice_dir": "VOICE_DIR",
    "speech_speed": "SPEECH_SPEED",
    "memory_enabled": "MEMORY_ENABLED",
    "embedding_model": "EMBEDDING_MODEL",
    "embedding_provider": "EMBEDDING_PROVIDER",
    "memory_token_budget": "MEMORY_TOKEN_BUDGET",
    "memory_max_items": "MEMORY_MAX_ITEMS",
    "memory_min_score": "MEMORY_MIN_SCORE",
    "knowledge_enabled": "KNOWLEDGE_ENABLED",
    "knowledge_token_budget": "KNOWLEDGE_TOKEN_BUDGET",
    "knowledge_max_items": "KNOWLEDGE_MAX_ITEMS",
    "knowledge_min_score": "KNOWLEDGE_MIN_SCORE",
    "max_document_bytes": "MAX_DOCUMENT_BYTES",
    "allow_unauthenticated": "SKYLAR_ALLOW_UNAUTHENTICATED",
    "max_concurrent_runs": "SKYLAR_MAX_CONCURRENT_RUNS",
    "agent_tokens_per_day": "SKYLAR_AGENT_TOKENS_PER_DAY",
    "agent_runs_per_day": "SKYLAR_AGENT_RUNS_PER_DAY",
    "searxng_url": "SEARXNG_URL",
    "access_token": "SKYLAR_ACCESS_TOKEN",
    "openai_api_key": "OPENAI_API_KEY",
    "anthropic_api_key": "ANTHROPIC_API_KEY",
    "bind_host": "SKYLAR_BIND_HOST",
    "allow_remote": "SKYLAR_ALLOW_REMOTE",
    "remote_allowlist": "SKYLAR_REMOTE_ALLOWLIST",
    "tls_cert": "SKYLAR_TLS_CERT",
    "tls_key": "SKYLAR_TLS_KEY",
    "use_module_m12": "USE_MODULE_M12",
    "use_module_llm": "USE_MODULE_LLM",
    "network_allowed": "SKYLAR_NETWORK_ALLOWED",
    "m12_base_url": "SKYLAR_MODULE_M12_URL",
    "m12_token": "SKYLAR_MODULE_M12_TOKEN",
    "llm_base_url": "SKYLAR_MODULE_LLM_URL",
    "llm_token": "SKYLAR_MODULE_LLM_TOKEN",
    "m12_timeout_s": "SKYLAR_MODULE_M12_TIMEOUT_S",
    "m12_max_retries": "SKYLAR_MODULE_M12_MAX_RETRIES",
    "module_token_dir": "SKYLAR_MODULE_TOKEN_DIR",
    "m12_data_dir": "SKYLAR_MODULE_M12_DATA_DIR",
    "llm_data_dir": "SKYLAR_MODULE_LLM_DATA_DIR",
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


def _default_voices() -> Path:
    """Piper voice files live beside the checkout, git-ignored like local data."""
    return PROJECT_ROOT / "voices"


def _default_module_token_dir() -> Path:
    """Protected central runtime files for rotated module tokens."""
    return PROJECT_ROOT / "data" / "module-tokens"


def _default_m12_data_dir(home: Path | None = None) -> Path:
    """M12 module data folder, which holds its hash-only tokens.json."""
    base = home if home is not None else skylar_home()
    return base / "modules" / "skylar-module-software-engineering" / "data"


def _default_llm_data_dir(home: Path | None = None) -> Path:
    """E03 LLM module data folder, which holds its hash-only tokens.json."""
    base = home if home is not None else skylar_home()
    return base / "modules" / "skylar-module-llm" / "data"


def default_database_url(path: Path) -> str:
    """A SQLite URL that works on Windows as well as Linux."""
    return f"sqlite+aiosqlite:///{path.as_posix()}"


def _normalise_database_url(value: str) -> str:
    """Accept the usual spellings, store one the async drivers understand."""
    value = value.strip()
    if not value:
        return ""
    if value.startswith("postgres://"):
        value = "postgresql+asyncpg://" + value[len("postgres://") :]
    elif value.startswith("postgresql://"):
        value = "postgresql+asyncpg://" + value[len("postgresql://") :]
    elif value.startswith("sqlite:///"):
        value = "sqlite+aiosqlite:///" + value[len("sqlite:///") :]
    if not value.startswith(("sqlite+aiosqlite:///", "postgresql+asyncpg://")):
        raise ValueError("must be a sqlite+aiosqlite:/// or postgresql+asyncpg:// URL")
    return value


def _value(source: Mapping[str, str], name: str, default: str) -> str:
    """The variable's value, or the default when it is unset or blank."""
    return source.get(name, "").strip() or default


def _list(source: Mapping[str, str], name: str, default: tuple[str, ...]) -> tuple[str, ...]:
    """A comma-separated setting, with blanks removed so a trailing comma is harmless."""
    raw = source.get(name, "").strip()
    if not raw:
        return default
    return tuple(part.strip() for part in raw.split(",") if part.strip())


def _parse_ip(host: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    """An IP address, or None for a name that is not one."""
    try:
        return ipaddress.ip_address(host.strip().strip("[]"))
    except ValueError:
        return None


def _is_loopback(host: str) -> bool:
    host = host.strip().lower()
    if host == "localhost":
        return True
    address = _parse_ip(host)
    return address is not None and address.is_loopback


def _matches(host: str, allowlist: tuple[str, ...]) -> bool:
    """Whether an IP address matches one allow-list entry (an IP or a CIDR)."""
    address = _parse_ip(host)
    if address is None:
        return False
    for raw in allowlist:
        entry = raw.strip()
        if not entry:
            continue
        try:
            if "/" in entry:
                if address in ipaddress.ip_network(entry, strict=False):
                    return True
            elif address == ipaddress.ip_address(entry):
                return True
        except ValueError:
            continue
    return False


def address_allowed(host: str, allowlist: tuple[str, ...]) -> bool:
    """Phase 12.2: loopback or a listed address may reach the API."""
    return _is_loopback(host) or _matches(host, allowlist)


def check_bind(host: str, *, allow_remote: bool, allowlist: tuple[str, ...]) -> str:
    """Return the bind host, or refuse it with a message naming the setting to fix.

    Phase 12.2: loopback is the default. A non-loopback bind needs the explicit
    switch and must itself be on the allow-list. A wildcard address is always
    refused: name the one overlay address instead.
    """
    value = host.strip()
    if value in ("0.0.0.0", "::", "[::]"):
        raise ValueError(
            "SKYLAR_BIND_HOST must name one address, not every interface (0.0.0.0 or ::)"
        )
    if _is_loopback(value):
        return value
    if not allow_remote:
        raise ValueError("SKYLAR_BIND_HOST is not loopback; set SKYLAR_ALLOW_REMOTE=1 to allow it")
    if not allowlist:
        raise ValueError(
            "SKYLAR_BIND_HOST is not loopback; add the address to SKYLAR_REMOTE_ALLOWLIST"
        )
    if _parse_ip(value) is None:
        raise ValueError(
            "SKYLAR_BIND_HOST must be an IP address (for example a Tailscale address) or localhost"
        )
    if not _matches(value, allowlist):
        raise ValueError(f"SKYLAR_BIND_HOST {value} is not in SKYLAR_REMOTE_ALLOWLIST")
    return value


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
    # A cold local model is loaded into memory before it can answer, which takes
    # far longer than the gap between tokens; the router waits this long for the
    # first one and then the strict 60 s per-chunk timeout applies.
    first_token_timeout_s: float = Field(default=300.0, gt=0)
    database_path: Path = Field(default_factory=_default_database)
    # PostgreSQL URL when you run one; empty means "use the SQLite file above".
    database_url: str = ""
    workspace_dir: Path = Field(default_factory=_default_workspace)
    # `run_command` starts only these programs. Stored lowercase and without
    # duplicates, the way the tool compares them.
    tool_command_allowlist: tuple[str, ...] = DEFAULT_TOOL_COMMANDS
    # How long a tool call may wait for a person. At the deadline the gate records
    # a denial, so an ignored approval can never be used later.
    tool_approval_ttl_s: float = Field(default=300.0, gt=0, le=3600)
    searxng_url: str = ""
    cors_origins: tuple[str, ...] = DEFAULT_CORS_ORIGINS
    max_request_bytes: int = Field(default=1_000_000, ge=1024)
    rate_limit_per_minute: int = Field(default=120, ge=1)
    chat_rate_limit_per_minute: int = Field(default=12, ge=1)
    # Phase 12.4: one bucket per paired device, separate from the client address,
    # so one phone cannot spend the whole address's allowance or another's.
    device_rate_limit_per_minute: int = Field(default=60, ge=1)
    context_window: int = Field(default=20, ge=2)
    context_max_chars: int = Field(default=24_000, ge=500)
    # Phase 6: both engines run locally; only recorded audio crosses the browser.
    voice_enabled: bool = True
    # `tiny.en` is the measured default on a 4-core machine: it is the fastest
    # option that still transcribes the sample phrases correctly. `base` is more
    # tolerant of accents but takes about twice as long, which breaks the 5 s target.
    whisper_model: str = "tiny.en"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    # Two threads measured faster than four on this CPU; more threads contend.
    whisper_cpu_threads: int = Field(default=2, ge=1, le=32)
    # Empty means "let Whisper detect the language".
    whisper_language: str = ""
    piper_binary: str = "piper"
    # Public domain (LJ Speech, trained from scratch); replaces the research-only
    # Lessac default. Piper's COMMERCIAL_USE.md lists it; Appendix G records it.
    piper_voice: str = "en_US-ljspeech-medium"
    voice_dir: Path = Field(default_factory=_default_voices)
    speech_speed: float = Field(default=1.0, gt=0, le=2)
    # Phase 7: memory is recalled into the prompt, always inside a fixed budget.
    memory_enabled: bool = True
    # `nomic-embed-text` is already pulled, so documents and memories stay local.
    embedding_model: str = "nomic-embed-text"
    # `hashing` is the offline stand-in: same interface, no model, no network.
    embedding_provider: Literal["ollama", "hashing"] = "ollama"
    memory_token_budget: int = Field(default=600, ge=0, le=4000)
    memory_max_items: int = Field(default=6, ge=0, le=50)
    memory_min_score: float = Field(default=0.15, ge=-1, le=1)
    # Phase 7 documents: a passage is cited only above the score, and the whole
    # block stays inside the budget so a big PDF cannot crowd out the question.
    knowledge_enabled: bool = True
    knowledge_token_budget: int = Field(default=900, ge=0, le=6000)
    knowledge_max_items: int = Field(default=4, ge=0, le=20)
    knowledge_min_score: float = Field(default=0.2, ge=-1, le=1)
    max_document_bytes: int = Field(default=20 * 1024 * 1024, ge=1, le=100 * 1024 * 1024)
    # Phase 10.8: two agent runs at once is what a 2-core laptop carries
    # (Appendix H), and the day's caps are a few dozen runs at an agent's own
    # per-run token budget, so a loop or a stuck coordinator cannot bill the day.
    max_concurrent_runs: int = Field(default=2, ge=1, le=16)
    agent_tokens_per_day: int = Field(default=150_000, ge=1)
    agent_runs_per_day: int = Field(default=50, ge=1)
    # A token is required; this switch exists so a developer can opt out on purpose.
    allow_unauthenticated: bool = False
    # Phase 12.2 (ADR-011): loopback only by default. A phone reaches the API
    # through a private overlay network, so a non-loopback bind needs the switch
    # and the bind address itself on the allow-list.
    bind_host: str = "127.0.0.1"
    allow_remote: bool = False
    remote_allowlist: tuple[str, ...] = ()
    # Phase 12.3: browsers allow the microphone only on HTTPS (or localhost), so
    # a phone needs TLS. Both paths are required together; empty means plain HTTP.
    tls_cert: Path | None = None
    tls_key: Path | None = None
    # Secrets, so that printing or logging the settings object cannot leak them.
    access_token: SecretStr = SecretStr("")
    openai_api_key: SecretStr = SecretStr("")
    anthropic_api_key: SecretStr = SecretStr("")
    # Central adapter proof for M12 DevPilot. Off by default; the module stays
    # standalone until this flag is turned on.
    use_module_m12: bool = False
    # E03 LLM module adapter: same configuration path as M12, off by default.
    use_module_llm: bool = False
    # Outbound network access. Off by default so a fresh install stays local.
    network_allowed: bool = False
    m12_base_url: str = DEFAULT_M12_BASE_URL
    m12_token: SecretStr = SecretStr("")
    m12_timeout_s: float = Field(default=120.0, gt=0)
    m12_max_retries: int = Field(default=2, ge=0, le=10)
    llm_base_url: str = DEFAULT_LLM_BASE_URL
    llm_token: SecretStr = SecretStr("")
    module_token_dir: Path = Field(default_factory=_default_module_token_dir)
    m12_data_dir: Path = Field(default_factory=_default_m12_data_dir)
    llm_data_dir: Path = Field(default_factory=_default_llm_data_dir)

    @field_validator("access_token")
    @classmethod
    def _access_token_must_be_long(cls, value: SecretStr) -> SecretStr:
        """Refuse a weak token; an empty one is refused where the app starts."""
        token = value.get_secret_value()
        if token and len(token) < MIN_TOKEN_LENGTH:
            raise ValueError(
                f"must be at least {MIN_TOKEN_LENGTH} characters; make one with "
                'python -c "import secrets; print(secrets.token_urlsafe(32))"'
            )
        return value

    @field_validator("model")
    @classmethod
    def _model_must_be_named(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name a model, for example llama3.2:1b")
        return value

    @field_validator("ollama_url", "cloud_base_url", "m12_base_url", "llm_base_url")
    @classmethod
    def _url_must_be_http(cls, value: str) -> str:
        value = value.strip().rstrip("/")
        if not value.startswith(("http://", "https://")):
            raise ValueError("must start with http:// or https://")
        return value

    @field_validator("database_url")
    @classmethod
    def _database_url_is_supported(cls, value: str) -> str:
        return _normalise_database_url(value)

    @property
    def db_url(self) -> str:
        """The async SQLAlchemy URL: `DATABASE_URL` wins, else the SQLite file."""
        return self.database_url or default_database_url(self.database_path)

    @field_validator("tls_cert", "tls_key", mode="before")
    @classmethod
    def _blank_tls_path_means_http(cls, value: object) -> object:
        """A blank variable turns TLS off; a relative path is under the project root."""
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        if isinstance(value, str):
            path = Path(value.strip())
            return path if path.is_absolute() else PROJECT_ROOT / path
        return value

    @model_validator(mode="after")
    def _tls_pair_and_files_exist(self) -> Settings:
        """Phase 12.3: a certificate and key come as a pair, and both must exist."""
        if (self.tls_cert is None) != (self.tls_key is None):
            raise ValueError("set both SKYLAR_TLS_CERT and SKYLAR_TLS_KEY, or leave both empty")
        for name, path in (("SKYLAR_TLS_CERT", self.tls_cert), ("SKYLAR_TLS_KEY", self.tls_key)):
            if path is not None and not path.is_file():
                raise ValueError(f"{name} file not found: {path}")
        return self

    @property
    def tls_enabled(self) -> bool:
        """True when both the certificate and its key are configured."""
        return self.tls_cert is not None and self.tls_key is not None

    @field_validator("remote_allowlist")
    @classmethod
    def _remote_allowlist_entries_are_addresses(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        """Keep IP addresses and CIDR networks only; blanks and repeats are dropped."""
        entries: list[str] = []
        for raw in value:
            entry = raw.strip()
            if not entry:
                continue
            try:
                if "/" in entry:
                    ipaddress.ip_network(entry, strict=False)
                else:
                    ipaddress.ip_address(entry)
            except ValueError as error:
                raise ValueError(
                    f"SKYLAR_REMOTE_ALLOWLIST entry {entry!r} must be an IP address or CIDR"
                ) from error
            if entry not in entries:
                entries.append(entry)
        return tuple(entries)

    @model_validator(mode="after")
    def _bind_host_is_local_or_allow_listed(self) -> Settings:
        checked = check_bind(
            self.bind_host, allow_remote=self.allow_remote, allowlist=self.remote_allowlist
        )
        # Frozen model: write the stripped host through object.__setattr__.
        object.__setattr__(self, "bind_host", checked)
        return self

    @field_validator("tool_command_allowlist")
    @classmethod
    def _tool_commands_are_names(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        """Keep program names only: a path or a whole command line would defeat the list.

        `run_command` takes an argument list and never a shell, so one entry is
        one program. Blank entries are dropped (a trailing comma is harmless) and
        a list that ends up empty is refused rather than silently disabling the
        tool.
        """
        names: list[str] = []
        for raw in value:
            name = raw.strip().casefold()
            if not name:
                continue
            if any(separator in name for separator in ("/", "\\")) or any(
                character.isspace() for character in name
            ):
                raise ValueError(
                    f"{raw.strip()!r} must be a program name, not a path or a command line"
                )
            if name not in names:
                names.append(name)
        if not names:
            raise ValueError("list at least one program, for example git, python, uv")
        return tuple(names)

    @field_validator(
        "database_path",
        "workspace_dir",
        "voice_dir",
        "module_token_dir",
        "m12_data_dir",
        "llm_data_dir",
        mode="before",
    )
    @classmethod
    def _blank_path_means_default(cls, value: object, info: ValidationInfo) -> object:
        if isinstance(value, str) and value.strip():
            return value
        if value is None or (isinstance(value, str) and not value.strip()):
            defaults = {
                "database_path": _default_database,
                "workspace_dir": _default_workspace,
                "voice_dir": _default_voices,
                "module_token_dir": _default_module_token_dir,
                "m12_data_dir": _default_m12_data_dir,
                "llm_data_dir": _default_llm_data_dir,
            }
            return defaults[str(info.field_name)]()
        return value

    @property
    def module_data_dirs(self) -> dict[str, Path]:
        """The module data folders that receive rotated token hashes."""
        return {"m12": self.m12_data_dir, "llm": self.llm_data_dir}

    def secret_values(self) -> list[str]:
        """The plain values of every configured secret, for the log redactor."""
        values = [
            secret.get_secret_value()
            for secret in (self.access_token, self.openai_api_key, self.anthropic_api_key)
            if secret.get_secret_value()
        ]
        if self.m12_token.get_secret_value():
            values.append(self.m12_token.get_secret_value())
        if self.llm_token.get_secret_value():
            values.append(self.llm_token.get_secret_value())
        for module_id in ("m12", "llm"):
            runtime = read_runtime_token(self.module_token_dir, module_id)
            if runtime:
                values.append(runtime)
        return values

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """Load `.env` (never overriding the shell), then read and validate.

        `env` lets tests pass a fixed environment instead of the real one.
        """
        source: dict[str, str] = dict(os.environ if env is None else env)
        load_env_file(PROJECT_ROOT / ".env", env=source)
        home = _home_from_source(source)
        values: dict[str, object] = {
            "provider": _value(source, "SKYLAR_PROVIDER", DEFAULT_PROVIDER),
            "model": _value(source, "OLLAMA_MODEL", DEFAULT_MODEL),
            "ollama_url": _value(source, "OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL),
            "cloud_base_url": _value(source, "OPENAI_BASE_URL", DEFAULT_CLOUD_BASE_URL),
            "cloud_model": _value(source, "OPENAI_MODEL", DEFAULT_CLOUD_MODEL),
            "llm_mode": _value(source, "LLM_MODE", "local-only"),
            "monthly_cloud_budget": _value(source, "MONTHLY_CLOUD_BUDGET", "0"),
            "first_token_timeout_s": _value(source, "LLM_FIRST_TOKEN_TIMEOUT_S", "300"),
            "database_path": _value(source, "SKYLAR_DATABASE", str(_default_database())),
            "database_url": _value(source, "DATABASE_URL", ""),
            "workspace_dir": _value(source, "WORKSPACE_DIR", str(_default_workspace())),
            "tool_command_allowlist": _list(
                source, "TOOL_COMMAND_ALLOWLIST", DEFAULT_TOOL_COMMANDS
            ),
            "tool_approval_ttl_s": _value(source, "TOOL_APPROVAL_TTL_S", "300"),
            "searxng_url": _value(source, "SEARXNG_URL", ""),
            "cors_origins": _list(source, "CORS_ORIGINS", DEFAULT_CORS_ORIGINS),
            "max_request_bytes": _value(source, "MAX_REQUEST_BYTES", "1000000"),
            "rate_limit_per_minute": _value(source, "RATE_LIMIT_PER_MINUTE", "120"),
            "chat_rate_limit_per_minute": _value(source, "CHAT_RATE_LIMIT_PER_MINUTE", "12"),
            "device_rate_limit_per_minute": _value(
                source, "SKYLAR_DEVICE_RATE_LIMIT_PER_MINUTE", "60"
            ),
            "context_window": _value(source, "CONTEXT_WINDOW", "20"),
            "context_max_chars": _value(source, "CONTEXT_MAX_CHARS", "24000"),
            "voice_enabled": _value(source, "VOICE_ENABLED", "1"),
            "whisper_model": _value(source, "WHISPER_MODEL", "tiny.en"),
            "whisper_device": _value(source, "WHISPER_DEVICE", "cpu"),
            "whisper_compute_type": _value(source, "WHISPER_COMPUTE_TYPE", "int8"),
            "whisper_cpu_threads": _value(source, "WHISPER_CPU_THREADS", "2"),
            "whisper_language": _value(source, "WHISPER_LANGUAGE", ""),
            "piper_binary": _value(source, "PIPER_BINARY", "piper"),
            "piper_voice": _value(source, "PIPER_VOICE", "en_US-ljspeech-medium"),
            "voice_dir": _value(source, "VOICE_DIR", str(_default_voices())),
            "speech_speed": _value(source, "SPEECH_SPEED", "1"),
            "memory_enabled": _value(source, "MEMORY_ENABLED", "1"),
            "embedding_model": _value(source, "EMBEDDING_MODEL", "nomic-embed-text"),
            "embedding_provider": _value(source, "EMBEDDING_PROVIDER", "ollama"),
            "memory_token_budget": _value(source, "MEMORY_TOKEN_BUDGET", "600"),
            "memory_max_items": _value(source, "MEMORY_MAX_ITEMS", "6"),
            "memory_min_score": _value(source, "MEMORY_MIN_SCORE", "0.15"),
            "knowledge_enabled": _value(source, "KNOWLEDGE_ENABLED", "1"),
            "knowledge_token_budget": _value(source, "KNOWLEDGE_TOKEN_BUDGET", "900"),
            "knowledge_max_items": _value(source, "KNOWLEDGE_MAX_ITEMS", "4"),
            "knowledge_min_score": _value(source, "KNOWLEDGE_MIN_SCORE", "0.2"),
            "max_document_bytes": _value(source, "MAX_DOCUMENT_BYTES", str(20 * 1024 * 1024)),
            "allow_unauthenticated": _value(source, "SKYLAR_ALLOW_UNAUTHENTICATED", "0"),
            "bind_host": _value(source, "SKYLAR_BIND_HOST", "127.0.0.1"),
            "allow_remote": _value(source, "SKYLAR_ALLOW_REMOTE", "0"),
            "remote_allowlist": _list(source, "SKYLAR_REMOTE_ALLOWLIST", ()),
            "tls_cert": _value(source, "SKYLAR_TLS_CERT", ""),
            "tls_key": _value(source, "SKYLAR_TLS_KEY", ""),
            "max_concurrent_runs": _value(source, "SKYLAR_MAX_CONCURRENT_RUNS", "2"),
            "agent_tokens_per_day": _value(source, "SKYLAR_AGENT_TOKENS_PER_DAY", "150000"),
            "agent_runs_per_day": _value(source, "SKYLAR_AGENT_RUNS_PER_DAY", "50"),
            "access_token": _value(source, "SKYLAR_ACCESS_TOKEN", ""),
            "openai_api_key": _value(source, "OPENAI_API_KEY", ""),
            "anthropic_api_key": _value(source, "ANTHROPIC_API_KEY", ""),
            "use_module_m12": _value(
                source, "USE_MODULE_M12", _value(source, "SKYLAR_USE_MODULE_M12", "0")
            ),
            "use_module_llm": _value(
                source, "USE_MODULE_LLM", _value(source, "SKYLAR_USE_MODULE_LLM", "0")
            ),
            "network_allowed": _value(source, "SKYLAR_NETWORK_ALLOWED", "0"),
            "m12_base_url": _value(
                source,
                "SKYLAR_MODULE_M12_URL",
                _value(
                    source,
                    "MODULE_SOFTWARE_ENGINEERING_URL",
                    _value(source, "M12_BASE_URL", DEFAULT_M12_BASE_URL),
                ),
            ),
            "m12_token": _value(
                source,
                "SKYLAR_MODULE_M12_TOKEN",
                _value(
                    source,
                    "MODULE_SOFTWARE_ENGINEERING_TOKEN",
                    _value(source, "M12_TOKEN", ""),
                ),
            ),
            "m12_timeout_s": _value(
                source,
                "SKYLAR_MODULE_M12_TIMEOUT_S",
                _value(
                    source,
                    "MODULE_SOFTWARE_ENGINEERING_TIMEOUT_S",
                    _value(source, "M12_TIMEOUT_S", "120"),
                ),
            ),
            "m12_max_retries": _value(source, "SKYLAR_MODULE_M12_MAX_RETRIES", "2"),
            "llm_base_url": _value(source, "SKYLAR_MODULE_LLM_URL", DEFAULT_LLM_BASE_URL),
            "llm_token": _value(source, "SKYLAR_MODULE_LLM_TOKEN", ""),
            "module_token_dir": _value(
                source, "SKYLAR_MODULE_TOKEN_DIR", str(_default_module_token_dir())
            ),
            "m12_data_dir": _value(
                source,
                "SKYLAR_MODULE_M12_DATA_DIR",
                _value(
                    source,
                    "MODULE_SOFTWARE_ENGINEERING_DATA_DIR",
                    str(_default_m12_data_dir(home)),
                ),
            ),
            "llm_data_dir": _value(
                source,
                "SKYLAR_MODULE_LLM_DATA_DIR",
                _value(source, "MODULE_LLM_DATA_DIR", str(_default_llm_data_dir(home))),
            ),
        }
        # Fall back to the module port when no explicit URL was given.
        if not values["m12_base_url"]:
            port = source.get("MODULE_SOFTWARE_ENGINEERING_PORT")
            if port:
                values["m12_base_url"] = f"http://127.0.0.1:{port}"
        try:
            return cls.model_validate(values)
        except PydanticValidationError as error:
            raise ConfigError(_readable_errors(error)) from error
