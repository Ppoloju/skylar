# skylar-module-software-engineering

An independent project in the SKYLAR ecosystem: module **M12 — Software Engineering Intelligence**.

| Field | Value |
|---|---|
| Module ID | M12 |
| Module name | Software Engineering Intelligence |
| Series | M-series (specialised intelligence and engineering module) |
| Proposed/actual repository | `skylar-module-software-engineering` |
| Current status | IMPLEMENTED as an independent repository (DevPilot MVP, thin central adapter) |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Specialised module catalog (M01–M17)](../../architecture/SPECIALISED_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/SPECIALISED_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Assist repository understanding, review and maintenance. The implemented read-only subsystem is named DevPilot.

## Scope and responsibilities
Implemented (DevPilot MVP): static repository scans (Python AST; token-based JavaScript/TypeScript; basic symbols for Go, Rust, Java, C#, Ruby and PHP); Git facts; dependency and config checks; shell/container checks; offline dependency advisories; high-entropy secret redaction; `.devpilotignore` and baseline suppressions; JSON, Markdown and SARIF reports; scan compare; `repo.next` task suggestions; session analysis; static `contract.check` readiness checklist; optional adapters for installed ruff, mypy, gitleaks, semgrep, trivy and opt-in pytest.

## Requirements
Derived requirement from Parts 2–4 (proposed scope). Original specification scope: `idea/part-05-repository-and-setup.md` and the implementation ledger `idea/part-06-implementation-plan.md`. D4 resolved: DevPilot is a read-only subsystem inside M12.

## Architecture
- Technology: Python 3.12, FastAPI, Pydantic, uv; static mode needs no LLM and makes no outbound calls.
- Standalone execution: Works without central SKYLAR in static mode; demo and CI scan scripts exist.
- Hardware class: Lightweight CPU for static analysis.
- Complexity: High
- Roadmap breadth: not all 18 planned DevPilot capability areas exist yet.

## Dependencies
Optional: E03 for LLM assistance (not required by the MVP), E11 for external docs (off by default).

## Interfaces (API boundary)
Implemented: `repo.scan` (async/stream, idempotency), `repo.report`, `repo.compare`, `session.analyse`, `repo.next`, `contract.check`.

## Permissions
Declares tools, risk levels, allowed hosts (default none), ports and heavy/light flag in `module.yaml`; central enforces declared permissions. Anything that changes state is mock-only until a human approves each action.

## Security boundaries
Read-only by default; no repository code execution unless optional pytest adapter is explicitly enabled; no full JS/TS AST; Go/Rust/Java/C#/Ruby/PHP get basic symbol extraction only; `contract.check` is a file checklist, not a live handshake. DevPilot is a subsystem inside M12, not a separate repository (D4).

## Configuration
Own `.env.example` with names and safe defaults only; no secrets in Git; data under `${SKYLAR_HOME}/modules/m12`. `config/modules.yaml` has an enabled `m12` record with a token hash, all six capability scopes, a `start` block and the checkout `${SKYLAR_HOME}/modules/m12` (a local directory junction to `modules/skylar-module-software-engineering`; its ignored `.env` holds the module settings and matching token hash).

## Integration approach
Central thin adapter + registry pin + scoped token + feature flag (default off) through Contract v1 when approved; no direct database or vault access; no duplicate ownership. Wave 1A (MVP) candidate (planning estimate).

## Repository naming and URL
- Repository: `skylar-module-software-engineering`
- GitHub: https://github.com/Ppoloju/skylar-module-software-engineering
- Local clone: `modules/skylar-module-software-engineering/`

## Implementation status
**IMPLEMENTED** as an independent module v0.1.0 (contract v1.0.0) with a thin central adapter. Enabled `config/modules.yaml` record exists; not a Git submodule.

## Verification status
Module checks passed (ruff, format, mypy, pytest — 100 tests) in the 2026-12-26 audit; central adapter/routes/view and browser stream tests exist (real-module stream test needs env flags).

## Remaining work
- No `.gitmodules`; optional adapters depend on installed tools; several scanner/language limits documented.
- Remaining DevPilot roadmap breadth (not all 18 planned capability areas).
- Register the submodule only with approval.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
Independent module evidence: `modules/skylar-module-software-engineering/README.md`, `docs/api.md`, `docs/architecture.md`, `docs/testing.md`, `docs/stage-c-report.md`.

## Notes
Wave: Wave 1A (MVP). Research basis: DevPilot research — `docs/research/devpilot/`.
