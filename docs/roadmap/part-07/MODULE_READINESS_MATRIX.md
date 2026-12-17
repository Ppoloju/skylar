# Module readiness matrix

**Status:** Part 7 audit. **No module is approved for implementation or integration.**
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Inputs:** [`EXISTING_MODULE_CATALOG.md`](../../architecture/EXISTING_MODULE_CATALOG.md), [`SPECIALISED_MODULE_CATALOG.md`](../../architecture/SPECIALISED_MODULE_CATALOG.md), [`MODULE_BY_MODULE_ROADMAP.md`](../part-04/MODULE_BY_MODULE_ROADMAP.md), [`MODULE_DEPENDENCY_MATRIX.md`](../../architecture/MODULE_DEPENDENCY_MATRIX.md), [`MODULE_RESOURCE_FEASIBILITY.md`](../../research/MODULE_RESOURCE_FEASIBILITY.md), live repository.

---

## 1. Status definitions and summary

| Status | Definition used here |
|---|---|
| `READY_FOR_IMPLEMENTATION` | Scope, ownership, architecture, contract, technology, security, tests, acceptance, resources and approvals are all satisfied and implementation is authorised. **None.** |
| `CONDITIONALLY_READY` | Scope/architecture are sufficient for **isolated** planning/development **after** the shared approvals and gates are resolved; no unresolved module-specific scope/approval blocker beyond listed Stage A fixes. Central integration is still blocked. |
| `BLOCKED` | A module-specific unresolved scope, approval, gate or prerequisite prevents even isolated development after shared approvals. |
| `NOT_YET_ASSESSED` | No assessment exists. **None.** |
| `NOT_APPLICABLE` | Not a module. **None.** |

**Counts (28 modules):**

- `READY_FOR_IMPLEMENTATION`: **0**
- `CONDITIONALLY_READY` (isolated, after shared approvals): **23 modules** (including M14 base scope)
- `BLOCKED` (isolated): **5** — E08, E09, E10, E11, M12; plus the SentinelMind subproject inside M14 (M14 itself is `CONDITIONALLY_READY` for base scope)
- `NOT_YET_ASSESSED` / `NOT_APPLICABLE`: **0**
- Central SKYLAR platform isolated: **BLOCKED**
- Central integration for all 28 modules: **BLOCKED** (no module built/verified; no registry, `ModuleClient`, scoped token, adapter or frozen contract)
- Existing implementation: **0/28 modules implemented** in standalone module form or integrated form. Existing monorepo code remains unextracted; `packages/research` is library code only, not E11.

**Shared blockers applying to every module:** P7-B01 (D1–D10 pending, Q1–Q17 open), P7-B02 (Contract v1 draft; no frozen schemas/fixtures/kit), P7-B10 (untracked docs/uncommitted baseline), and D5/D7/D8/D10 approvals. E01–E11 additionally carry **P7-B03** (A1 baseline check fails). Every module also has central integration blocked by P7-B07/B12 and the absence of central `C1` components.

**Shared pending approvals:** D2 (repo target), D5 (contract), D6 (scoped tokens), D7 (technology defaults), D8 (waves), D10 (names/layout); Q2–Q6, Q11, Q17 as applicable.

**Column key:** Scope = scope clarity; Own = ownership clarity; Arch = architecture completeness; Deps = dependencies; Standalone = standalone execution plan; API = API/contract readiness; Tech = technology readiness; Sec = security requirements; Test = test strategy; AC = acceptance criteria; Res = resource feasibility; Appr = module-specific pending approvals (in addition to shared); Blk = module-specific blockers (in addition to shared); Evid = evidence quality; Isolated = isolated-development status; Integ = central-integration status.

---

## 2. E01–E11 (existing boundaries, all proposed)

