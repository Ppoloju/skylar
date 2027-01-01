"""Hash-only loader for the central module registry configuration.

The loader reads `config/modules.yaml`, checks every record before it can be
used, and accepts only a SHA-256 `auth.token_hash` for a module token. A plain
token field, a malformed hash or an unknown field is refused without repeating
the offending value in the error message.
"""

from __future__ import annotations

import ipaddress
import math
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import yaml

from core.config import PROJECT_ROOT, load_env_file
from core.module_tokens import MODULE_ID_RE

__all__ = [
    "REGISTRY_PATH",
    "ModuleAuth",
    "ModuleDataPolicy",
    "ModuleEgress",
    "ModuleLimits",
    "ModulePermissions",
    "ModuleRecord",
    "ModuleRegistry",
    "ModuleRegistryError",
    "ModuleStart",
    "load_registry",
]

REGISTRY_PATH = PROJECT_ROOT.parent / "config" / "modules.yaml"

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_ENV_REF = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")
_REPO_NAME = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_TOKEN_ENV = re.compile(r"^SKYLAR_MODULE_[A-Z0-9_]+_TOKEN$")
_SAFE_FIELD = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,30}$")


class ModuleRegistryError(ValueError):
    """Raised when the module registry file is not valid or not safe."""


@dataclass(frozen=True)
class ModuleStart:
    command: tuple[str, ...]
    working_dir: Path
    on_demand: bool = True
    idle_stop_s: int = 600
    heavy: bool = False
    env_file: Path | None = None


@dataclass(frozen=True)
class ModuleAuth:
    token_env: str
    token_hash: str
    scopes: tuple[str, ...] = ()


@dataclass(frozen=True)
class ModuleEgress:
    allowed_hosts: tuple[str, ...] = ()


@dataclass(frozen=True)
class ModuleDataPolicy:
    send: tuple[str, ...] = ()
    receive: tuple[str, ...] = ()


@dataclass(frozen=True)
class ModulePermissions:
    egress: ModuleEgress = field(default_factory=ModuleEgress)
    data: ModuleDataPolicy = field(default_factory=ModuleDataPolicy)


@dataclass(frozen=True)
class ModuleLimits:
    timeout_s: float = 120.0
    max_retries: int = 1
    max_concurrent_tasks: int = 1


@dataclass(frozen=True)
class ModuleRecord:
    id: str
    repo: str
    version: str
    contract: str
    enabled: bool
    transport: str
    base_url: str
    start: ModuleStart | None
    auth: ModuleAuth
    permissions: ModulePermissions
    limits: ModuleLimits
    depends_on: tuple[str, ...] = ()


@dataclass(frozen=True)
class ModuleRegistry:
    version: int
    modules: tuple[ModuleRecord, ...]

    def get(self, module_id: str) -> ModuleRecord | None:
        for module in self.modules:
            if module.id == module_id:
                return module
        return None

    def enabled(self) -> tuple[ModuleRecord, ...]:
        return tuple(module for module in self.modules if module.enabled)


def _safe_name(key: object) -> str:
    if isinstance(key, str) and _SAFE_FIELD.match(key):
        return key
    return "<invalid field>"


def _mapping(value: object, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ModuleRegistryError(f"{path}: must be a mapping")
    result: dict[str, Any] = {}
    for key, item in value.items():
        if not isinstance(key, str):
            raise ModuleRegistryError(f"{path}: keys must be strings")
        result[key] = item
    return result


def _only_fields(data: dict[str, Any], allowed: set[str], path: str) -> None:
    extra = sorted(set(data) - allowed)
    if not extra:
        return
    names = ", ".join(_safe_name(key) for key in extra)
    hint = " (only token_hash is accepted)" if path.endswith(".auth") else ""
    raise ModuleRegistryError(f"{path}: unknown field: {names}{hint}")


def _text(data: dict[str, Any], name: str, path: str) -> str:
    value = data.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ModuleRegistryError(f"{path}.{name}: must be a non-empty string")
    return value.strip()


def _optional_text(data: dict[str, Any], name: str, path: str) -> str | None:
    value = data.get(name)
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ModuleRegistryError(f"{path}.{name}: must be a non-empty string")
    return value.strip()


def _boolean(data: dict[str, Any], name: str, path: str, default: bool) -> bool:
    value = data.get(name, default)
    if not isinstance(value, bool):
        raise ModuleRegistryError(f"{path}.{name}: must be true or false")
    return value


def _integer(data: dict[str, Any], name: str, path: str, default: int, *, minimum: int) -> int:
    value = data.get(name, default)
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ModuleRegistryError(f"{path}.{name}: must be a whole number of at least {minimum}")
    return value


def _positive_number(data: dict[str, Any], name: str, path: str, default: float) -> float:
    value = data.get(name, default)
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value <= 0
    ):
        raise ModuleRegistryError(f"{path}.{name}: must be a number greater than zero")
    return float(value)


