"""Rotate, revoke, list and audit central module tokens.

    uv run python scripts/module_tokens.py rotate --module m12 --label 2026-12
    uv run python scripts/module_tokens.py revoke --module m12 --label 2026-10
    uv run python scripts/module_tokens.py list --module m12
    uv run python scripts/module_tokens.py audit --limit 20

The new plain token is written to the ignored runtime token file
(SKYLAR_MODULE_TOKEN_DIR, default backend/data/module-tokens) with mode 0600.
The central database stores only its SHA-256 hash. For m12 and llm the same
hash is synced into the module data directory's hash-only tokens.json and
token-audit.jsonl, so rotation is accepted and revocation returns 401 without a
manual second step. The plain token is never printed; `rotate` prints the hash
once for auditing.
"""

from __future__ import annotations

import argparse
import asyncio
import sys

from core.config import Settings
from skylar_api.db import Database
from skylar_api.modules.tokens import ModuleTokenService


async def _run(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database-url",
        default=None,
        help="override DATABASE_URL/SKYLAR_DATABASE for this command only",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    rotate = sub.add_parser("rotate", help="create a new active module token")
    rotate.add_argument("--module", required=True)
    rotate.add_argument("--label", required=True)

    revoke = sub.add_parser("revoke", help="revoke one module token label")
    revoke.add_argument("--module", required=True)
    revoke.add_argument("--label", required=True)

    listing = sub.add_parser("list", help="list module token metadata and states")
    listing.add_argument("--module", default=None)

    audit = sub.add_parser("audit", help="show module token audit events")
    audit.add_argument("--limit", type=int, default=50)

    options = parser.parse_args(argv)
    settings = Settings.from_env()
    url = options.database_url or settings.db_url
    database = Database(url)
    service = ModuleTokenService(database, settings.module_token_dir, settings.module_data_dirs)
    try:
        if options.command == "rotate":
            result = await service.rotate(options.module, options.label)
            print(f"module:      {result['module_id']}")
            print(f"label:       {result['label']}")
            print(f"status:      {result['status']}")
            print(f"fingerprint: {result['fingerprint']}")
            print(f"token_hash:  {result['token_hash']}")
            print(
                f"runtime token file: {settings.module_token_dir / (result['module_id'] + '.json')}"
            )
            if result["module_id"] in settings.module_data_dirs:
                data_dir = settings.module_data_dirs[result["module_id"]]
                print(f"module token store: {data_dir / 'tokens.json'}")
            print(
                "Plain token was not printed. The module store now accepts the new "
                "hash; revoke old labels after the switch."
            )
            return 0
        if options.command == "revoke":
            result = await service.revoke(options.module, options.label)
            print(f"revoked {result['module_id']}:{result['label']} ({result['fingerprint']})")
            return 0
        if options.command == "list":
            rows = await service.list_tokens(options.module)
            if not rows:
                print("no module tokens")
                return 0
            for row in rows:
                print(
                    f"{row['module_id']:<8} {row['label']:<24} {row['status']:<9} "
                    f"{row['fingerprint']}"
                )
            return 0
        events = await service.audit(options.limit)
        if not events:
            print("no module token audit events")
            return 0
        for event in events:
            print(
                f"{event['created_at']}  {event['tool']}  {event['state']}  "
                f"{event['inputs_summary']}"
            )
        return 0
    except ValueError as error:
        print(f"!! {error}", file=sys.stderr)
        return 1
    finally:
        await database.dispose()


def main(argv: list[str] | None = None) -> int:
    return asyncio.run(_run(list(sys.argv[1:] if argv is None else argv)))


if __name__ == "__main__":
    raise SystemExit(main())