| Module | Scope | Own | Arch | Deps | Standalone | API | Tech | Sec | Test | AC | Res | Appr | Blk | Evid | Isolated | Integ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **E01 Core Chat Orchestration** | Clear | Clear | Profile complete (proposed) | E03 req; opt E04/E07/E10 | Defined: fake provider | Draft v1; SSE stream | Proposed (D7); CPU | Defined; Stage D pending | Strategy exists; no module suite | Testable (fake stream/cancel/errors) | Light | Shared + SSE/contract choices | Shared + P7-B03 | Profile + live monolith tests (`documentation_only` for module) | `CONDITIONALLY_READY` | `BLOCKED` |
| **E02 Knowledge / Memory Retrieval** | Clear | Clear | Profile complete (proposed) | E04 req; E10 data adapter; opt E03 | Defined: synthetic KB + fake embeddings | Draft v1 | Proposed; SQLite/JSONL first | Defined; path confinement/retrieval rules | Strategy exists; no module suite | Testable (cited local retrieval) | Light | Shared | Shared + P7-B03 | Profile only | `CONDITIONALLY_READY` | `BLOCKED` |
| **E03 LLM Provider Layer** | Clear | Clear | Profile complete (proposed) | None; opt E10 | Defined: deterministic fake provider; optional Ollama | Draft v1 | Proposed; Qwen2.5 1.5B/3B CPU measured | Defined; secret redaction/no-key-in-logs | Strategy exists; no module suite | Testable (≥2 provider modes, normalized failures, no secret output) | Light | Shared | Shared + P7-B03 | Profile + provider research/benchmarks (`documentation_only` for module) | `CONDITIONALLY_READY` | `BLOCKED` |
| **E04 Memory / Knowledge** | Clear | Clear | Profile complete (proposed) | E10 req; opt E03 | Defined: offline fake embedding + SQLite | Draft v1 | Proposed; SQLite/JSONL | Defined; data ownership/guards | Strategy exists; no module suite | Testable (CRUD/retrieval, guarded paths) | Light | Shared | Shared + P7-B03 | Profile only | `CONDITIONALLY_READY` | `BLOCKED` |
| **E05 Tool Execution** | Clear | Clear | Profile complete (proposed) | E03 req; E09/E10 for permissions; opt E11/E08 | Defined: synthetic local tools | Draft v1 | Proposed; workspace sandbox | Defined: approval, workspace, loopback fetch, audit | Strategy exists; no module suite | Testable (approval gates, confinement, audit) | Medium | Shared + Q13 if research linked | Shared + P7-B03 | Profile only | `CONDITIONALLY_READY` | `BLOCKED` |
| **E06 Voice** | Clear | Clear | Profile complete (proposed) | E03 req; opt E05 | Defined: synthetic WAV fixtures | Draft v1 | Proposed; Piper CPU, faster-whisper | Defined; no raw audio retention by default | Strategy exists; no module suite | Testable (≤5s test clip, barge-in, graceful failure) | Medium | Shared + Q15 Phase 6B | Shared + P7-B03 + Q15 | Profile + baseline tests | `CONDITIONALLY_READY` | `BLOCKED` |
| **E07 Agent Orchestration** | Clear | Clear | Profile complete (proposed) | E03 req; E09 audit/policy port; opt E11 | Defined: fake tool/audit ports | Draft v1; async/status/provenance | Proposed; SQLite task ledger | Defined; budgets/timeouts, no internal access | Strategy exists; no module suite | Testable (deterministic plan/events/budgets) | Medium | Shared | Shared + P7-B03 + P7-B07 | Profile only | `CONDITIONALLY_READY` | `BLOCKED` |
| **E08 Evaluation** | Clear | Clear | Profile complete (proposed) | E03/E06 req; fake target | Defined: golden JSONL + fake model | Draft v1 | Proposed; pytest/JSONL | Defined; no unpinned remote judge | Strategy exists; monolith tests exist | Testable (deterministic scoring/report) | Light | Shared + A1/Q1 | **P7-B03 (A1/Q1)**, Q1 | Profile + untracked scripts `eval_memory.py`, `model_compare.py` | **`BLOCKED`** | `BLOCKED` |
| **E09 Safety & Control** | Clear | Clear | Profile complete (proposed) | E03 req; opt E10/E11 | Defined: central policy core | Draft v1 | Proposed; central library/service | Defined; policy, untrusted fencing, egress/SSRF, audit | Strategy exists; monolith security tests pass | Testable (untrusted fixture, SSRF/redirect, audit) | Light | Shared + A2/Q14, A7/Q15; Q6 | **P7-B06 (HSTS)**, **P7-B07 (interface ownership)**, A2/A7 | Profile + live security packages/tests (`partially_verified`) | **`BLOCKED`** | `BLOCKED` |
| **E10 Data & Storage** | Clear | Clear | Profile complete (proposed) | None; opt E03 | Defined: SQLite adapter + Postgres contract | Draft v1 | Proposed; SQLite first, Postgres adapter pending | Defined; backup/restore, tenant/event tables | Strategy exists; no parity suite | Testable (adapter contract, no silent fallback, parity) | Light | Shared + A8 | **A8 PostgreSQL parity open** | Profile + baseline DB code/tests | **`BLOCKED`** | `BLOCKED` |
| **E11 Research Wrapper** | **D1-gated** (separate module or central?) | Clear if D1 approved | Profile complete; packaging conditional on D1 | E09 req (egress); opt E03 | Defined: offline replay provider | Draft v1; provenance additions | Proposed; existing packages/research helper | Defined; SSRF/redirect/size/hidden text | Library tests exist; no module suite | Testable (offline replay, guards, citations) | Low–medium | **D1**, **A3/Q13**, Shared | **D1, P7-B05 (README mismatch), P7-B07/A3** | Profile + `packages/research` + tests; not wired to API/UI | **`BLOCKED`** | `BLOCKED` |