def _string_list(data: dict[str, Any], name: str, path: str) -> tuple[str, ...]:
    value = data.get(name, [])
    if not isinstance(value, list):
        raise ModuleRegistryError(f"{path}.{name}: must be a list of strings")
    result: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise ModuleRegistryError(f"{path}.{name}: each entry must be a non-empty string")
        result.append(item.strip())
    return tuple(result)


def _expand_path(value: str, path: str, home: Path) -> Path:
    expanded = value.replace("${SKYLAR_HOME}", str(home))
    if not expanded:
        raise ModuleRegistryError(f"{path}: must be a non-empty path")
    candidate = Path(expanded)
    return candidate if candidate.is_absolute() else home / candidate


def _module_path(value: str, path: str, home: Path, module_id: str, repo: str) -> Path:
    candidate = _expand_path(value, path, home)
    roots = {
        (home / "modules" / module_id).resolve(),
        (home / "modules" / repo).resolve(),
    }
    resolved = candidate.resolve()
    if not any(resolved == root or root in resolved.parents for root in roots):
        raise ModuleRegistryError(
            f"{path}: must stay under SKYLAR_HOME/modules/{module_id} or SKYLAR_HOME/modules/{repo}"
        )
    return candidate


def _is_loopback_host(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _default_token_env(module_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", module_id).upper()
    return f"SKYLAR_MODULE_{cleaned}_TOKEN"


def _parse_start(
    data: dict[str, Any], path: str, home: Path, module_id: str, repo: str
) -> ModuleStart:
    _only_fields(
        data,
        {"command", "working_dir", "on_demand", "idle_stop_s", "heavy", "env_file"},
        path,
    )
    raw_command = data.get("command")
    if not isinstance(raw_command, list) or not raw_command:
        raise ModuleRegistryError(f"{path}.command: must be a non-empty list of strings")
    command: list[str] = []
    for item in raw_command:
        if not isinstance(item, str) or not item.strip():
            raise ModuleRegistryError(f"{path}.command: each entry must be a non-empty string")
        command.append(item)
    working_dir = _module_path(
        _text(data, "working_dir", path), f"{path}.working_dir", home, module_id, repo
    )
    env_raw = _optional_text(data, "env_file", path)
    env_file = (
        _module_path(env_raw, f"{path}.env_file", home, module_id, repo)
        if env_raw is not None
        else None
    )
    return ModuleStart(
        command=tuple(command),
        working_dir=working_dir,
        on_demand=_boolean(data, "on_demand", path, True),
        idle_stop_s=_integer(data, "idle_stop_s", path, 600, minimum=0),
        heavy=_boolean(data, "heavy", path, False),
        env_file=env_file,
    )


def _parse_auth(
    data: dict[str, Any], path: str, module_id: str, enabled: bool, env: Mapping[str, str]
) -> ModuleAuth:
    _only_fields(data, {"token_env", "token_hash", "scopes"}, path)
    if "token_hash" not in data:
        raise ModuleRegistryError(f"{path}.token_hash: a SHA-256 hash is required")
    raw_hash = data["token_hash"]
    if not isinstance(raw_hash, str):
        raise ModuleRegistryError(
            f"{path}.token_hash: must be a 64-character lowercase SHA-256 hex digest"
        )
    referenced = "${" in raw_hash
    token_hash = (
        _ENV_REF.sub(lambda match: env.get(match.group(1), "").strip(), raw_hash).strip()
        if referenced
        else raw_hash.strip()
    )
    if not token_hash:
        if enabled and not referenced:
            raise ModuleRegistryError(f"{path}.token_hash: is required when the module is enabled")
    elif not _HEX64.match(token_hash):
        raise ModuleRegistryError(
            f"{path}.token_hash: must be a 64-character lowercase SHA-256 hex digest"
        )
    raw_env = _optional_text(data, "token_env", path)
    token_env = raw_env or _default_token_env(module_id)
    if not _TOKEN_ENV.match(token_env):
        raise ModuleRegistryError(f"{path}.token_env: must look like SKYLAR_MODULE_<ID>_TOKEN")
    return ModuleAuth(
        token_env=token_env,
        token_hash=token_hash,
        scopes=_string_list(data, "scopes", path),
    )


def _parse_permissions(data: dict[str, Any], path: str) -> ModulePermissions:
    _only_fields(data, {"egress", "data"}, path)
    egress = _mapping(data.get("egress", {}), f"{path}.egress")
    _only_fields(egress, {"allowed_hosts"}, f"{path}.egress")
    policy = _mapping(data.get("data", {}), f"{path}.data")
    _only_fields(policy, {"send", "receive"}, f"{path}.data")
    return ModulePermissions(
        egress=ModuleEgress(allowed_hosts=_string_list(egress, "allowed_hosts", f"{path}.egress")),
        data=ModuleDataPolicy(
            send=_string_list(policy, "send", f"{path}.data"),
            receive=_string_list(policy, "receive", f"{path}.data"),
        ),
    )


def _parse_limits(data: dict[str, Any], path: str) -> ModuleLimits:
    _only_fields(data, {"timeout_s", "max_retries", "max_concurrent_tasks"}, path)
    return ModuleLimits(
        timeout_s=_positive_number(data, "timeout_s", path, 120.0),
        max_retries=_integer(data, "max_retries", path, 1, minimum=0),
        max_concurrent_tasks=_integer(data, "max_concurrent_tasks", path, 1, minimum=1),
    )


def _parse_record(raw: object, index: int, home: Path, env: Mapping[str, str]) -> ModuleRecord:
    path = f"modules[{index}]"
    data = _mapping(raw, path)
    _only_fields(
        data,
        {
            "id",
            "repo",
            "version",
            "contract",
            "enabled",
            "transport",
            "base_url",
            "start",
            "auth",
            "permissions",
            "limits",
            "depends_on",
        },
        path,
    )
    module_id = _text(data, "id", path)
    if not MODULE_ID_RE.match(module_id):
        raise ModuleRegistryError(f"{path}.id: must be lowercase letters, digits, '_' or '-'")
    enabled = _boolean(data, "enabled", path, False)
    transport = _text(data, "transport", path)
    if transport != "http":
        raise ModuleRegistryError(f"{path}.transport: only http is supported")
    base_url = _text(data, "base_url", path).rstrip("/")
    if any(char.isspace() for char in base_url):
        raise ModuleRegistryError(f"{path}.base_url: must be an http or https URL")
    try:
        parts = urlsplit(base_url)
        port = parts.port
    except ValueError:
        raise ModuleRegistryError(f"{path}.base_url: must be an http or https URL") from None
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ModuleRegistryError(f"{path}.base_url: must be an http or https URL")
    if parts.username is not None or parts.password is not None:
        raise ModuleRegistryError(f"{path}.base_url: must not include credentials")
    if parts.query or parts.fragment:
        raise ModuleRegistryError(f"{path}.base_url: must not include a query or fragment")
    if parts.scheme == "http" and not _is_loopback_host(parts.hostname):
        raise ModuleRegistryError(f"{path}.base_url: plain http is only allowed on loopback")
    if port is not None and port < 1:
        raise ModuleRegistryError(f"{path}.base_url: port must be between 1 and 65535")
    repo = _text(data, "repo", path)
    if not _REPO_NAME.match(repo):
        raise ModuleRegistryError(f"{path}.repo: must be lowercase letters, digits, '_' or '-'")
    auth_data = _mapping(data.get("auth"), f"{path}.auth")
    auth = _parse_auth(auth_data, f"{path}.auth", module_id, enabled, env)
    raw_start = data.get("start")
    start = (
        _parse_start(_mapping(raw_start, f"{path}.start"), f"{path}.start", home, module_id, repo)
        if raw_start is not None
        else None
    )
    permissions = _parse_permissions(
        _mapping(data.get("permissions", {}), f"{path}.permissions"),
        f"{path}.permissions",
    )
    limits = _parse_limits(_mapping(data.get("limits", {}), f"{path}.limits"), f"{path}.limits")
    depends_on = _string_list(data, "depends_on", path)
    return ModuleRecord(
        id=module_id,
        repo=repo,
        version=_text(data, "version", path),
        contract=_text(data, "contract", path),
        enabled=enabled,
        transport=transport,
        base_url=base_url,
        start=start,
        auth=auth,
        permissions=permissions,
        limits=limits,
        depends_on=depends_on,
    )


def load_registry(path: Path | None = None, *, skylar_home: Path | None = None) -> ModuleRegistry:
    """Load and validate the registry file; a missing default file is empty."""
    target = path if path is not None else REGISTRY_PATH
    if not target.is_file():
        if path is None:
            return ModuleRegistry(version=1, modules=())
        raise ModuleRegistryError(f"module registry file not found: {target}")
    try:
        text = target.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ModuleRegistryError("could not read module registry file") from error
    try:
        loaded: Any = yaml.safe_load(text)
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        where = f" at line {mark.line + 1}" if mark is not None else ""
        raise ModuleRegistryError(f"invalid YAML in module registry{where}") from error
    data = _mapping(loaded if loaded is not None else {}, "registry")
    _only_fields(data, {"version", "modules"}, "registry")
    version = data.get("version")
    if isinstance(version, bool) or not isinstance(version, int) or version != 1:
        raise ModuleRegistryError("registry.version: must be 1")
    raw_modules = data.get("modules")
    if not isinstance(raw_modules, list):
        raise ModuleRegistryError("registry.modules: must be a list")
    env: dict[str, str] = dict(os.environ)
    load_env_file(PROJECT_ROOT / ".env", env=env)
    if skylar_home is not None:
        home = skylar_home
    else:
        raw_home = env.get("SKYLAR_HOME", "").strip()
        home = Path(raw_home) if raw_home else PROJECT_ROOT.parent
    modules: list[ModuleRecord] = []
    seen: set[str] = set()
    for index, raw in enumerate(raw_modules):
        record = _parse_record(raw, index, home, env)
        if record.id in seen:
            raise ModuleRegistryError(f"modules[{index}].id: duplicate module id")
        seen.add(record.id)
        modules.append(record)
    return ModuleRegistry(version=1, modules=tuple(modules))


def _version_tuple(value: str) -> tuple[int, int, int]:
    digits = ""
    for ch in value.strip():
        if ch.isdigit() or ch == ".":
            digits += ch
        else:
            break
    parts = ([*digits.split("."), "0", "0", "0"])[:3]
    out: list[int] = []
    for part in parts:
        try:
            out.append(int(part) if part else 0)
        except ValueError:
            out.append(0)
    return (out[0], out[1], out[2])


def contract_satisfied(contract: str, version: str) -> bool:
    """Return True when version satisfies a contract like '>=1.0 <2.0'."""
    v = _version_tuple(version)
    for cond in contract.split():
        cond = cond.strip()
        if not cond:
            continue
        if cond.startswith(">="):
            if not (v >= _version_tuple(cond[2:])):
                return False
        elif cond.startswith("<="):
            if not (v <= _version_tuple(cond[2:])):
                return False
        elif cond.startswith(">"):
            if not (v > _version_tuple(cond[1:])):
                return False
        elif cond.startswith("<"):
            if not (v < _version_tuple(cond[1:])):
                return False
        elif cond.startswith("=="):
            if v != _version_tuple(cond[2:]):
                return False
        else:
            if v != _version_tuple(cond):
                return False
    return True
