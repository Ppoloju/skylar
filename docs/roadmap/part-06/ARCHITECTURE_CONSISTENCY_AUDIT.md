# Architecture consistency audit

**Status:** Part 6 cross-part audit — central platform vs modules, contracts, ownership, dependencies, security, standalone/integration.
**Date:** 2026-12-16
**Sources:** Part 2 architecture set (`docs/architecture/`), Part 3 research matrices, Part 4 roadmap, Part 5 standards, live code baseline from Part 1/4.

---

## 1. Central vs module responsibilities

| Check | Result | Evidence |
|---|---|---|
| Central is sole holder of user token, vault, audit log, registry | Consistent across Part 2 architecture, Part 4 central roadmap, Part 5 security standard | `documentation_only` |
| No module reads vault/core DB/master+device tokens/another module's data | Stated identically in `SKYLAR_MASTER_ARCHITECTURE.md`, `MODULE_DATA_OWNERSHIP.md`, `MODULE_SECURITY_STANDARD.md` | `documentation_only` |
| Central registry/orchestration **does not exist in code** | Verified: Part 4 baseline lists registry/C1–C3 as planned; no module-client code found in audit | `verified` (per Part 1/4 code inspection; not re-executed this part) |
| E02 vs central orchestration boundary | Explicit rule: E02 = agent turns/tasks/budgets; central = module processes/routing/health; modules never call registry control plane | `documentation_only` — consistent in dependency matrix §4 |
| Feature flags / failure isolation / version compat | Defined in `CENTRAL_SKYLAR_PLATFORM_ROADMAP.md`; consistent with `FINAL_INTEGRATION_STRATEGY.md` five-layer model | `documentation_only` |

**No contradiction found.** The boundary between "orchestrate agent work" (E02) and "orchestrate modules" (central) is stated consistently in all three sources.

## 2. API/contract consistency

| Check | Result |
|---|---|
| Common contract shape (`/health`, `/capabilities`, `/v1/execute`, `/v1/status`, cancel) | Identical in `MODULE_API_STANDARD.md` (Part 2) and `API_AND_CONTRACT_ENGINEERING_STANDARD.md` (Part 5) |
| Part 3 contract additions (SSE events, idempotency, UntrustedText/provenance, classification, TTL, trace ID, rate limits) | Listed as *pending D5* in `STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md` §3.3 and decision register — not silently merged into v1 |
| MCP | Optional, off by default — consistent everywhere; D9 pending |
| Contract status | `1.0-draft` label mandated until Wave 0 freeze — consistent across Part 4/5 docs |

**No contradiction.** Draft-vs-frozen status is handled uniformly.

## 3. Data ownership / persistence

| Check | Result |
|---|---|
| Per-module stores under `${SKYLAR_HOME}/modules/<id>` | Consistent (`MODULE_DATA_OWNERSHIP.md`, standalone standard) |
| SQLite + JSONL first; PostgreSQL via `DATABASE_URL`; no Neo4j/Redis/vector DBs by default | Consistent with spec §18 adoption schedule and Part 3 technology matrix |
| Named data-sharing classes only; no cross-module DB reads | Consistent |
| Datasets/weights outside Git; public/synthetic for shared/GPU | Consistent |

**No contradiction.** One caveat: PostgreSQL parity is **unverified** (Roadmap A8) — all docs correctly flag it rather than claim support.

## 4. Dependency architecture

| Check | Result |
|---|---|
| Registry → modules direction only | Consistent |
| Circular rules (E07→E09 one-way; E04/E05↔M03/M04 directional; E02 never manages modules) | Consistent in `MODULE_DEPENDENCY_MATRIX.md` §4 and roadmap critical path |
| Part 3 DAG vs Part 4 wave plan | Part 4 refines Part 3's coarser waves (Wave 1 split into 1A/1B; order tweaks) — recorded as refinement pending D8, not a contradiction |
| Missing dependencies / work before prerequisites | Roadmap gates explicitly sequence A8 before E10/Wave-2 DB changes and A7 before SentinelMind — verified against dependency matrix |

**No cycle or missing-prerequisite contradiction found.**

## 5. Security enforcement consistency

| Check | Result |
|---|---|
| Central gateway remains authoritative; modules enforce module-scoped rules only | Consistent across security standard, module security standard, quality gates |
| Scoped tokens: proposed D6 — hash-at-rest design documented, **not implemented** | Consistent pending status |
| `allowed_hosts: []` default egress; SSRF protections; path/symlink confinement; UntrustedText fencing; lethal-trio; single-use approvals | Identical treatment in Part 2 security catalog, Part 5 standards, Part 3 research — no divergent rules |
| Licence controls (Piper GPL boundary ADR-013, Lessac non-commercial, no Zphisher/AGPL copying) | Consistent |

**No contradiction.**

## 6. Standalone vs integration

| Check | Result |
|---|---|
| Standalone-first (Stage C) before central integration (Stage E) | Consistent: lifecycle stages 11–15 vs 16–17; Part 4 waves embed Stage C before C1–C3 |
| Old monolith behaviour retained until regression parity | Consistent in integration strategy and E-module roadmaps |
| One heavy workload at a time vs module resource classes | Resource feasibility docs classify modules; central scheduler mutex is the enforcement point — consistent |

**No contradiction.**

## 7. Findings

| ID | Sev | Finding | Status |
|---|---|---|---|
| P6-A1 | Informational | Part 3's coarse wave plan and Part 4's refined Wave 0/1A/1B/2/3/4 differ in granularity; Part 4 explicitly supersedes for planning pending D8 | Recorded — reconciled in `ROADMAP_AND_DEPENDENCY_RECONCILIATION.md` |
| P6-A2 | Low | Contract v1 additions from Part 3 are pending D5; two "versions" of contract expectations exist (v1 draft vs additions list) | Recorded — handled by draft labelling + Wave 0 freeze gate |

No Critical/High/Medium architecture contradictions found between Parts 2–5.