---

## 3. M01–M17 (new specialised modules, all proposed)

| Module | Scope | Own | Arch | Deps | Standalone | API | Tech | Sec | Test | AC | Res | Appr | Blk | Evid | Isolated | Integ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **M01 Local RAG Optimization** | Clear | Clear | Profile complete | opt E04/E03/E08; E10 storage | Defined: fixture corpus + fake embeddings | Draft v1 | Proposed; local reranker/quantized | Defined; no personal data egress | Strategy exists; no module suite | **Partially testable: non-inferiority margin undefined** | Light | Shared | **P7-B08** | Profile + research (`documentation_only`) | `CONDITIONALLY_READY` | `BLOCKED` |
| **M02 Observability & Cost Tracing** | Clear | Clear | Profile complete | opt E03/E07/E09/E10 | Defined: synthetic spans | Draft v1 | Proposed; SQLite/OTel-compatible spans | Defined; redaction/no secrets in traces | Strategy exists; no module suite | Testable (span store/export/redaction) | Light | Shared + Q5 optional Phoenix | Shared; Q5 for optional adapter | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M03 GraphRAG Knowledge** | Clear | Clear | Profile complete | E04 req; opt E02/E03; E10 storage | Defined: synthetic 20–50 note corpus | Draft v1 | Proposed; local graph store | Defined; provenance/access controls | Strategy exists; no module suite | **Partially testable: single-hop recall margin undefined** | Light | Shared | **P7-B08** | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M04 Knowledge Curation & Graph** | Clear | Clear | Profile complete | opt E04/E02/E07/E08; E10 | Defined: synthetic notes | Draft v1 | Proposed; SQLite graph | Defined; correction/provenance controls | Strategy exists; no module suite | Testable (review/merge/export provenance) | Light | Shared | Shared + E04/E10 interface | Profile only | `CONDITIONALLY_READY` | `BLOCKED` |
| **M05 Synthetic Data & Simulation** | Clear | Clear | Profile complete | opt E03/E08/E09 | Defined: seeded local generator | Draft v1 | Proposed; CPU simulation | Defined; privacy/DP accounting, no real PII | Strategy exists; no module suite | Testable (reproducible seed, DP accounting) | Light–medium | Shared | Shared + E09 interface | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M06 Multimodal Perception** | Clear | Clear | Profile complete | opt E03/E04/E07/E08/E10 | Defined: synthetic time-series/tiny images | Draft v1 | Proposed; small CPU models only | Defined; media size/type guards | Strategy exists; no module suite | Testable (offline synthetic benchmarks/guards) | Medium | Shared + heavy-model deferral | Shared + P7-B08 for threshold calibration | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M07 Evaluation Suite** | Clear | Clear | Profile complete | opt E08/E03/E06/M05 | Defined: synthetic code-mix suite | Draft v1; evidence schema | Proposed; pytest/JSONL | Defined; no PII egress, licence review | Strategy exists; no module suite | **Partially testable: metrics/pass criteria vague** | Light | Shared | **P7-B08** | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M08 Low-Resource Language** | Clear | Clear | Profile complete | opt E03/E07/E08/M06 | Defined: held-out fixture; CPU inference | Draft v1 | Proposed; optional NLLB-sized model | Defined; language/quality/safety fallback | Strategy exists; no module suite | Testable once held-out thresholds/data rights fixed | Medium–heavy (CPU inference; training deferred) | Shared + data/licence review; Q10 hosting not required | Heavy-model/data-rights risk; no D-specific blocker identified beyond shared | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M09 Personalisation & Preference Learning** | Clear | Clear | Profile complete | opt E04/E02/M05/E09/E10 | Defined: fixture users/preferences | Draft v1 | Proposed; SQLite | Defined; correction/audit, no hidden profiling | Strategy exists; no module suite | Testable vs baseline on fixture; threshold to fix at Stage A | Light | Shared | P7-B08 threshold note | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M10 Multilingual Voice & Speech** | Clear | Clear | Profile complete | E06/E03 opt | Defined: synthetic en/hi + one Indian-language clips | Draft v1 | Proposed; CPU ASR/TTS; voice-clone deferred | Defined; accent switching/consent, no impersonation | Strategy exists; no module suite | Testable on synthetic clips; consent gate | Medium (+ heavy optional deferred) | Shared + voice-licence review; Q15 | Heavy voice-clone deferred; no core blocker beyond shared | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M11 Content Creation** | Clear | Clear | Profile complete | opt E08/E03 | Defined: deterministic editorial fixture | Draft v1; provenance | Proposed; text-only CPU | Defined; no auto-publish/no scraping | Strategy exists; no module suite | Testable (review checklist/provenance) | Light | Shared | Shared + no-web requirement | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M12 Software Engineering Intelligence (DevPilot)** | Clear (read-only inside M12) | Clear | Profile complete + 18 capabilities/requirements | opt E03/E11; read-only local tools | Defined: bundled sample repo, offline | Draft v1 + evidence schema | Proposed; tree-sitter/Python, no GPU | Defined: read-only, no execution, secret redaction | Strategy exists; 12 AC specified | **Testable (12 explicit AC in requirements)** | Light | **D4**, Shared | **D4 pending (Option B approval)** | Profile + `DEVPILOT_REQUIREMENTS.md`; no code | **`BLOCKED`** | `BLOCKED` |
| **M13 Security Audit & Red Team** | Clear | Clear | Profile complete | opt E09/E03/M12 | Defined: synthetic lab target, egress off | Draft v1 | Proposed; local scanners optional | Defined: safe-mode, no live internet, licence boundaries | Strategy exists; no module suite | Testable (synthetic target/report/regression) | Light–medium | Shared + Q6 scanner scope; licence review | Shared; Q6 licence/scope | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M14 Companion / SentinelMind** | Base clear; SentinelMind inside M14 proposed | Clear | Base profile complete; SentinelMind spec-only | opt E03/E06/E09/E10; M12 read-only opt | Defined: mock personality JSON; SentinelMind mock-only | Draft v1 | Base Python; SentinelMind Java/Python heavy | Base consent/hardware mock; SentinelMind `allowed_hosts: []`, public/synthetic, no vault | Base strategy; SentinelMind gates S1–S6 | Base testable; SentinelMind guard/compliance tests | Base light; SentinelMind heavy (gated) | **D3**, Q12, Shared | **SentinelMind subproject blocked by D3 + A7** | Profile + SentinelMind README/spec, `module.yaml` mock-only | Base `CONDITIONALLY_READY`; **SentinelMind subproject `BLOCKED`** | `BLOCKED` |
| **M15 Home & Device Control** | Clear | Clear | Profile complete | E09 permissions req; opt E07/E03/E04 | Defined: simulated device adapter | Draft v1; permission contract | Proposed; MQTT/HA optional, mock first | Defined: permission/approval, emergency stop, no real actuators first | Strategy exists; no module suite | Testable (mock adapter/permission/stop) | Medium | Shared + E07/E09 interfaces | Shared + P7-B07 | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M16 Robotics & Edge** | Clear | Clear | Profile complete | opt E03/E07/E09/M15 | Defined: bounded synthetic sim clip | Draft v1 | Proposed; CPU geometry, no physical robot | Defined: safety envelope, fault/stop/network loss | Strategy exists; no module suite | Testable (synthetic sim clip, faults, stop) | Medium–heavy (no hardware required) | Shared + E09 interface | Shared + P7-B07 | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |
| **M17 Multi-Agent Research & Simulation** | Clear | Clear | Profile complete | E07 req; opt E03/E08/E09/M12/M15 | Defined: seeded synthetic personas | Draft v1; citations/scores | Proposed; mock agents, local logs | Defined: role isolation, stop/timeout, no real identities | Strategy exists; no module suite | **Partially testable: baseline comparison threshold vague** | Medium | Shared | **P7-B08** | Profile + research | `CONDITIONALLY_READY` | `BLOCKED` |

