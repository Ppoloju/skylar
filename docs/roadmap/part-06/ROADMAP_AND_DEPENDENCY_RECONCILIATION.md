# Roadmap and dependency reconciliation

**Status:** Part 6 reconciliation of Roadmap A (stabilisation), Roadmap B (modular ecosystem), the 19-stage lifecycle, and effort estimates.
**Date:** 2026-12-16
**Canonical docs:** [`docs/roadmap/part-04/`](../part-04/README.md) (18 docs), [`docs/roadmap/part-05/`](../part-05/README.md) (11 docs).

---

## 1. Roadmap A — existing SKYLAR stabilisation (A1–A9)

Canonical: [`EXISTING_SKYLAR_STABILISATION_ROADMAP.md`](../part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md). All tasks **proposed/open — none executed** (verified: no code changes made by Parts 1–6).

| Task | Content | Status | Gates |
|---|---|---|---|
| A1 | `tasks.py check` baseline — untracked eval scripts fail ruff/format | Open | Gates any E-module extraction |
| A2 | HSTS doc/code discrepancy; unused `ANTHROPIC_API_KEY` | Open | Gates remote exposure/E09 work |
| A3 | Research route/UI vs README "works" claim | Open | Honest-status fix or wiring — user decision (Q13) |
| A4 | Documentation drift pass (idea/README, part-05 §15.7, ledger table rows 5/11) | Open | Requires spec/ledger edit approval |
| A5 | Missing `no-coauthor.yml`, `sync_agent_rules.py` | Open | Repo governance |
| A6 | Phase 6B closure decision (Figma art + real-mic proof) | Open | Q15 |
| A7 | Phase 12 completion (12.5–12.8 + Gate 12) | Open | Gates SentinelMind runtime |
| A8 | PostgreSQL verification (CI/Codespaces) | Open | Gates E10/Wave-2 DB changes |
| A9 | Clean security + E2E re-verification | Open | Final stabilisation gate |

Classification check: every A-task is labelled proposed/open in the roadmap and none appears as done in the ledger — **consistent**.

## 2. Roadmap B — modular ecosystem

Canonical: [`MASTER_IMPLEMENTATION_ROADMAP.md`](../part-04/MASTER_IMPLEMENTATION_ROADMAP.md) + [`DEVELOPMENT_WAVES_AND_MILESTONES.md`](../part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md) + [`MODULE_BY_MODULE_ROADMAP.md`](../part-04/MODULE_BY_MODULE_ROADMAP.md).

| Wave | Contents (fd = focused days) | Central increment | Gate |
|---|---|---|---|
| 0 | Contract v1 schemas+fixtures, repo/CI templates, Stage C template, registry/token design (~10–15 fd) | — | Blocked on D5/D6/D7/D8/D10 |
| 1A | M12 DevPilot MVP, E03, E08, E11 (if D1), central adapter proof (~30–46 fd) | C1 begins | Stage A–F per module |
| 1B | E06, M11, M02, M15, M12 1.1 (~35–55 fd) | C1 | — |
| 2 | E04 → E05 → E01 → E07 → E02 (~62–91 fd) | C2 | Requires A8 Postgres parity |
| 3 | M01, M09, M03, E09 helpers, E10 ports, M13, M14 base (~94–145 fd) | C3 | — |
| 4 | M04, M06, M07, M08, M10, M17, M05, M16 + SentinelMind S1–S6 (~100–152 fd + 40–70 fd) | C3 complete | SentinelMind gated on A7 + M14 base |

- **Staged repo creation:** 0 repos before Wave 0; cohorts grow 3–4 → 7–8 → 12–13 → 19–20 → 27–28 max (of 29 total incl. central).
- **Dependency sequence:** verified against `MODULE_DEPENDENCY_MATRIX.md` — E03 first (unblocks most), E04→E05→E01, E07+E09p→E02, M14 base before SentinelMind, A8 before E10/Wave-2 DB work, A7 before SentinelMind runtime.
- **Stage A–F gates:** every module passes architecture approval → standalone verification → security review → integration → release; wave gates reviewed before advancing.

## 3. Lifecycle reconciliation (Part 5 vs Part 4)

[`MODULE_DEVELOPMENT_LIFECYCLE.md`](../part-05/MODULE_DEVELOPMENT_LIFECYCLE.md) defines **19 stages**; Part 4 defines **Stage A–F gates**. Mapping:

| Lifecycle stages | Part 4 gate | Reconciliation |
|---|---|---|
| 1–3 proposal/scope/architecture approval | Stage A | Same checkpoint — lifecycle adds governance detail |
| 4–9 contract approval, assignment, dev, local test | Pre-gate work | Contract freeze (Wave 0) precedes module contracts |
| 10–11 standalone verification | Stage C | Identical requirement |
| 12–14 security/licence review, PR, independent review | Stage D | Identical |
| 15–17 adapter prep, integration testing, regression | Stage E | Central increments C1–C3 land here |
| 18–19 versioned release, registry update, **ledger update** | Stage F | Ledger updates only after verified checks — matches AGENTS.md rule |

**Result: one workflow, not two.** Lifecycle = operational detail; Stage A–F = gate checkpoints. No competing workflow found. The only soft spot: lifecycle stage 19 (ledger update) depends on the official ledger remaining the sole tracker — preserved.

## 4. Effort estimate reconciliation

| Source | Estimate | Scope | Label |
|---|---|---|---|
| Part 3 | 16–26 months | Module development work only | `documentation_only` |
| Part 4 | ~19–25 months (no SentinelMind); ~22–30 months (with) | Roadmap A + Waves 0–4 + central C1–C3 + integration + maintenance buffers | `documentation_only` |

Part 4 explicitly evaluated Part 3's arithmetic and extended it (added Roadmap A, central platform work, integration/regression, maintenance). **Not a contradiction** — different scopes, and Part 4 is the later, more complete estimate. Assumptions: 2–3 focused h/day, 5–6 d/wk, single developer + AI tools; wide error bars acknowledged. **Part 6 does not recalculate.** Milestones MS1–MS5b preserved as documented.

## 5. Findings

| ID | Sev | Finding | Status |
|---|---|---|---|
| P6-D1 | Informational | Part 3 vs Part 4 wave granularity differs (Wave 1 split into 1A/1B; ordering refinements) | Reconciled — Part 4 supersedes pending D8 approval |
| P6-D2 | Medium | Effort estimates assume sustained 2–3 h/day for ~2 years; burnout/attrition risk is the largest schedule threat (R01/RR) | Recorded; no recalculation — user decision on pace |
| P6-D3 | Low | Roadmap A tasks modify `idea/` docs (A4) and code (A1/A2/A3) — all require separate authorisation; correctly gated | Recorded |

No incorrect ordering, missing dependency, conflicting milestone, or work-before-prerequisite found.
