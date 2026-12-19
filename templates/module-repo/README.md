# skylar-module-<exact-name>

An independent project in the SKYLAR ecosystem.

- Status: experimental
- Contract: version 1.x
- This module runs without the central SKYLAR repository, database and secrets.
- This repository is the canonical source for the module code.
- Integration adapters live in the central `skylar` repository.

## Purpose

<One paragraph: the module id (E0x or Mxx), its single job and what it does not do.>

## Quick start

```bash
uv sync --frozen
cp .env.example .env
uv run skylar-module-<name>
```

The module listens on `127.0.0.1:<port>` from `MODULE_<NAME>_PORT` (loopback only
by default). `GET /health` and `GET /capabilities` describe the running service.
The standalone demo is in `scripts/demo.py`; see `docs/standalone-demo.md`.

## Contract

This module implements SKYLAR module contract v1. The frozen schemas and the
shared test kit live in `contracts/modules/v1/`; do not edit the copy.
`tests/contract/` runs the kit against the module.

## Security and data

- Egress: `MODULE_<NAME>_ALLOWED_HOSTS` defaults to empty (no outbound network).
- Data folder: `${SKYLAR_HOME}/modules/<name>`; never the central vault or database.
- Risks and controls: `docs/security.md`. Licences: `docs/licence-assessment.md`.
- Tests: `docs/testing.md`.

## Licence

MIT. See `LICENSE`.