---

## 4. Central SKYLAR platform readiness

| Criterion | Assessment | Evidence |
|---|---|---|
| Scope clarity | Clear: auth, orchestration/chat, tool registry, policy, module registry, audit, adapters, config, UI (16 core responsibilities) | Part 1 report; feasibility matrix |
| Ownership clarity | Clear: central owner owns registry, policy, auth, contracts, integration; E01/E03/E05/E07/E09/E10 stay central longer | Ownership register; D8 |
| Architecture completeness | Documented; `ModuleClient`/registry design named but not built | Central report; directory check |
| Dependencies | Depends on frozen Contract v1, scoped tokens, module Stage C/D/E evidence, Wave gates | Central strategy |
| Standalone execution plan | Existing monolith runs; no module-mode platform | Baseline tests |
| API/contract readiness | **Not ready**: no frozen schemas/fixtures; no `/api/modules` registry; no `ModuleClient`; no `/api/modules/<id>/capabilities` | `backend/contracts` absent; no registry code |
| Technology readiness | FastAPI/Python existing; proposed SQLite/JSONL; approved status pending | D7 |
| Security requirements | Existing local controls good; scoped module tokens, token rotation/revocation, egress policy and HSTS unresolved | P7-B02/B06; D6 |
| Test strategy | Central-level tests exist; no contract/registry/integration suite for modules | Layer 4/10 missing |
| Acceptance criteria | Stage C/D checklist defined; no contract test kit to execute it | Part 4 central roadmap |
| Resource feasibility | Light–medium; existing laptop handles central API/tests; workspace uploads/voice/Edge are separately gated | Resource docs |
| Pending approvals | D5, D6, D8, D9, D10; Q4 ports; Q13/Q14; user authorisation | Decision register |
| Implementation blockers | P7-B01, B02, B07, B09/B10, B11, B12; no registry/token/contracts | This audit |
| Integration readiness | **BLOCKED**: no module is built, standalone-verified or pinned; no adapters exist | Module matrix |
| Evidence quality | Existing central code and tests verified; module-platform design `documentation_only` | Live checks |

