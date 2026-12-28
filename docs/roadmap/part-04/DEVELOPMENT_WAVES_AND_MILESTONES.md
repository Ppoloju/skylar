# Development Waves and Milestones

**Status:** Proposed execution waves and Stage A–F gates (Part 4).  
**Ledger Rule:** Wave gates and Stage A–F gates track modularisation engineering readiness; [`idea/part-06-implementation-plan.md`](../../01-idea-and-vision/idea/part-06-implementation-plan.md) remains the **only** official implementation-status ledger for SKYLAR phases and is never replaced or bypassed.

---

## 1. Evaluation of Part 3 Wave Sequencing & First Slice

Part 3 (`docs/research/MODULE_DEVELOPMENT_ROADMAP.md`) proposed Waves 0–4 and a first slice (`Wave 1A`: `M12` DevPilot MVP, `E03`, `E11` if D1 approved, `E08` fake mode, plus 1–2 central adapter proofs).

**Part 4 Verdict:** **Confirmed with two essential refinements:**
1. **Separate `Wave 1` into `Wave 1A` (First Slice) and `Wave 1B` (Remaining Low-Coupling Modules):** Running 8 repositories in Wave 1 as one undifferentiated batch risks solo burnout (`R01`). Splitting Wave 1 into `1A` (`M12 MVP`, `E03`, `E08`, plus `E11` if D1 approved) and `1B` (`E06`, `M11`, `M02`, `M15`) gives an early end-to-end proof of the standalone-to-central loop before creating repos 5–8.
2. **Enforce Roadmap A coupling gates:** `A1` (`tasks.py check` fix) and `A9` (clean security/E2E baseline) must pass before extracting `E03`/`E08`/`E11` out of the monorepo (`Wave 1A` extraction), while `Wave 0` schema/template design and `M12` DevPilot MVP (a brand-new static tool) can proceed immediately once D1–D10 are approved.

---

## 2. Staged Integration Gates (Stage A–F) vs Official Ledger

Every module (`E01–E11`, `M01–M17`) progresses through six uniform gates:

| Gate | Name | Required Artifacts & Checks | Relationship to `part-06-implementation-plan.md` |
|---|---|---|---|
| **Stage A** | Scope & Contract Approved | Module boundary, ownership, D1–D10 alignment, and Contract v1 capability schemas approved by user. | Pre-implementation design gate (does not tick Part 6 ledger). |
| **Stage B** | Standalone Architecture & Repo Plan | Repo created (only after approval), standard layout (`README`, `docs/`, `.env.example`, CI, `contracts/`), fake providers & fixture design ready. | Pre-coding setup (does not tick Part 6 ledger). |
| **Stage C** | Standalone Implementation & Verification | Clean-clone install (`uv sync --frozen`), offline `ruff`/`mypy`/`pytest`/contract suite pass, security/egress/redaction checks pass, CPU demo works, Stage C verification report emitted. | Standalone module complete (`verified` label). For existing modules (`E01–E11`), Part 6 existing checks remain valid. |
| **Stage D** | Security & Quality Review | Threat model, scoped-token & default-deny egress tests, licence audit (`docs/licence-assessment.md`), DevPilot/independent command verification (`verified` evidence level). | Mandatory safety barrier before central `skylar` integration. |
| **Stage E** | Central Integration & Regression Verification | Thin adapter + `config/modules.yaml` entry + scoped token + feature flag in central `skylar`; central parity, failure-isolation, and full 726+ backend / 51+ Vitest / 14+ Playwright non-regression tests pass. | **Only after Stage E passes** (and user approves) may any Part 6 / future central milestone checkbox be marked `[X]`. |
| **Stage F** | Release & Maintenance Handover | Semantic tag `vMAJOR.MINOR.PATCH`, `CHANGELOG.md`, central pin recorded, legacy monorepo code removal (for `E0x`) only after separate sign-off, rollback pin tested. | Module reaches `integrated` status. |

---

## 3. Detailed Wave Plan (Waves 0–4)

### Wave 0 — Engineering Foundation & Stabilisation Gate
- **Objective:** Establish frozen common contracts, repository/CI templates, central registry design, security checklists, and clean Roadmap A `A1/A4/A5/A9` baseline before creating module repositories.
- **Included Scope:** 20 foundation deliverables (see `ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`) + Roadmap A `A1`–`A5`, `A9`.
- **Prerequisites:** User review and approval of D1–D10 (`APPROVAL_DECISION_REGISTER.md`).
- **Work Packages:**
  - *Parallel:* Draft JSON Schemas (`contracts/modules/v1/`), design `config/modules.yaml` & scoped token hashing, write Stage C report template, fix `A1` lint/format in untracked scripts (if Q1 approved), fix `A2–A5` docs/hooks.
  - *Sequential:* Freeze Contract v1 fixtures -> Validate contract test kit in central repo -> Run `A9` clean check.
