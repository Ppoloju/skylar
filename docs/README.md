# SKYLAR documentation index

Welcome to the SKYLAR documentation system. Every document belongs to one development stage, so you can follow the project from original idea to current implementation and future roadmap.

**Start here:** [`PROJECT_KNOWLEDGE.md`](PROJECT_KNOWLEDGE.md) — the central knowledge map that connects all stages.

## The documentation lifecycle

| # | Stage | Folder | Purpose |
|---|---|---|---|
| 1 | Idea and vision | [`01-idea-and-vision/`](01-idea-and-vision/README.md) | Original specification, vision, requirements, ledger (protected records in [`idea/`](01-idea-and-vision/idea/README.md)) |
| 2 | Research and discovery | [`02-research-and-discovery/`](02-research-and-discovery/README.md) | Research branches, reference repositories, research profiles |
| 3 | Requirements and scope | [`03-requirements-and-scope/`](03-requirements-and-scope/README.md) | Requirements, scope classes, module boundaries |
| 4 | Planning and feasibility | [`04-planning-and-feasibility/`](04-planning-and-feasibility/README.md) | Waves, effort, resources, readiness, risks |
| 5 | System architecture | [`05-system-architecture/`](05-system-architecture/README.md) | Central platform, module ecosystem, AI/LLM architecture, contracts |
| 6 | Engineering and design | [`06-engineering-and-design/`](06-engineering-and-design/README.md) | Engineering, API, repository, security and release standards |
| 7 | Implementation | [`07-implementation/`](07-implementation/README.md) | Implementation status, ledger, code map, gaps |
| 8 | Modules and integration | [`08-modules-and-integration/`](08-modules-and-integration/README.md) | 28 module specifications (one file per planned repository) and the central platform |
| 9 | Testing and evaluation | [`09-testing-and-evaluation/`](09-testing-and-evaluation/README.md) | Test suites, benchmarks, evaluation tooling, verification evidence |
| 10 | Security and reliability | [`10-security-and-reliability/`](10-security-and-reliability/README.md) | Security controls, privacy, reliability, backups |
| 11 | Releases and current state | [`11-releases-and-current-state/`](11-releases-and-current-state/README.md) | Release history and current verified status |
| 12 | Roadmap and evolution | [`12-roadmap-and-evolution/`](12-roadmap-and-evolution/README.md) | Remaining work, deferred capabilities, future roadmap |

## Cross-cutting records

| Location | Purpose |
|---|---|
| [`decisions/`](decisions/README.md) | ADR log index, approval decisions D1–D10, open questions |
| [`archive/`](archive/README.md) | Historical records and how they are preserved |
| [`reports/`](reports/README.md) | Part 1–10 reports, audits and the dated centralization report |
| [`MIGRATION_REGISTER.md`](MIGRATION_REGISTER.md) | Source-to-destination mapping and disposition for every document |
| [`DOCUMENTATION_STANDARD.md`](DOCUMENTATION_STANDARD.md) | Documentation ownership, writing rules and workflow |
| [`SKYLAR_MASTER_BLUEPRINT.md`](SKYLAR_MASTER_BLUEPRINT.md) | Consolidated project reference (supporting summary) |

## Authoritative document ownership

| Subject | Authoritative location |
|---|---|
| Original vision | `idea/` and [`01-idea-and-vision/`](01-idea-and-vision/README.md) |
| Research | [`02-research-and-discovery/`](02-research-and-discovery/README.md) |
| Requirements | [`03-requirements-and-scope/`](03-requirements-and-scope/README.md) and `idea/` |
| Planning | [`04-planning-and-feasibility/`](04-planning-and-feasibility/README.md) |
| System architecture and AI/LLM architecture | [`05-system-architecture/`](05-system-architecture/README.md) and `architecture/` |
| Engineering specifications | [`06-engineering-and-design/`](06-engineering-and-design/README.md) |
| Implementation | [`07-implementation/`](07-implementation/README.md) |
| Module specifications | [`08-modules-and-integration/`](08-modules-and-integration/README.md) |
| Security | [`10-security-and-reliability/`](10-security-and-reliability/README.md) |
| Testing and benchmarks | [`09-testing-and-evaluation/`](09-testing-and-evaluation/README.md) |
| Releases | [`11-releases-and-current-state/`](11-releases-and-current-state/README.md) |
| Future capabilities | [`12-roadmap-and-evolution/`](12-roadmap-and-evolution/README.md) |
| Pending decisions | [`decisions/`](decisions/README.md) |
| Historical records | [`archive/`](archive/README.md) |

## Where to find things

- **Original ideas and research:** [`idea/`](01-idea-and-vision/idea/README.md) and [`02-research-and-discovery/`](02-research-and-discovery/README.md).
- **Detailed architecture and standards:** [`architecture/`](architecture/README.md) (indexed from stage 5 and 6).
- **Planning and workflow history:** [`roadmap/`](roadmap/part-10/README.md) (indexed from stage 4 and 12).
- **Module details:** [`08-modules-and-integration/modules/`](08-modules-and-integration/modules/).
- **Historical reports:** [`reports/`](reports/README.md) and [`archive/`](archive/README.md).
- **Current status:** root [`README.md` §15](../README.md#15-current-development-status) and the [latest audit](reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md).

## How the project evolves

Every new idea, requirement, decision, implementation or test enters the matching stage. Documents link to the stage before and after them, so a reader can always trace a capability from `idea` to `verified`. The rules are in [`DOCUMENTATION_STANDARD.md`](DOCUMENTATION_STANDARD.md).
