# Module scope and ownership reconciliation

**Status:** Part 6 reconciliation of all 28 proposed module boundaries against `idea/` scope and cross-module ownership.
**Date:** 2026-12-16
**Canonical detail:** E-modules → [`docs/architecture/EXISTING_MODULE_CATALOG.md`](../../architecture/EXISTING_MODULE_CATALOG.md) + [`docs/research/module-research/EXISTING_MODULE_RESEARCH.md`](../../research/module-research/EXISTING_MODULE_RESEARCH.md) + [`docs/roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md`](../part-04/MODULE_BY_MODULE_ROADMAP.md). M-modules → [`SPECIALISED_MODULE_CATALOG.md`](../../architecture/SPECIALISED_MODULE_CATALOG.md) + [`SPECIALISED_MODULE_RESEARCH.md`](../../research/module-research/SPECIALISED_MODULE_RESEARCH.md) + same roadmap doc. **This file is the reconciliation index — it does not replace the per-module 21/32-field profiles.**

---

## 1. Reconciliation method

For each module the audit checked: identifier stability (E01–E11 / M01–M17 used identically across Parts 2–5), name consistency, scope vs `idea/` requirements, ownership non-overlap, dependency direction, pending-approval dependencies, and "not implemented" labelling. All 28 identifiers are used consistently in every canonical doc checked — **no identifier drift found**.

## 2. E01–E11 summary reconciliation

| ID | Name | Status | Pending gate | Notes |
|---|---|---|---|---|
| E01 | skylar-module-chat | Proposed | — | Extraction Wave 2 after E03/E04/E05 |
| E02 | skylar-module-agent-orchestration | Proposed | — | Depends E03/E07; opt E04/E09 |
| E03 | skylar-module-llm | Proposed | — | Wave 1A foundation; unblocks most |
| E04 | skylar-module-memory | Proposed | — | Wave 2; M03 depends on it |
| E05 | skylar-module-rag | Proposed | — | Wave 2; citations owned here |
| E06 | skylar-module-voice | Proposed | — | Wave 1B; Piper GPL process boundary (ADR-013) |
| E07 | skylar-module-tools | Proposed | — | Wave 2; approval gate lives here, enforcement stays central via E09 |
| E08 | skylar-module-evaluation | Proposed | A1 prerequisite | Untracked eval scripts must be fixed first (Roadmap A1) |
| E09 | skylar-module-security | Proposed | — | **Stays central longer**; helpers/ports only Wave 3 |
| E10 | skylar-module-data | Proposed | A8 prerequisite | **Stays central longer**; storage ports Wave 3; Postgres parity unverified |
| E11 | skylar-module-research | **Pending D1** | D1 approval required | Package exists but not wired to API/UI (A3/Q13) |

All 11: extraction status "not extracted"; standalone requirement uniform (no central repo/DB/vault); integration via contract + central adapter + feature flag; acceptance criteria defined per module in catalog/roadmap docs.

## 3. M01–M17 summary reconciliation

All 17 **proposed, 0 implemented/verified/integrated**. Full per-module fields live in the canonical docs; key reconciliation points:

| Cluster | Modules | Ownership boundary confirmed |
|---|---|---|
| LLM optimisation/benchmarking | M01, M11 | M01 = experiments/recommendations; M11 = versioned datasets/public benchmarks; neither routes production traffic (E03 owns runtime) |
| Agent quality | M02, M15 | M02 = analytics on traces; M15 = controlled red-team in mock environments only — different evidence, no overlap |
| Memory/RAG depth | M03, M04 | M03 = derived graph/temporal indexes over E04 records; M04 = embeddings/multimodal — neither owns canonical records/citations |
| Heavy/ specialised ML | M05, M06, M07, M10, M16, M17 | Each has disjoint domain (FL, industrial anomaly, multilingual, RL, video, recommendation); M10 algorithms vs M17 recommendation domain separated |
| Engineering intelligence | M12 | Read-only analysis; hosts DevPilot pending D4; calls optional read-only adapters |
| Security/compliance | M13, M14 | M13 = static IaC/config; M14 = vuln/compliance assessment + hosts SentinelMind (mock-only); E09 enforcement stays central |
| Ops/experiment infra | M08, M09 | M08 = ML lifecycle infra; M09 = explainability/interpretability — disjoint |

