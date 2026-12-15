"""Phase 12.4: per-device tokens for phones and other clients.

A device token is a random secret handed out once at pairing. Only its SHA-256
hash is stored, so a copy of the database does not contain a usable token. Each
row can be revoked on its own without touching the master token or other devices.
"""

from __future__ import annotations

import hashlib
import secrets

__all__ = ["TOKEN_PREFIX", "hash_device_token", "new_device_token"]

TOKEN_PREFIX = "skylar-device-"


def new_device_token() -> str:
    """Make one new device token, long enough to resist guessing."""
    return f"{TOKEN_PREFIX}{secrets.token_urlsafe(32)}"


def hash_device_token(token: str) -> str:
    """The value stored in the database for a device token."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
