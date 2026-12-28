# skylar-module-security-compliance

An independent project in the SKYLAR ecosystem: module **M14 — Intelligent Vulnerability Assessment and Security Compliance**.

| Field | Value |
|---|---|
| Module ID | M14 |
| Module name | Intelligent Vulnerability Assessment and Security Compliance |
| Series | M-series (specialised intelligence and engineering module) |
| Proposed/actual repository | `skylar-module-security-compliance` |
| Current status | PROPOSED independent repository; not implemented |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Specialised module catalog (M01–M17)](../../architecture/SPECIALISED_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/SPECIALISED_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Defensive vulnerability assessment, dependency security and compliance mapping. Hosts the SentinelMind research subproject.

## Scope and responsibilities
SCA; dependency and configuration checks; compliance mapping; risk prioritisation; security reports; defensive threat intelligence; SentinelMind research subproject.

## Requirements
Derived requirement from Parts 2–4 (proposed scope). Original specification scope: `idea/part-05-repository-and-setup.md` and the implementation ledger `idea/part-06-implementation-plan.md`. D3 resolved: SentinelMind stays inside M14 as a mock-only subproject.

## Architecture
- Technology: Python API; optional local scanner adapters; SentinelMind keeps its Python AI + Java Spring Boot design inside `sentinelmind/`.
- Standalone execution: Synthetic vulnerable dependency manifest and sample SBOM; SentinelMind mock-only demo.
- Hardware class: Lightweight CPU for scanning; SentinelMind platform is a heavy workload (JVM + Python) and starts on demand.
- Complexity: Medium–High
- SentinelMind is SCAFFOLDED/specification only: no runnable code. Separate `skylar-module-sentinelmind` repository is NOT proposed.

## Dependencies
Optional: E09 audit, E11 for public advisory fetch with allow-list, M13. No direct vault access.

## Interfaces (API boundary)
`vulnerability.scan`, `compliance.map`, `risk.prioritise`, `report.create`; SentinelMind tools remain mock-only.

## Permissions
Declares tools, risk levels, allowed hosts (default none), ports and heavy/light flag in `module.yaml`; central enforces declared permissions. Anything that changes state is mock-only until a human approves each action.

## Security boundaries
SentinelMind is NOT a separate module or repository. It stays inside M14 at `sentinelmind/` with `mode: mock_only`, `allowed_hosts: []`, ports 8710 (Python AI) and 8711 (Java platform), and no access to central DB/vault/secrets. Platform security enforcement stays E09; controlled red-team testing stays M15; no live exploitation.

## Configuration
Own `.env.example` with names and safe defaults only; no secrets in Git; data under `${SKYLAR_HOME}/modules/<name>`.

## Integration approach
Central thin adapter + registry pin + scoped token + feature flag (default off) through Contract v1 when approved; no direct database or vault access; no duplicate ownership. Wave 3 base; SentinelMind Wave 4 candidate (planning estimate).

## Repository naming and URL
- Repository: `skylar-module-security-compliance`
- GitHub: not created (proposed)
- Local clone: none

## Implementation status
**PROPOSED** — no repository, code or verification exists. All capabilities below are planned scope, not delivered functionality.

## Verification status
Not implemented; not verified. Listed planned tests are acceptance targets for future work.

## Remaining work
All module work remains: create repository only after explicit owner approval, implement capabilities, add tests, run Stage C standalone verification, then integrate through a central adapter behind a default-off flag.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
No code or repository exists. Catalog and research profiles are the only evidence.

## Notes
Wave: Wave 3 base; SentinelMind Wave 4. Research basis: Branch G — `docs/research/cybersecurity/README.md`; SentinelMind notes in `docs/archive/reports/post-part-10/...` and `modules/sentinelmind/`.