- **Entry Criteria:** Part 4 planning package reviewed; D1–D10 decisions recorded.
- **Exit / Acceptance Gate:** Contract v1 schema validation & fixture suite pass; `cd backend && uv run python scripts/tasks.py check` exits `0`; `no-coauthor` check active; zero module repositories created prematurely.
- **Risks:** Contract under-specification (`R04`), unresolved approvals (`R17`).
- **Required Evidence:** Command logs + exit code `0` for `tasks.py check`, `tasks.py security`, `gitleaks`, and contract-fixture pytest run.
- **Estimated Duration:** **10–15 focus-days (~2–3 weeks)** (+ **4–7 focus-days** for Roadmap A `A1–A5, A9` if not already done).
- **Recommended Tools:** Antigravity / Copilot (schemas, docs, scripts), Codespaces (clean Linux validation).
- **Deferred:** All module implementations, PostgreSQL live run (`A8` can run in parallel or before Wave 2), Phase 12 PWA (`A7` runs alongside Wave 1A before SentinelMind/remote modules).

### Wave 1A — First Slice: Engineering Intelligence & Clean Boundaries
- **Objective:** Prove the standalone-first + central-adapter pattern end-to-end on low-coupling modules and stand up DevPilot MVP to verify all subsequent work.
- **Included Modules:** `M12` (Software Engineering / DevPilot MVP, read-only static), `E03` (LLM runtime + shared embedding contract), `E08` (Evaluation runner, fake mode), `E11` (Research wrapper — **only if D1 approved**), plus **Central Adapter Proof** (registry loader + HTTP adapter + feature flags for `E03` and `M12` or `E11`).
- **Why They Belong Together:** `M12` MVP prevents coding-agent overclaiming across all future waves; `E03` unblocks `E01/E02/E04/E05/M01/M11`; `E08` protects regression parity; `E11` isolates outbound web egress early if approved.
- **Prerequisites:** Wave 0 Gate + `A1` & `A9` green.
- **Sequential vs Parallel:** `M12` MVP and `E03` can develop in separate worktrees/tools in parallel once Contract v1 is frozen; `E08` depends on `A1` script cleanup; Central Adapter Proof runs sequentially *after* `E03` Stage C passes.
- **Acceptance Gate & Exit Criteria:** Clean-clone Stage C & D passed for all 3–4 modules; central `skylar` streams chat via `E03` HTTP adapter behind feature flag with full backend/frontend regression pass and down-module isolation test (stopping `E03` produces clean 503 error without crashing `skylar`). Legacy `packages/llm` stays in monorepo behind flag until Wave 2 parity.
- **Risks:** `E03` streaming/TTFT parity drift, `E11` SSRF edge cases, `M12` scope creep into LLM/write actions.
- **Estimated Duration:** **30–46 focus-days (~6–9 weeks)** including central adapter proof.
- **Recommended Tools:** Antigravity (`E03`, Central Registry/Adapter), Devin/Jules (`M12` static collectors/parsers in isolated branch), Copilot (`E08` cleanup & tests), Codespaces (clean-clone Stage C verification).
- **Deferred:** `M12` full 18 capabilities (waves 1.1/1.2), `/api/research` UI (`E11` UI waits separate approval), `E09`/`E10` extraction.

### Wave 1B — Remaining Low-Coupling & Verification Multipliers
- **Objective:** Extract `E06` Voice and build the remaining standalone verification/benchmarking multipliers (`M11`, `M02`, `M15`) so agent security, traces, and model benchmarks are measurable before touching `E04/E05/E07/E02`.
- **Included Modules:** `E06` (Voice), `M11` (LLM Benchmarking), `M02` (Agent Evaluation), `M15` (Agent Security).
- **Prerequisites:** Wave 1A Gate; `E03` contract pinned (for `M11`); `E07` permission spec pinned (for `M15`); OTel-compatible trace schema from Wave 0 (for `M02`).
- **Parallel vs Sequential:** All 4 modules can be developed in parallel standalone (fake engines/models/traces/mock agents), then integrated/tested sequentially on the 2-core laptop.
- **Exit Criteria:** Each passes Stage C + Stage D offline; `E06` documents Piper GPL-3.0 subprocess boundary and Lessac voice restriction (ADR-013/014); `M15` passes mock prompt-injection and permission-bypass suite fail-closed; `E06` central adapter parity verified behind flag.
- **Estimated Duration:** **35–55 focus-days (~7–10 weeks)**.
- **Deferred:** Real-mic hardware test (`A6` if still open), optional Phoenix UI for `M02`, live hosted model comparisons in `M11`.

