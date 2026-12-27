# skylar-module-data

An independent project in the SKYLAR ecosystem: module **E10 — Data Management and Persistence**.

| Field | Value |
|---|---|
| Module ID | E10 |
| Module name | Data Management and Persistence |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-data` |
| Current status | PROPOSED independent repository; capability exists in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Own persistence adapters, migrations, backups and namespace-isolated storage ports.

## Scope and responsibilities
- SQLAlchemy async engine (SQLite/PostgreSQL), row models, Alembic migrations, backup/restore metadata, export/delete helpers, managed adapters.
- Extract: persistence abstraction, migration tooling, backup manifest/verification and managed database adapter.

## Requirements
Derived requirement from Parts 2–4; original data-store requirements in `idea/part-07-costs-data-tooling-risks.md` and ledger in `idea/part-06-implementation-plan.md`.

## Architecture
Module owns database engine, migration state, backup manifests and storage configuration. It does NOT own the meaning of conversation, memory, document or task rows (those belong to E01–E05, E02, E07). Central keeps vault ownership and export/delete authorisation. Requires repository interfaces and per-domain adapters first.

## Dependencies
No required core dependency. SQLite default; PostgreSQL optional through `DATABASE_URL`.

## Interfaces (API boundary)
Managed storage operations by domain namespace, migration status, export/import, backup verify. Avoid exposing arbitrary SQL.

## Permissions
The central vault is not opened to arbitrary modules. Module access is scoped through adapters or domain APIs. Backup passphrases and database paths stay private.

## Security boundaries
Namespace isolation; migration/model parity; export/delete confirmation; backup verify and wrong passphrase rejection; SQLite/PostgreSQL adapter parity when available.

## Configuration
Own `.env.example`; library/service that runs against SQLite with no central app; must not be required for other modules to run standalone.

## Integration approach
Stays central longer — storage ports only in Wave 3; domain modules keep row ownership; no raw cross-module DB access. Needs A8 PostgreSQL parity (PostgreSQL 16.2 was proven on 18 December 2026; re-check evidence in audit).

## Repository naming and URL
- Repository: `skylar-module-data`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository. Capability IMPLEMENTED in central monolith; repository not created; intended to stay central longer.

## Verification status
Central capability verified by `test_migrations.py`, `test_data_export.py`, `test_backup.py`; PostgreSQL parity/restore proven earlier (18 December 2026); 3 PostgreSQL tests were skipped in the 2026-12-26 audit without a test DB URL. Independent module not implemented.

## Remaining work
- Split `db.py` by domain; define storage ports; separate E10 managed persistence from domain-owned schemas; add adapter tests; create repository only after approval.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
Existing data model documented in `docs/architecture/MODULE_DATA_OWNERSHIP.md`.

## Notes
Extraction complexity: High. Existing code: `backend/api/skylar_api/db.py`, `models.py`, `backend/api/migrations/`, `backend/scripts/backup.py`, export/delete routes; tests `test_migrations.py`, `test_data_export.py`, `test_backup.py`.
