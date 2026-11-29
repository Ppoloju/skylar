"""Small helpers that the scripts share and the tests can reuse without
touching the app at run-time."""

from __future__ import annotations

from core.config import Settings


def require_access_token(settings: Settings) -> None:
    """Raise when the API would refuse to start without a token."""
    if not settings.access_token.get_secret_value():
        raise RuntimeError("SKYLAR_ACCESS_TOKEN is empty")