### Wave 2 — Data & Agent Core Extraction
- **Objective:** Extract the stateful core (`E04` Memory, `E05` RAG, `E01` Chat, `E07` Tools, `E02` Agent Orchestration) behind repository ports and feature flags without losing data or weakening security gates.
- **Included Modules:** `E04`, `E05`, `E01`, `E07`, `E02`.
- **Prerequisites:** Wave 1A/1B Gates; `A8` (PostgreSQL CI parity verified); `E03` HTTP contract stable; `E09` audit-event interface defined.
- **Sequential Order (Critical Path):**
  1. Split `packages/memory` vs `documents.py` and `db.py` domain adapters inside `skylar` first.
  2. Extract `E04` (Memory) and `E05` (RAG) -> verify retrieval & delete-cascade parity.
  3. Extract `E01` (Chat) -> verify SSE stream/Stop parity (`test_stop.py`).
  4. Extract `E07` (Tools & Approvals) -> verify `Workspace` confinement, `run_command` allowlist, single-use expiry, voice-origin confirmation, and `E09` audit order.
  5. Extract `E02` (Agent Orchestration) -> verify `E03` + `E07` contracts, task checkout lock, idempotent checkpoint resume, lethal-trio taint guard.
- **Exit Criteria:** All 5 pass Stage C–E; full 726+ backend / 51+ Vitest / 14+ Playwright regression suites pass with feature flags ON; backup/restore parity verified; zero cross-module DB joins.
- **Risks:** `R05`/`R16` data migration or approval-race regressions; streaming Stop partial-save bugs.
- **Estimated Duration:** **62–91 focus-days (~11–17 weeks)** + central adapter & parity effort.
- **Deferred:** Removing legacy monolith code (only after Wave 2 stability soak), `E09`/`E10` full split.

### Wave 3 — Specialised Core Extensions & Cross-Cutting Helpers
- **Objective:** Deliver high-value intelligence modules (`M01`, `M09`, `M03`, `M13`, `M14` base) and carefully extract non-enforcement helpers/ports from `E09` and `E10`.
- **Included Modules:** `M01` (LLM Optimisation), `M09` (Explainable AI), `M03` (Adaptive Memory / GraphRAG), `E09` (non-enforcement helpers only), `E10` (storage ports/adapters only), `M13` (Cloud/DevOps static), `M14` base (Security & Compliance defensive scan).
- **Prerequisites:** Wave 2 Gate; `A2` + `A7` (Phase 12 Gate) for security/compliance work; `A8` for `E10`.
- **Work Packages:**
  - *Parallel Group A (Analytics/ML):* `M01` (consumes `E03`/`E08`/`M11`), `M09`, `M03` (consumes `E04`/`E05`, SQLite+NetworkX prototype first).
  - *Parallel Group B (Sec/Ops):* `M13` (static IaC/CI), `M14` base (SCA/SBOM/ASVS/AISVS).
  - *Sequential Careful Splits:* `E09` helper extraction (audit schema, redaction, untrusted wrapper, backup crypto — gateway auth/headers/kill-switch stay in `skylar`) and `E10` storage-port extraction (central vault stays in `skylar`).
- **Exit Criteria:** Central `skylar` security regression tests (`test_security.py`, `test_security_headers.py`, `test_kill_switch.py`) pass unchanged; `M01` demonstrates ≥30–40% token reduction within non-inferiority margin on fixture tasks; `M03` shows measured GraphRAG gain on multi-hop/temporal fixture without degrading single-hop recall; `M14` base passes synthetic SBOM/mock checks.
- **Estimated Duration:** **94–145 focus-days (~17–26 weeks)**.
- **Deferred:** SentinelMind `S2–S6` runtime inside `M14`; Neo4j/FalkorDB optional adapters in `M03`.

### Wave 4 — Domain, Heavy Research & SentinelMind Runtime
- **Objective:** Build the remaining 8 specialised modules and (if separately approved post-Phase 12) SentinelMind `S1–S6` inside `M14`, all with mandatory offline CPU synthetic demos and optional cloud GPU modes.
- **Included Modules:** `M04` (Multimodal), `M06` (Industrial Anomaly), `M07` (Multilingual NLP), `M08` (MLOps), `M10` (RL Decision), `M17` (Recommendation RL — consumes `M10`/`M09`), `M05` (Federated Learning), `M16` (Video Intelligence — last due to heavy CPU/GPU limits), plus `M14/sentinelmind/` (`S1–S6`).
- **Prerequisites:** Wave 3 Gate; `A7` Phase 12 Gate (mandatory before SentinelMind `S2–S6`); explicit per-module go/no-go review (not every Wave 4 module needs central UI integration).
- **Exit Criteria:** Every created module passes Stage C CPU demo (seconds to bounded minutes, no GPU in CI) and licence review; heavy workloads (`M16`, SentinelMind Python+Java) gated by central scheduler's single-heavy-slot rule; cloud GPU runs documented as public/synthetic-only on Kaggle/Colab.
- **Estimated Duration:** **100–152 focus-days (~18–28 weeks)** for `M04–M08, M10, M16, M17`, plus **40–70 focus-days (~8–13 weeks)** if SentinelMind `S1–S6` is executed sequentially.
