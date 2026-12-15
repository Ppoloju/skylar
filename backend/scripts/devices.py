#!/usr/bin/env python
"""Phase 12.4: pair, list and revoke per-device tokens from the laptop.

    uv run python scripts/devices.py pair phone
    uv run python scripts/devices.py list
    uv run python scripts/devices.py revoke <device-id>

A paired token is printed once. Give it to that one browser (paste it into the
token box on the phone); it is stored there in sessionStorage. Revoking it makes
the phone's next request return 401 while the desktop master token keeps working.
Only a SHA-256 hash is stored, so the token cannot be read back later.
"""

from __future__ import annotations

import argparse
import asyncio
import sys

from core.config import Settings
from skylar_api.db import Database
from skylar_api.devices import hash_device_token, new_device_token


async def _run(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    pair = sub.add_parser("pair", help="make one token for one device")
    pair.add_argument("name", help="a short name, for example phone")
    sub.add_parser("list", help="show paired devices")
    revoke = sub.add_parser("revoke", help="revoke one device token")
    revoke.add_argument("device_id")
    options = parser.parse_args(argv)

    settings = Settings.from_env()
    database = Database(settings.db_url)
    try:
        if options.command == "pair":
            name = options.name.strip()
            if not name:
                print("!! give the device a name, for example phone", file=sys.stderr)
                return 1
            token = new_device_token()
            row = await database.create_device(name=name, token_hash=hash_device_token(token))
            print(f"device id: {row.id}")
            print(f"name:      {row.name}")
            print(f"token:     {token}")
            print("This token is shown once. Paste it into the token box in that browser.")
            return 0
        if options.command == "list":
            rows = await database.list_devices()
            if not rows:
                print("no paired devices")
                return 0
            for row in rows:
                state = "revoked" if row.revoked_at else "active"
                print(f"{row.id}  {state:<7}  {row.name}")
            return 0
        if not await database.revoke_device(options.device_id):
            print(f"!! no device with id {options.device_id}", file=sys.stderr)
            return 1
        print(f"revoked {options.device_id}")
        return 0
    finally:
        await database.dispose()


def main(argv: list[str] | None = None) -> int:
    return asyncio.run(_run(list(sys.argv[1:] if argv is None else argv)))


if __name__ == "__main__":
    raise SystemExit(main())
