# SKYLAR Documentation Standard

**Status:** active, created 2026-12-27. This standard and [`CONTRIBUTING.md`](../CONTRIBUTING.md) define how SKYLAR documentation is owned, written and kept current.

## 1. One connected knowledge lifecycle

All project knowledge enters one of twelve lifecycle stages:

1. Idea and Original Vision → `01-idea-and-vision/`
2. Research and Discovery → `02-research-and-discovery/`
3. Requirements and Scope → `03-requirements-and-scope/`
4. Planning and Feasibility → `04-planning-and-feasibility/`
5. System Architecture → `05-system-architecture/`
6. Engineering and Design → `06-engineering-and-design/`
7. Implementation → `07-implementation/`
8. Modules and Integration → `08-modules-and-integration/`
9. Testing and Evaluation → `09-testing-and-evaluation/`
10. Security and Reliability → `10-security-and-reliability/`
11. Releases and Current State → `11-releases-and-current-state/`
12. Roadmap and Future Evolution → `12-roadmap-and-evolution/`

Plus cross-cutting areas: `decisions/` (pending decisions and ADR links), `archive/` (historical records), `reports/` (dated dated reports), and `idea/` (protected original specification, read-only).

## 2. Authoritative ownership

Each subject has exactly one authoritative owner. Other documents link to it and do not repeat its specification.

| Subject | Canonical location |
|---|---|
| Original vision and requirements | `idea/` (index: `idea/README.md`); stage map `01-idea-and-vision/` |
| Research | `02-research-and-discovery/` → `research/` |
| Requirements and scope | `03-requirements-and-scope/` and `idea/` |
| Planning and feasibility | `04-planning-and-feasibility/` and `roadmap/part-04/` |
| System architecture | `05-system-architecture/` → `architecture/` |
| AI/LLM architecture | `05-system-architecture/` and `architecture/` |
| Engineering specifications | `06-engineering-and-design/` and `architecture/` standards |
| Implementation | `07-implementation/`; the only ledger is `idea/part-06-implementation-plan.md` |
| Module specifications | `08-modules-and-integration/modules/` and `architecture/*_MODULE_CATALOG.md` |
| Security | `10-security-and-reliability/` and `architecture/*SECURITY*` |
| Testing and benchmarks | `09-testing-and-evaluation/` and `research/BENCHMARK_INVENTORY.md` |
| Releases | `11-releases-and-current-state/` |
| Completion status | Root `README.md` §15 and the latest dated report |
| Pending decisions | `decisions/` and `roadmap/part-04/APPROVAL_DECISION_REGISTER.md` |
| Future capabilities | `12-roadmap-and-evolution/` and `roadmap/part-10/` |
| Historical records | `archive/` and dated `reports/` |
| Central knowledge map | `docs/PROJECT_KNOWLEDGE.md` |
| Documentation index | `docs/README.md` |

## 3. Permanent rules

1. All new project knowledge must enter the appropriate lifecycle stage.
2. New ideas must link to their research and requirements where applicable.
3. Requirements must link to architecture and implementation.
4. Architectural changes must reference relevant decisions.
5. Implementation changes must update their canonical technical documentation.
6. Tests must connect to the capabilities they verify.
7. Current status must reflect verified implementation.
8. Roadmap changes must preserve historical context.
9. Update existing documents in place whenever practical.
10. New documents need a clear purpose and one authoritative owner.
11. Do not create duplicate specifications.
12. Historical decisions must remain traceable.
13. Obsolete documents need verified migration before retirement.
14. The central knowledge map and index must stay current.
15. Never confuse `Proposed`, `Approved`, `Implemented`, `Tested` and `Verified` status.

## 4. Status vocabulary

Use these labels, and never upgrade a label without evidence:

- `Proposed` — candidate idea, no approval.
- `Approved` — accepted scope/decision, not built.
- `Documentation only` — specified, no runnable code.
- `Scaffolded` — placeholder files exist, not runnable.
- `Partially implemented` — some code exists, incomplete.
- `Implemented` — code exists and passes its checks.
- `Tested` — a passing test suite covers it.
- `Verified` — evidence recorded with date, environment and command.

## 5. Traceability identifiers

Use consistent identifiers and preserve existing ones:

- `IDEA-###`, `RESEARCH-###`, `REQ-###`, `ADR-###`, `MOD-###` (module IDs E01–E11, M01–M17), `IMP-###`, `TEST-###`, `ROADMAP-###`.
- Existing identifiers (R01–R38, ADR-001–ADR-027, D1–D10, Q1–Q17, E01–E11, M01–M17, A1–A9, C1–C3) must not be renumbered.
- Connect records with links; do not duplicate their content. Mark unknown relationships as unresolved.

## 6. Writing rules

- Use descriptive filenames; keep related subjects together.
- Do not fragment a subject into many small files; prefer comprehensive canonical documents.
- Do not create redundant README files or multiple master blueprints.
- Do not rewrite original historical records (`idea/`, dated reports) to match current code.
- Preserve technical detail and historical context during consolidation.
- Use relative Markdown links and check them before finishing.
- Do not add AI-tool-specific folders or rule files (see `CONTRIBUTING.md` repository naming policy).

## 7. Document lifecycle

- **Retain** — keep in place as canonical or supporting.
- **Move** — relocate with a recorded mapping and updated links.
- **Consolidate** — merge unique information into the canonical owner.
- **Archive** — keep as historical traceability, not active documentation.
- **Retire** — remove only after verified migration is recorded.

Every change to documentation disposition must be recorded in [`MIGRATION_REGISTER.md`](MIGRATION_REGISTER.md).

## 8. Workflow

Documentation updates are part of the standard engineering workflow. Before finishing a change:

1. Update the canonical owner document.
2. Update cross-links and the central knowledge map if the structure changes.
3. Confirm status labels match verified evidence.
4. Run the Markdown link check and `git diff --check`.
5. Record any migration or retirement in the register.
