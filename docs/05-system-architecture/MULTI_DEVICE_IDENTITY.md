# Multi-Device Identity Model

SKYLAR is single-user, but a user may have more than one device. This document defines how devices are paired and revoked.

## Concepts

- One user account (local, single-user).
- Many device tokens, one per device.
- Each device token has its own rate limit bucket (Phase 12.4).
- A device token can be revoked without affecting other devices.

## Pairing a new device

1. The new device requests a pairing code from the API.
2. The user approves the pairing on an already-trusted device.
3. The API issues a scoped device token.
4. The token is stored on the new device only.

## Revoking a lost device

1. Run `uv run python scripts/devices.py revoke --device <id>`.
2. The token is invalidated immediately.
3. Other devices keep working.

## Open questions

- How to pair a second laptop when no trusted device is online.
- Whether a recovery code is needed for total device loss.

These are not yet implemented. This document is a design note.