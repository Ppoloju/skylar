# Module development lifecycle

**Status:** Proposed lifecycle — 19 stages from proposal to ledger update, aligned with Part 4 Stage A–F gates and the `idea/` ledger rules.
**Source documents:** [`DEVELOPMENT_WORKFLOW.md`](DEVELOPMENT_WORKFLOW.md), [`docs/roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md`](../part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md) (Stage A–F), [`docs/roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md`](../part-04/MODULE_BY_MODULE_ROADMAP.md) (per-module profiles), [`docs/architecture/STANDALONE_EXECUTION_STANDARD.md`](../../architecture/STANDALONE_EXECUTION_STANDARD.md).
**Date:** 2026-12-16

---

## Lifecycle stages and acceptance conditions

| # | Stage | Owner | Acceptance condition to advance |
|---:|---|---|---|
| 1 | Module proposal | Any (agent/human) | Module ID, scope, non-goals, `idea/` source sections written in proposal doc/issue |
| 2 | Scope verification | Module owner + reviewer | No capability overlap per `MODULE_DEPENDENCY_MATRIX.md`; ownership confirmed unique |
| 3 | Dependency verification | Module owner | All required deps are ₹0-viable and offline-capable or clearly optional; licence pre-check done |
| 4 | Architecture approval | User | Boundary, data ownership, trust zone, resource class approved → **Stage A** |
| 5 | Repository preparation | Module owner | Repo created per structure standard (only after D2/D10 approval), standard layout committed |
| 6 | Contract approval | Module owner + central | Capability schemas + fixtures validated against Contract v1 draft → contract minor agreed |
| 7 | Implementation assignment | Coordinator | Task packet issued: module, owner, allowed file scope, acceptance criteria, test instructions (see AI_TOOL_COORDINATION_WORKFLOW) |
| 8 | Independent development | Assigned owner only | Code developed standalone; no central-repo imports; fake providers default; one owner at a time |
| 9 | Local testing | Assigned owner | Lint/format/typecheck/unit/contract/security tests pass locally; evidence = command + exit code |
| 10 | Standalone verification | Independent verifier | Full Stage C checklist + Stage C report emitted → **Stage C** |
| 11 | Security and licence review | Security reviewer | Stage D gates in SECURITY_AND_QUALITY_GATES.md all pass with evidence → **Stage D** |
| 12 | Pull request | Assigned owner | PR per PULL_REQUEST_AND_RELEASE_WORKFLOW template; required checks green |
| 13 | Independent review | Reviewer (≠ implementer) | Review approved; evidence labels honest; no unverified claims |
| 14 | Central adapter preparation | Central owner | Adapter + `modules.yaml` entry + scoped token + feature flag drafted in `skylar` (proposed layout) |
| 15 | Integration testing | Central owner + verifier | Stage E suite: parity, isolation, auth, cancel, audit, regression ON/OFF → **Stage E** |
| 16 | Regression testing | Central owner | Full existing central suites pass; no degradation with module enabled or disabled |
| 17 | Versioned release | Module owner | Tag `vX.Y.Z`, `CHANGELOG.md`, `VERSION` bumped, licence assessment current → **Stage F** |
| 18 | Registry update | Central owner | `config/modules.yaml` pins tested version + contract range; health checks green |
| 19 | Implementation-ledger update | User/ledger owner | `idea/part-06` ticked **only** where a Part 6 milestone's own verification passed; module readiness recorded in wave gates, not the ledger |

## Rules

- **No skipping:** a stage may not be marked complete without its acceptance evidence. `agent_reported` evidence must be independently confirmed before `verified`.
- **No parallel owners:** stages 8–9 have exactly one implementation owner; others may review only.
- **Blocking decisions:** stages 4, 6, 11, 15, 19 require the relevant D/Q approvals to be recorded first where applicable.
- **Existing modules (E01–E11):** stages 1–3 are replaced by the Part 1 audit baseline; extraction-specific steps are in `EXISTING_SKYLAR_STABILISATION_ROADMAP.md` and wave plans. Legacy code removal is a separate post-Stage-F sign-off.
- **SentinelMind:** stages begin only after Phase 12 gate (A7) and M14 base, per Q12 (open); mock-only throughout.
- **DevPilot:** lives inside M12; its 18 capabilities progress through the same stages as M12 sub-items, never as a separate repo (pending D4).