## 4. Overlap register — ownership decisions (unchanged by Part 6)

| Overlap | Owner | Supporting | Must-not-own | Boundary/evidence | Unresolved |
|---|---|---|---|---|---|
| E08 / M02 / M11 | E08 (SKYLAR regression suites) | M02 (agent trace analytics), M11 (public LLM benchmarks) | No duplicate benchmark runners/datasets | Part 3 decision register §D4; dependency matrix §4 | Dataset governance detail → contract freeze |
| E04 / M03 | E04 (canonical memory records) | M03 (graph/temporal indexes) | M03 never replaces E04 records | Directional contract; index rebuildable | Graph store choice deferred (no Neo4j default) |
| E03 / M01 | E03 (runtime router/budget) | M01 (optimisation experiments) | M01 never routes production traffic | Part 3 research + matrix | HW-aware policy thresholds |
| E05 / M03 / M04 | E05 (docs/chunks/citations) | M03/M04 add graph/multimodal layers | No citation ownership transfer | Part 3 §D4 | Multimodal citation format |
| E09 / M14 / M15 / M13 | E09 (platform enforcement/audit) | M14 vuln assessment, M15 agent red-team, M13 static config | Modules cannot weaken central enforcement | Security standard + quality gates | SentinelMind gates (A7 + M14 base) |
| M12 / E08 / M14 / M15 | M12 (dev evidence/analysis) | Optional read-only adapters to E08/M14/M15 | No writes, no script execution, no secrets | DevPilot research + Part 4 roadmap | D4 approval pending |
| E02 / central | E02 (agent loop/budgets) | Central (module processes/health) | Modules never call registry control plane | Master architecture + central roadmap | — |
| E11 / M12 / M13 | E11 (web fetch/search/verify) | M12/M13 may call E11 | No arbitrary fetching outside egress policy | Part 3 research; D1 pending | **D1 unresolved** |
| M10 / M17 | M10 (RL algorithms/envs) | M17 (recommendation domain) | M17 does not reimplement RL | Catalog + matrix | — |

## 5. Cross-cutting consistency checks

- **Module counts:** 11 existing boundaries + 17 specialised + 1 central = 29 repositories — identical figure in Parts 2, 3, 4 reports and blueprint. Spec's original "19 modules" (App. B, three-mode vision) is a *different, earlier* concept preserved in `idea/` — no conflict, different scopes (see P6-09 family of notes).
- **Repo names:** `skylar-module-*` pattern consistent; D10 (final naming) pending — names are proposals.
- **Wave assignments:** consistent between `MODULE_DEVELOPMENT_ROADMAP.md` (Part 3) and Part 4 wave docs at module level; Part 4 refines wave *contents* (1A/1B split) pending D8.
- **Hardware class per module:** consistent between `MODULE_HARDWARE_FEASIBILITY.md` and resource feasibility research.
- **Status labels:** every module marked proposed/not-implemented everywhere checked — **no module is described as implemented in any canonical doc** (spot-verified across catalog, research, roadmap, blueprint).

## 6. Findings

| ID | Sev | Finding | Status |
|---|---|---|---|
| P6-M1 | Low | SentinelMind internal M01–M10 numbering collides visually with specialised M01–M17 | Recorded (P6-06); no rename — spec edit prohibited |
| P6-M2 | Informational | E09/E10 deliberately "stay central longer" — their module repos are Wave 3 port-extractions, not full moves | Consistent across all docs; recorded to prevent misreading as full extraction |
| P6-M3 | Medium | E11 pending D1; if rejected, research functions need an explicit home (currently only "inside monolith" fallback implied) | **Open — requires user decision**; flagged for Part 7 |

No ownership silently changed; no module promoted to implemented.