**Central isolated status:** `BLOCKED` (cannot implement registry/adapters before D5/D6/D8 and contract freeze).
**Central integration status:** `BLOCKED`.

---

## 5. Module-specific blocker explanations

| Module(s) | Blocker | Why it matters | Required resolution |
|---|---|---|---|
| E08 | A1/Q1; P7-B03 | The evaluation scripts are untracked and fail Ruff/format; E08 extraction cannot start on a red baseline | Preserve data and fix/format or relocate scripts; rerun `tasks.py check` |
| E09 | A2/Q14, P7-B06, P7-B07, A7 | HSTS claim is false; egress/policy edge depends on undefined central interface; Phase 12 gate open | Decide HSTS/doc correction; assign policy/audit interface; complete Phase 12 gate |
| E10 | A8 | PostgreSQL parity and adapter contract are open; SQLite-only demo is not enough for migration acceptance | Complete PostgreSQL parity and migration/rollback tests |
| E11 | D1, A3/Q13, P7-B05, P7-B07 | Scope home is undecided; README claims the feature works when no route/UI exists; depends on E09 egress interface | Approve D1; choose A3 doc correction or wiring; define egress interface |
| M12 | D4 | DevPilot placement/read-only scope inside M12 is unapproved | Approve Option B read-only scope; keep write actions out |
| M14 SentinelMind | D3, Q12, A7 | Runtime isolation and placement need approval; heavy Java/Python model; mock-only guard | Confirm mock-only placement; base M14 first; pass A7/Phase 12 and gates S1–S6 |
| M01, M03, M06, M07, M09, M17 | P7-B08 | Non-inferiority margins and evaluation/pass thresholds are undefined or vague; objective Stage A verification is impossible | Fix metric, fixture, baseline and numeric threshold before Stage A |
| E07, M15, M16 | P7-B07 | They need E09/E07 permission/audit/policy interfaces that are not assigned/defined | Assign Wave 0/C1 interface owner and schema |

## 6. Isolated vs integration conclusion

- **Isolated:** 21 modules can be planned/developed after shared approvals and gates; 5 are blocked by specific prerequisites; M14 base is conditional while its SentinelMind subproject is blocked. None is `READY_FOR_IMPLEMENTATION`.
- **Central integration:** all 28 are `BLOCKED`. Integration requires each module's Stage C report, Stage D evidence, frozen contract version pin, scoped token, feature flag and Stage E ON/OFF regression evidence. None of those exist.
- **Do not start all 28 simultaneously.** The recommended limited sequence is in [`FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md`](FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md).
