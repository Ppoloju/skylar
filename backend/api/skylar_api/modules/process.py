"""Start a registry module as a child process with its token in the environment.

The plain runtime token is read from the protected token file and injected as
`SKYLAR_MODULE_<ID>_TOKEN` through the child environment. It is never added to
the command arguments. Central master secrets and other modules' token
variables are removed from the child environment first.
"""

from __future__ import annotations

import logging
import os
import subprocess
from collections.abc import Mapping
from pathlib import Path

from core.config import load_env_file
from core.logging import register_secrets
from core.module_tokens import read_runtime_token, verify_module_token
from skylar_api.modules.registry import ModuleRecord

__all__ = ["ModuleProcessError", "build_module_env", "start_module"]

log = logging.getLogger("skylar.modules.process")

_CENTRAL_SECRET_KEYS = frozenset(
    {
        "DATABASE_URL",
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY",
    }
)


class ModuleProcessError(RuntimeError):
    """Raised when a module process cannot be prepared or started."""


def _is_central_key(key: str) -> bool:
    return key in _CENTRAL_SECRET_KEYS or key.startswith("SKYLAR_")


def _is_module_token_key(key: str) -> bool:
    return key.startswith("MODULE_") and (key.endswith("_TOKEN") or key.endswith("_TOKEN_HASH"))


def _runtime_token(record: ModuleRecord, token_dir: Path) -> str:
    if not record.enabled:
        raise ModuleProcessError(f"module {record.id} is disabled")
    if not record.auth.token_hash:
        raise ModuleProcessError(f"module {record.id} has no registry token_hash")
    token = read_runtime_token(token_dir, record.id)
    if token is None:
        raise ModuleProcessError(
            f"no runtime token file for module {record.id}; rotate a token first"
        )
    if not token:
        raise ModuleProcessError(f"module {record.id} token is cleared or revoked")
    if not verify_module_token(token, record.auth.token_hash):
        raise ModuleProcessError(
            f"module {record.id} runtime token does not match registry token_hash"
        )
    register_secrets([token, record.auth.token_hash])
    return token


def build_module_env(
    record: ModuleRecord,
    token_dir: Path,
    *,
    base_env: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Build the child environment with only this module's token injected."""
    env = dict(os.environ if base_env is None else base_env)
    for key in list(env):
        if _is_module_token_key(key):
            env.pop(key, None)
    if record.start is not None and record.start.env_file is not None:
        try:
            load_env_file(record.start.env_file, env=env)
        except OSError as error:
            raise ModuleProcessError(f"could not read env file for module {record.id}") from error
    for key in list(env):
        if _is_central_key(key):
            env.pop(key, None)
    env[record.auth.token_env] = _runtime_token(record, token_dir)
    return env


def start_module(
    record: ModuleRecord,
    *,
    token_dir: Path,
    base_env: Mapping[str, str] | None = None,
) -> subprocess.Popen[bytes]:
    """Start one module record as a child process and return the process handle."""
    if record.start is None:
        raise ModuleProcessError(f"module {record.id} has no start configuration")
    child_env = build_module_env(record, token_dir, base_env=base_env)
    token = child_env[record.auth.token_env]
    command = list(record.start.command)
    if any(token in argument for argument in command):
        raise ModuleProcessError(f"module {record.id} command must not contain the token")
    working_dir = record.start.working_dir
    log.info(
        "module process starting",
        extra={"module_id": record.id, "working_dir": str(working_dir)},
    )
    try:
        process = subprocess.Popen(command, cwd=working_dir, env=child_env)
    except OSError as error:
        log.warning(
            "module process failed to start",
            extra={"module_id": record.id, "error_type": type(error).__name__},
        )
        raise ModuleProcessError(f"could not start module {record.id}") from error
    log.info("module process started", extra={"module_id": record.id, "pid": process.pid})
    return process
