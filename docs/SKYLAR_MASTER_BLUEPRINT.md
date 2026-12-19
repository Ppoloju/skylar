# SKYLAR Master Blueprint

| Field | Value |
|---|---|
| **Title** | SKYLAR Master Blueprint — consolidated project reference |
| **Purpose** | Single navigable entry point consolidating the original specification, the Parts 1–5 audit/architecture/research/roadmap/standards outputs, and the current verified repository state for the remaining Master Development parts (7–10). |
| **Version** | 1.2 |
| **Date** | 2026-12-18 |
| **Status** | **Consolidated planning blueprint updated by Part 10 and the final project audit — final planning complete, implementation not authorised.** This is *not* final implementation authorisation, *not* an implementation ledger, and *not* a replacement for `idea/`. |
| **Baseline** | `Ppoloju/skylar`, branch `main` @ `899e97b` ("docs(skylar): rename scope subsections to meaningful headings"), inspected 2026-12-17; original Part 6 baseline was `72edc70` (2026-12-16) |
| **Sources reviewed** | All of `idea/` (README + parts 1–10 + benchmarks), `setup/`, `modules/sentinelmind/`, all of `docs/` (architecture, research, roadmap, reports), and live `git status`/`git log` output |
| **Authority and limitations** | `idea/` remains the scope source of truth; `idea/part-06-implementation-plan.md` remains the only implementation ledger. This blueprint summarises and links; detailed specifications stay in their canonical documents. D1–D10 and Q1–Q17 were resolved on 17–18 December 2026; nothing here starts implementation. No module repository exists; no module is implemented, verified or integrated. |
| **Related documents** | [Source-of-truth matrix](roadmap/part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md) · [Part 6 package index](roadmap/part-06/README.md) · [Reports index](reports/README.md) |
| **Change history** | v1.0 (2026-12-16) — created by Part 6 consolidation · v1.1 (2026-12-17) — updated by Part 10 final planning (§38, reference-repository governance) · v1.2 (2026-12-17) — final project audit: refreshed stale git/test/benchmark status claims · v1.3 (2026-12-17) — Q1/Q13/Q14/Q16/Q17 and A5 resolution pass · v1.4 (2026-12-18) — D1–D10 and Q2–Q12, Q15 resolved; Phase 12.5–12.8 done; status refreshed |

**Evidence labels used below:** `verified` = checked against the live repository in this session; `documentation_only` = supported by documents/reports but not re-executed; `agent_reported` = claimed by a tool/agent, not independently confirmed; `unverified` = no evidence; `partially_verified` = some evidence confirmed, gaps remain.

---

## 1. Executive overview

SKYLAR is a **free, local, private, always-listening personal AI platform** that runs on one Windows laptop (Dell Vostro 14-3468: i3-7100U, 16 GB RAM, Intel HD 620, no CUDA) as a native process — no containers, no paid services, no third-party API keys ([`idea/README.md`](../idea/README.md), [`setup/environment.md`](../setup/environment.md)).

The Master Development process (Parts 1–10) is evolving SKYLAR from a working prototype into a **modular AI ecosystem**: a central `skylar` platform orchestrating 11 proposed boundaries extracted from the existing monolith (E01–E11) plus 17 proposed specialised modules (M01–M17), each in its own repository, integrated through a versioned HTTP contract.

**Where things stand (verified 2026-12-16):**

- The monolith exists and works: FastAPI backend + React frontend, chat, local LLM routing, voice, memory, document Q&A, agents, approval-gated tools, security controls, backups, device tokens, TLS config. Phases 0–11 are recorded complete with documented gaps; Phase 12 is in progress ([`docs/reports/part-01/PART_01_FINAL_REPORT.md`](reports/part-01/PART_01_FINAL_REPORT.md) — `verified` for file/git state; test results are `agent_reported` from that report's own runs).
- The modular ecosystem is **entirely proposed**: 28 module repositories + central `skylar` = 29 repositories; **none created**. D1–D10 were approved on 18 December 2026, so the architecture, research, roadmap and standards documents describe an approved long-term target that is created just-in-time in staged waves.
- All Master Development parts 1–10 are complete as planning/documentation stages; the working tree is clean at `899e97b` (`verified` 2026-12-17). A post-Part-10 documentation cleanup and `idea/` scope reconciliation were committed in `e203f6d`–`899e97b`.

## 2. Project vision and objectives

From the authoritative spec ([`idea/part-01-vision.md`](../idea/part-01-vision.md)):

- **What it is:** a personal AI friend, guide and partner living on the user's laptop — natural conversation ("Sky, are you awake?"), always-listening until a closing phrase, honest over flattering, private by default.
- **Core promises:** Free (₹0), Local (own models, no cloud AI, no API keys), Private (conversations stay on the machine), Legal (permitted sources only), Safe (approval-gated side effects, logged), Learning (visible, approvable steps), Honest (says when it doesn't know, shows sources).
- **Requirements register:** R01–R38 in `idea/part-01` §2 — conversation, models, app linking (Gmail/Sheets), learn-with-confirmation, tutor, monorepo, no containers, SentinelMind sub-module, avatar, tool rules, estimates.
- **Honest expectations:** a small local model on a 2-core laptop cannot match frontier cloud models; SKYLAR closes the gap with tools, decomposition, self-checks and measurement (`idea/` §1.4).

The modular ecosystem extends this vision: each capability becomes an independently developed, tested and released module behind contracts, so the platform can grow without one monolith absorbing everything.

## 3. Existing SKYLAR baseline

Verified live state (final audit, 2026-12-17; HEAD has since advanced to `1a87f45` with the documentation-error resolution commits — tree clean, `verified` via `git status`/`git log`): branch `main`, all prior uncommitted work (docs tree, benchmark JSONs, eval scripts, ADR-019..026) committed across `e55c1e4`–`899e97b`, plus the Q1/Q13/Q14/Q16/Q17 resolutions and A5 tooling in `9b9c01c`–`1a87f45`.

Existing monolith (per Part 1 audit, `agent_reported` test evidence):

| Layer | State |
|---|---|
| Backend | FastAPI app (`backend/api/skylar_api`), uv workspace packages: `core`, `llm`, `tools`, `memory`, `voice`, `research`, `skylar_agents`, `presence`; SQLite default / PostgreSQL via `DATABASE_URL`; Alembic migrations |
| Frontend | React + TypeScript + Vite, served from API origin; SSE streaming; Vitest + Playwright |
| Capabilities | Streaming chat with saved history; Ollama + cloud-provider routing with budget/retry/fallback; model selection; Whisper STT + Piper TTS; code-drawn `SkylarAvatar` (6 poses); scoped memory + hybrid retrieval; PDF/DOCX ingestion with citations; five agents + task board + coordinator + budgets; approval-gated tools with workspace confinement and command allow-list; export/delete; AES-256-GCM encrypted backup; kill switch; per-device SHA-256 tokens; TLS config; responsive phone layout |
| Known gaps | Phase 6B Figma artwork (6B.1–6B.7) is not drawn (Q15 accepts the code-drawn avatar for the prototype); Phase 12.7 Android companion and Gate 12's real-phone check stay open |

Full audit: [`docs/reports/part-01/PART_01_FINAL_REPORT.md`](reports/part-01/PART_01_FINAL_REPORT.md); baseline detail: [`docs/roadmap/part-04/CURRENT_PROJECT_BASELINE.md`](roadmap/part-04/CURRENT_PROJECT_BASELINE.md).

## 4. Current implementation status

- Official ledger: [`idea/part-06-implementation-plan.md`](../idea/part-06-implementation-plan.md) §16 — Phases 0–12. Phases 0–11 recorded complete with documented gaps; hardening tasks 1–24 done; Phase 12.1–12.6 and 12.8 done, 12.7 and Gate 12 open; 6B Figma tasks open as optional later polish. **Ledger untouched by Parts 1–6.**
- Prototype tag: `v0.1-prototype`.
- Test baseline (`verified` 2026-12-17 by direct run): `tasks.py check` **passes** — ruff clean, `ruff format` 183 files clean, mypy clean on 63 files, pytest **726 passed / 1 skipped** (~157s; 725 before the HSTS test was added on 17 Dec). Earlier reports of a ruff failure on the eval scripts are stale: the scripts were committed in `8b8920c` and are lint-clean. Frontend: 51 Vitest + 14 Playwright per Part 1/4 reports (`agent_reported`, not re-run). Roadmap A task A1's original premise no longer holds — the roadmap document itself is unchanged (historical).
- Stale docs noted by Part 1: `idea/README.md` status line and `part-05` §15.7 lag actual phase/test state (historical staleness; owned by Roadmap A A4).

## 5. Scope and requirements

- Scope authority: `idea/` only. The ten-part spec covers vision (P1), machine/tokens (P2), voice/models/brain/tutor (P3), apps/agents/security/avatar (P4), repo/modules/setup (P5), implementation plan/ledger (P6), costs/data/tooling/risks (P7), time/profile/token-track (P8), appendices A–F (P9), appendices G–M (P10).
- The modular ecosystem (E01–E11, M01–M17, 29 repos) is **derived work** created by Master Development Parts 2–4 — it is a proposal layered on the spec, recorded via ADR-019..026 in `idea/part-10-appendices-g-m.md`, and approved in principle on 18 December 2026 (D1–D10 resolved); no repository is created and no module is implemented.
- Out of scope for the prototype per spec: Docker/Kubernetes, paid APIs, cloud AI, deployment, Android build (deferred), wake word (optional/unbuilt).

## 6. System architecture

Canonical: [`docs/architecture/SKYLAR_MASTER_ARCHITECTURE.md`](architecture/SKYLAR_MASTER_ARCHITECTURE.md) — **proposed**.

```text
                 +-----------------------------+
                 |   Central SKYLAR platform   |   repo: skylar
                 |  React UI + FastAPI gateway |
                 |  Registry / discovery       |
                 |  Auth / policy / approvals  |
                 |  Scheduler / audit / health |
                 +--------------+--------------+
                                |  versioned HTTP module contract (localhost)
        +-----------------------+-----------------------+
        |                       |                       |
  Existing modules         Specialised modules      SentinelMind
  E01–E11 (own repos)      M01–M17 (own repos)      (inside M14 repo)
```

- Central platform is the only holder of the user token, central vault and platform audit log.
- Modules never read the vault, core database, master/device tokens or another module's data.
- Contract: versioned HTTP — `GET /health`, `GET /capabilities`, `POST /v1/execute`, `GET /v1/status/{task_id}`, cancel — **draft pending D5/D6**; MCP optional/off by default (D9 pending). Detail: [`MODULE_API_STANDARD.md`](architecture/MODULE_API_STANDARD.md), [`API_AND_CONTRACT_ENGINEERING_STANDARD.md`](architecture/API_AND_CONTRACT_ENGINEERING_STANDARD.md).
- Development stages A–E (architecture → independent dev → verification → integration → ecosystem); Part 4 adds Stage F (release) — see §19.

## 7. Central platform (`skylar`)

Canonical detail: [`docs/roadmap/part-04/CENTRAL_SKYLAR_PLATFORM_ROADMAP.md`](roadmap/part-04/CENTRAL_SKYLAR_PLATFORM_ROADMAP.md) — all 21 capabilities assessed.

| Capability | Exists today? | Planned increment |
|---|---|---|
| UI, user auth, device tokens, kill switch, policy/permission gate, audit sink, vault | **Yes** (monolith) | Retained centrally |
| Module registry, discovery, capability index, version-compat check | **No** | C1 (Wave 1A) |
| Module client/adapter, scoped tokens, timeouts/cancel, retries, circuit breaker, SSE proxy, async task map, feature flags | **No** | C1 (Wave 1A) |
| Lifecycle manager (on-demand start/idle stop), resource scheduler (single-heavy-workload mutex), module status UI, export/delete across modules, multi-module routing, contract dual-major support | **No** | C2 (Wave 1B/2), C3 (Wave 3/4) |

Central evolves in three lean increments (C1 ~6–10 fd, C2 ~6–9 fd, C3 ~5–8 fd) — `documentation_only` estimate. Boundary rule: **E02 orchestrates agent turns/tasks/budgets; the central registry orchestrates module processes/routing/health. Modules never call the registry control plane.**

## 8. Existing module boundaries E01–E11

Canonical detail: [`EXISTING_MODULE_CATALOG.md`](architecture/EXISTING_MODULE_CATALOG.md) (boundary design) + [`module-research/EXISTING_MODULE_RESEARCH.md`](research/module-research/EXISTING_MODULE_RESEARCH.md) (21-field profiles) + [`MODULE_BY_MODULE_ROADMAP.md`](roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md) (32-field execution profiles). **All proposed; none extracted.** E11 pending D1.

| ID | Repo (proposed) | Purpose | Current code location | Extraction status | Wave | Key deps | Acceptance (summary) |
|---|---|---|---|---|---|---|---|
| E01 | `skylar-module-chat` | Conversations, messages, streaming, context/summaries | `skylar_api` chat routes, `context.py` | Not extracted | 2 | E03; opt E04/E05/E02 | Standalone fake chat, stream/stop, history parity |
| E02 | `skylar-module-agent-orchestration` | Agent loop, registry, skills, coordinator, task board, runs, budgets | `skylar_agents` package, `main.py` routes | Not extracted | 2 | E03, E07; opt E04/E09 | Fake run, budgets, locks, approvals, idempotent resume |
| E03 | `skylar-module-llm` | Providers, router, fallback, retry, budget, model selection | `packages/llm` | Not extracted | 1A | None core | Fake complete/stream/embed, timeout/retry/fallback, no key leak |
| E04 | `skylar-module-memory` | Scoped memory, hybrid retrieval, review, expiry, export | `packages/memory` | Not extracted | 2 | E03 embed; opt E10/M03 | Scopes, review, recall, edit/delete/export |
| E05 | `skylar-module-rag` | PDF/DOCX ingest, chunks, embeddings, retrieval, citations | `packages/memory/documents.py` | Not extracted | 2 | E03 embed; opt E04/E10/M04 | Ingest, bad-file checks, retrieval/citations, delete cascade |
| E06 | `skylar-module-voice` | Whisper STT, Piper TTS, resident worker, audio interfaces | `packages/voice` | Not extracted | 1B | None core | Fake STT/TTS, worker shutdown, corrupt audio, licence notice |
| E07 | `skylar-module-tools` | Tool registry, built-ins, workspace confinement, permission gate, approvals | `packages/tools`, approvals API | Not extracted | 2 | E09 audit/policy; opt E11 | Approval matrix, expiry/replay/args binding, confinement, audit |
| E08 | `skylar-module-evaluation` | Eval scripts: agents, memory, retrieval, voice, prompts, tokens | `backend/scripts/` eval + tests | Not extracted; eval scripts committed and lint-clean (A1 premise resolved) | 1A | Opt all module adapters | Fake eval, metric/report/threshold tests, lint clean |
| E09 | `skylar-module-security` | Security policy, audit schema, redaction, untrusted wrapper, backup helpers | `headers.py`, `limits.py`, audit, `core.untrusted` | **Stays central longer** — helpers/ports only in Wave 3 | 3 | None core | Helpers pass; central enforcement unchanged |
| E10 | `skylar-module-data` | DB engine, migrations, persistence adapters, backup/export | `db.py`, `models.py`, Alembic | **Stays central longer** — storage ports only in Wave 3 (needs A8 Postgres) | 3 | None core | Per-domain adapters, migration parity, namespace isolation |
| E11 | `skylar-module-research` | Web search, page fetch, research pipeline, claim verification, cache | `packages/research` (only `PageFetcher` wired) | Not extracted; **pending D1** | 1A (if approved) | E09 egress policy; opt E03/E07 | Fake pipeline, blocked hosts, verification, untrusted marking |

Non-goals common to all: no central vault/DB/secret access; no module-to-module DB reads; standalone operation without central repo. E11 remains **pending** while D1 is unapproved.

## 9. Specialised modules M01–M17

Canonical detail: [`SPECIALISED_MODULE_CATALOG.md`](architecture/SPECIALISED_MODULE_CATALOG.md) + [`module-research/SPECIALISED_MODULE_RESEARCH.md`](research/module-research/SPECIALISED_MODULE_RESEARCH.md) + [`MODULE_BY_MODULE_ROADMAP.md`](roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md). **All proposed; 0/17 implemented, verified or integrated.** Tech stacks are proposals pending D7.

| ID | Repo (proposed) | Purpose | Deps | HW class | Wave | Status |
|---|---|---|---|---|---|---|
| M01 | `skylar-module-llm-optimisation` | Quantisation, HW-aware selection, profiling, token cost, prompt compression, optimisation benchmarks | E03; opt E08/M11 | Moderate CPU; opt GPU | 3 | Proposed |
| M02 | `skylar-module-agent-evaluation` | Agent traces, task scoring, tool accuracy, failure analysis, latency/cost, multi-agent eval | Opt E02/E08/M11 | Lightweight CPU | 1B | Proposed |
| M03 | `skylar-module-adaptive-memory` | Graph memory, entity/relation extraction, temporal retrieval, consolidation, GraphRAG eval | E04 required; opt E05/E03/M04 | Moderate CPU; opt GPU | 3 | Proposed |
| M04 | `skylar-module-multimodal` | Text/image/audio embeddings, cross-modal search, image/doc understanding | Opt E03/E05/M03 | Moderate CPU; opt GPU | 4 | Proposed |
| M05 | `skylar-module-federated-learning` | FL simulations, non-IID splits, DP + secure aggregation research | Opt M08 | Lightweight CPU toy; cloud GPU | 4 | Proposed |
| M06 | `skylar-module-industrial-anomaly` | Sensor/time-series anomaly, visual defects, fault classification, maintenance, explanations | Opt M09/M08 | Moderate CPU; opt GPU | 4 | Proposed |
| M07 | `skylar-module-multilingual-nlp` | Language ID, translation adapters, multilingual embeddings, code-mix, regional eval | Opt E03/E06/M04 | Moderate CPU; opt GPU | 4 | Proposed |
| M08 | `skylar-module-mlops` | Experiment tracking, pipelines, model registry, drift, reproducibility, monitoring, ML CI/CD | Opt M05/M06/M10/M16 | Lightweight CPU; cloud GPU training | 4 | Proposed |
| M09 | `skylar-module-explainable-ai` | Attribution, interpretability, fairness, uncertainty, explanation quality, review reports | Opt M06/M17/E09 | Lightweight–Moderate CPU | 3 | Proposed |
| M10 | `skylar-module-rl-decision` | RL algorithms, toy environments, reward design, policy evaluation, safe exploration | Opt M08/M09 | Lightweight CPU toy; cloud GPU | 4 | Proposed |
| M11 | `skylar-module-llm-benchmarking` | Prompt eval, zero/few-shot, role/structured prompts, model comparison, versioned datasets | E03 or adapter; opt E08 | Lightweight CPU | 1B | Proposed |
| M12 | `skylar-module-software-engineering` | Repo analysis, code review, quality checks, test proposals, docs analysis, maintenance reports — **hosts DevPilot** (pending D4) | Opt E03/E11/M14 | Lightweight CPU static | 1A (MVP) | Proposed |
| M13 | `skylar-module-cloud-devops` | IaC/config/CI analysis, container checks, deployment plans, monitoring, cost suggestions | Opt M14 | Lightweight CPU | 3 | Proposed |
| M14 | `skylar-module-security-compliance` | Vulnerability assessment, SCA, dependency/config checks, compliance mapping, risk reports, defensive intelligence — **hosts SentinelMind** (pending D3) | Opt E09/E11/M13 | Lightweight CPU base; SentinelMind heavy | 3 base; SentinelMind Wave 4 | Proposed |
| M15 | `skylar-module-agent-security` | Prompt-injection tests, threat models, tool-abuse/permission-boundary tests, controlled exfil sims, policy validation — mock environments only | E07 contract; opt E02/M02/E09 | Lightweight CPU | 1B | Proposed |
| M16 | `skylar-module-video-intelligence` | Object/event detection, temporal analysis, multi-camera correlation, video retrieval, summaries | Opt M04/M08 | Heavy CPU; opt/cloud GPU | 4 | Proposed |
| M17 | `skylar-module-recommendation-rl` | Preference models, conversational recommendations, feedback ranking, explanations, offline policy eval | Opt M10/M09/E03 | Lightweight–Moderate CPU; cloud GPU | 4 | Proposed |

Per-module fields (purpose, problem, scope, non-goals, capabilities, inputs/outputs, technology, reuse, security, hardware, research refs, benchmarks, standalone demo, tests, integration, wave, acceptance, status, approval deps) are fully specified in the three canonical docs linked above — this table is the navigational index, not a second profile.

Safety limits (from catalog + research): SentinelMind mock-only inside M14; M15 mock-only with synthetic fake secrets; M05/M17 make no unproven privacy/improvement claims; M13 static-only by default (no live cloud); M16 last due to hardware.

## 10. Module ownership and overlap boundaries

Canonical: [`MODULE_DEPENDENCY_MATRIX.md`](architecture/MODULE_DEPENDENCY_MATRIX.md) §4 + Part 3 `RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md` §D4. No ownership changed by Part 6.

| Overlap | Owner | Must not own | Boundary |
|---|---|---|---|
| E08 vs M02 vs M11 | E08 = SKYLAR regression suites/runner; M02 = agent trace/reliability analytics; M11 = public/versioned LLM/prompt benchmarks | No duplicate benchmark runners | Contract: E08 runs suites, M02 analyses traces, M11 owns datasets |
| E04 vs M03 | E04 = canonical memory records/scopes | M03 owns only derived graph/temporal indexes | Directional contract; M03 never replaces E04 records |
| E03 vs M01 | E03 = runtime provider/router/budget | M01 = optimisation experiments/recommendations | M01 consumes E03, never routes production traffic |
| E05 vs M03/M04 | E05 = documents/chunks/citations | M03/M04 add graph/multimodal layers, not citations | E05 citation ownership preserved |
| E09 vs M14 vs M15 vs M13 | E09 = platform enforcement/audit | M14 = vuln/compliance assessment; M15 = controlled agent red-team; M13 = static IaC/config | Central enforcement stays authoritative |
| M12/DevPilot vs E08/M14/M15 | M12 = read-only dev evidence/analysis | Calls optional read-only adapters; replaces no owner | Five evidence levels mandatory |
| E02 vs central registry | E02 = agent loop/task board/checkpoints | Central = module processes/lifecycle/scheduler | Modules never call registry control plane |
| M10 vs M17 | M10 = RL algorithms/environments | M17 = recommendation domain/eval | M17 consumes M10 |
| E11 vs M12/M13 | E11 = web search/fetch/verify | M12/M13 must use E11 or approved allow-list — no own arbitrary fetch | Egress policy via E09 |

Circular-dependency rules: registry→modules only; E07→E09 audit one-way; E02 never manages module processes; E04/E05↔M03/M04 directional. No module reads another's database.

## 11. Dependency architecture

Canonical: [`MODULE_DEPENDENCY_MATRIX.md`](architecture/MODULE_DEPENDENCY_MATRIX.md) + [`DEPENDENCY_AND_CRITICAL_PATH.md`](roadmap/part-04/DEPENDENCY_AND_CRITICAL_PATH.md) (10 dependency types, full matrix, Mermaid critical path) + [`MODULE_DEVELOPMENT_ROADMAP.md`](research/MODULE_DEVELOPMENT_ROADMAP.md) (Part 3 DAG).

Core chains: E03 unblocks E01/E02/E04/E05 and M01/M07/M11/M17; E04→E05; E05→E01; E07+E09p→E02; E04/E05→M03; M14 base precedes SentinelMind; A8 (Postgres) precedes E10/E01/E04/E05 Stage E. Critical path: approvals → Roadmap A (A1, A9) → Wave 0 → E03 → E04/E05 & E07 → E02 → E09p/E10p → central Stage E.

## 12. API and contract architecture

- Proposed common contract v1: `GET /health`, `GET /capabilities`, `POST /v1/execute`, `GET /v1/status/{task_id}`, task cancel; long work async; uniform error envelope; contract-test kit ([`MODULE_API_STANDARD.md`](architecture/MODULE_API_STANDARD.md)).
- Part 3 additions pending D5: SSE stream event schema, `Idempotency-Key`/`409`, `UntrustedText`/provenance/evidence fields, data classification, task TTL ≥3600s, `X-SKYLAR-Trace-ID`, scoped-token requirements, rate-limit headers, retry rules.
- **Contract v1 is a draft — not frozen.** Wave 0 freezes `contracts/modules/v1/` schemas + fixtures ([`ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`](roadmap/part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md)). Until D5/D6 approval, label implementations `contract: "1.0-draft"`.
- MCP: optional, off by default (D9 pending).

## 13. Data ownership and persistence

Canonical: [`MODULE_DATA_OWNERSHIP.md`](architecture/MODULE_DATA_OWNERSHIP.md).

- Central owns: user auth, vault, platform audit, registry/config, module token hashes.
- Each module owns its domain data in its own store (`${SKYLAR_HOME}/modules/<id>`); named data-sharing classes only; no cross-module DB reads.
- Default persistence: SQLite + JSONL first; PostgreSQL via `DATABASE_URL` (central, parity unverified — A8); no Neo4j/FalkorDB/Redis/Elasticsearch/Mongo/Cassandra by default (spec §18 schedule; research confirms laptop fit). Embeddings stay JSON text with Python hybrid retrieval; pgvector is deferred with a measured trigger (ADR-027: 1,000 embedded memories plus chunks, retrieval p95 over 100 ms, or a shared PostgreSQL corpus).
- Datasets/model weights outside Git; public/synthetic data only for shared/cloud GPU.

## 14. Security and trust architecture

Canonical: [`MODULE_SECURITY_STANDARD.md`](architecture/MODULE_SECURITY_STANDARD.md), [`SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md`](architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md), [`SECURITY_AND_QUALITY_GATES.md`](roadmap/part-04/SECURITY_AND_QUALITY_GATES.md) (21 controls), `idea/` Part 9 Appendix F (threat model).

Core controls: central gateway enforcement stays authoritative; per-module scoped bearer tokens hashed at rest (D6 approved 18 December 2026); default-deny egress (`allowed_hosts: []` default); loopback binding + remote allow-list; workspace real-path/symlink confinement; secret redaction; `UntrustedText` fencing + `RunTaint` lethal-trio; single-use argument-bound approvals; Gitleaks + pip-audit + optional Semgrep CE/Trivy; OWASP ASVS 5.0.0 / AISVS 1.01 / LLM-Agentic Top 10 2026 alignment; audit without secrets; cross-module and failure isolation; licence controls (Piper GPL process boundary ADR-013; public-domain LJSpeech default voice since 19 December 2026; Lessac replaced; reject Zphisher/AGPL copying).

## 15. Research and technology decisions

- Decision registers: D1–D10 ([`APPROVAL_DECISION_REGISTER.md`](roadmap/part-04/APPROVAL_DECISION_REGISTER.md)) and Q1–Q17 — **resolved 17–18 December 2026**. Research register: [`RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md`](research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md).
- Technology matrix: [`MODULE_TECHNOLOGY_DECISION_MATRIX.md`](research/MODULE_TECHNOLOGY_DECISION_MATRIX.md) — Python 3.12 + FastAPI + Pydantic + uv + pytest + SQLite/JSONL/NetworkX default; React/TS stays central; Java 21 Spring Boot only inside SentinelMind; optional heavy ML libs per module; CLI+HTTP for analysis modules.
- Rejected/avoided as defaults: AutoGen (archived), LangGraph/CrewAI/Composio frameworks, Opik/Langfuse heavy observability, Neo4j/FalkorDB/Redis/vector DBs, Docker/Kubernetes (ADR-017), Zphisher code.
- Engineering standards: [`ENGINEERING_STANDARDS.md`](architecture/ENGINEERING_STANDARDS.md) + four companion standards — all `proposed`, each labelled with pending-decision dependencies.
- Research evidence base: 46 repository comparison rows (43 unique), 28 module research profiles, source register with access dates — [`docs/research/README.md`](research/README.md), [`SOURCE_REGISTER.md`](research/SOURCE_REGISTER.md).

## 16. Benchmark evidence and limitations

Canonical index: [`BENCHMARK_INVENTORY.md`](research/BENCHMARK_INVENTORY.md) → raw JSON in [`idea/benchmarks/`](../idea/benchmarks/README.md); published numbers in `idea/part-10` Appendix L.

- Six JSON files + README: token_bench_t1, t2_curve, agent_eval (1b, 3b with 20.9h outlier), long_prompt, model_compare — all committed in `8b8920c`.
- **Limitations:** single machine, small n, Q4_K_M quantisation, CPU-only; results are point-in-time — not general performance claims.
- Headline measured figures (Appendix L, `verified` as published spec data): llama3.2:1b ~12.1 tok/s, 0.47s TTFT; 3b ~5.5 tok/s; voice 2.5s question→speech vs 5s target; retrieval 12/12.
- Part 1's live-diff observation: agent eval on 1b shows real runs can hit token budget (`stopped` at 76.6s) — `agent_reported` from report; the data is now committed.

## 17. Engineering standards

`docs/architecture/` Part 5 set (all proposed): `ENGINEERING_STANDARDS.md` (Python 3.12/FastAPI/Pydantic/uv/SQLite-first, pending D7), `REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md`, `API_AND_CONTRACT_ENGINEERING_STANDARD.md` (Contract v1 draft), `SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md`, `INTEGRATION_AND_RELEASE_STANDARD.md`. Workflow docs in [`docs/roadmap/part-05/`](roadmap/part-05/README.md).

## 18. Testing and verification strategy

[`TESTING_AND_VERIFICATION_STRATEGY.md`](roadmap/part-05/TESTING_AND_VERIFICATION_STRATEGY.md): 10 layers (unit → central compatibility), offline-by-default, honest-reporting rule, contract-test kit mandatory for HTTP modules, no arbitrary coverage targets. Existing central baseline: ruff/format/mypy/pytest + Vitest + Playwright + `tasks.py security` + gitleaks. Evidence labels mandatory; `agent_reported` → `verified` only after independent re-run.

## 19. Module development lifecycle

[`MODULE_DEVELOPMENT_LIFECYCLE.md`](roadmap/part-05/MODULE_DEVELOPMENT_LIFECYCLE.md): **19 stages** — proposal → scope/dependency/architecture approval (Stage A) → repo prep → contract approval → implementation assignment → independent dev → local testing → standalone verification (Stage C) → security/licence review (Stage D) → PR → independent review → central adapter prep → integration testing (Stage E) → regression → versioned release (Stage F) → registry update → ledger update.

Reconciliation with Part 4: Part 4's Stage A–F gates map onto lifecycle stages 4/10/11/15/17/18; the lifecycle adds governance stages (1–3, 5–9, 12–14, 19) around them. **One workflow, not two** — the lifecycle is the operational detail; Stage A–F are the gate checkpoints. Ledger (`idea/part-06`) updates only at stage 19 after verified checks. No mismatch found that creates competing workflows — see [`ROADMAP_AND_DEPENDENCY_RECONCILIATION.md`](roadmap/part-06/ROADMAP_AND_DEPENDENCY_RECONCILIATION.md).

## 20. Standalone execution

[`STANDALONE_EXECUTION_STANDARD.md`](architecture/STANDALONE_EXECUTION_STANDARD.md): every module runs without central repo/DB/vault; fake providers/fixtures default; module-prefixed `.env.example`; `<1s` `/health` without model loads; clean-clone Stage C checklist + report template. Demo modes per module declared in research profiles.

## 21. Central integration

[`FINAL_INTEGRATION_STRATEGY.md`](architecture/FINAL_INTEGRATION_STRATEGY.md) + [`STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md`](roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md) + [`INTEGRATION_AND_RELEASE_STANDARD.md`](architecture/INTEGRATION_AND_RELEASE_STANDARD.md): five-layer separation (module internals / contract / central adapter / registry-policy-scheduler / tests); feature-flag rollout; pin rollback; central increments C1–C3 (§7). Existing modules extract one at a time behind flags; old behaviour stays until regression parity.

## 22. Release and versioning

[`MODULE_VERSIONING_AND_RELEASE_POLICY.md`](architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md): semver per module + separate common contract version; central pins tested versions (`>=1.0 <2.0` contract check at registration, never auto-upgrade); release gates; deprecation policy; module status labels (`proposed`/`accepted`/`implemented`/`historical` vocabulary in [`DOCUMENTATION_GOVERNANCE.md`](roadmap/part-05/DOCUMENTATION_GOVERNANCE.md)).

## 23. AI development-tool governance

Fixed six tools — no additions/replacements without explicit approval: **Freebuff** (bounded scoped tasks), **Devin** (delegated multi-file work packages), **GitHub Copilot** (IDE assist, reviews, tests), **GitHub Codespaces** (cloud Linux env — *not* an agent), **Antigravity** (architecture/complex integration), **Google Jules** (async PR-producing tasks). Detail: [`AI_TOOL_COORDINATION_WORKFLOW.md`](roadmap/part-05/AI_TOOL_COORDINATION_WORKFLOW.md) + [`AI_DEVELOPMENT_TOOL_ALLOCATION.md`](roadmap/part-04/AI_DEVELOPMENT_TOOL_ALLOCATION.md).

Summary rules: no shared state between tools; one implementation owner per task packet (13 fields); branch/file-scope locks; dependency + approval checks before work; independent post-edit verification; evidence-based handoffs; no auto-merge. Part 8 owns the deeper orchestration spec — Part 6 consolidates only.

## 24. DevPilot

Proposed **read-only engineering-intelligence subsystem inside M12** `skylar-module-software-engineering` (Option B, pending D4). 18 capability areas; five evidence levels (`verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`); no edits/commits/pushes/deploys; no arbitrary repo script execution; no central vault/secrets; supports all six tools by producing verified evidence. Detail: [`docs/research/devpilot/`](research/devpilot/README.md) + [`DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md`](roadmap/part-04/DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md). **Not implemented.**

## 25. SentinelMind

Cybersecurity research subproject **inside M14** `skylar-module-security-compliance` at `sentinelmind/` (pending D3). Current state: spec only — `module.yaml` (`mode: mock_only`, `allowed_hosts: []`, ports 8710 Python AI / 8711 Java Spring Boot, heavy workloads), README, `research.md` (S1–S6 plan). Rules: mock-only, public/synthetic data, own data folder, never vault/core DB, no network; S1 planning may run as a light slice; **S2–S6 gated behind Phase 12 (A7) + M14 base**. Spec: [`idea/part-09` Appendix A](../idea/part-09-appendices-a-f.md), [`modules/sentinelmind/`](../modules/sentinelmind/README.md). **Not implemented; do not start.**

## 26. Cloud and DevOps

[`docs/research/cloud-and-devops/README.md`](research/cloud-and-devops/README.md): ₹0 workflow = local laptop primary + GitHub Actions CI + Codespaces Free (~60h/mo 2-core, for Linux/Postgres/Java checks) + Kaggle Free (~30 GPU h/week, public/synthetic only). AWS/GCP trial credits are temporary — never depended on; Oracle Always Free optional demo host only (capacity/reclaim limits). M13 module covers IaC/CI analysis (static-first). No always-on hosting required by architecture.

## 27. Hardware and ₹0/month constraints

Baseline ([`setup/environment.md`](../setup/environment.md), measured 2026-12-02): i3-7100U 2c/4t, 16 GB RAM (~6.7 GB free), HD 620 no CUDA, Windows 11 native, D: ~700 GB free. Consequences: `llama3.2:1b` default chat model; 3B slow one-shot; 7B batch only; one loaded model at a time; one heavy workload at a time; CPU synthetic demos mandatory for every module; no local training; no Docker/K8s/local vector-DB/observability stacks; GPU work only on free cloud with public/synthetic data. Resource classes per module: [`MODULE_HARDWARE_FEASIBILITY.md`](architecture/MODULE_HARDWARE_FEASIBILITY.md) + [`MODULE_RESOURCE_FEASIBILITY.md`](research/MODULE_RESOURCE_FEASIBILITY.md).

## 28. Roadmap A — Existing SKYLAR stabilisation

Canonical: [`EXISTING_SKYLAR_STABILISATION_ROADMAP.md`](roadmap/part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md). Tasks A1–A9: A1 `tasks.py check` baseline (originally: untracked eval scripts failing lint — **premise resolved**: scripts committed in `8b8920c`, `tasks.py check` verified passing 2026-12-17; the roadmap document is unchanged as history); A2 HSTS doc/code + unused `ANTHROPIC_API_KEY`; A3 research route/UI vs README claim; A4 doc-drift pass; A5 missing `no-coauthor.yml`/`sync_agent_rules.py` (confirmed still absent 2026-12-17); A6 Phase 6B closure decision; A7 Phase 12 (12.5–12.8 + Gate 12); A8 PostgreSQL verification (CI/Codespaces); A9 clean security/E2E re-verification. **All proposed/open — none executed as roadmap tasks; code changes need separate authorisation.** Interaction rules: A1+A9 gate any E-module extraction; A2+A7 gate remote exposure/E09; A8 gates E10/Wave-2 DB changes; A7 gates SentinelMind runtime.

## 29. Roadmap B — Modular ecosystem

Canonical: [`MASTER_IMPLEMENTATION_ROADMAP.md`](roadmap/part-04/MASTER_IMPLEMENTATION_ROADMAP.md) + [`DEVELOPMENT_WAVES_AND_MILESTONES.md`](roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md) + [`MODULE_BY_MODULE_ROADMAP.md`](roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md).

- **Wave 0** (~10–15 fd): contract v1 schemas + fixtures, repo/CI templates, Stage C template, registry/token design — blocked on D5/D6/D7/D8/D10 approvals.
- **Wave 1A** (~30–46 fd): M12 DevPilot MVP, E03, E08, E11 (if D1), central adapter proof C1.
- **Wave 1B** (~35–55 fd): E06, M11, M02, M15, M12 1.1.
- **Wave 2** (~62–91 fd + C2): E04 → E05 → E01 → E07 → E02 (after A8 Postgres parity).
- **Wave 3** (~94–145 fd + C3): M01, M09, M03, E09 helpers, E10 ports, M13, M14 base.
- **Wave 4** (~100–152 fd + SentinelMind 40–70 fd): M04, M06, M07, M08, M10, M17, M05, M16 + SentinelMind S1–S6 (post-A7).
- Just-in-time repo creation: 0 repos before Wave 0; cohorts 1A (3–4) → 1B (7–8) → 2 (12–13) → 3 (19–20) → 4 (27–28 max).
- Effort figures are `documentation_only` estimates (2–3 focused h/day, 5–6 d/wk); realistic full completion ~19–25 months without SentinelMind, ~22–30 with — see [`EFFORT_ESTIMATES_AND_TIMELINE.md`](roadmap/part-04/EFFORT_ESTIMATES_AND_TIMELINE.md). Part 3's coarser 16–26-month module-only estimate was evaluated and extended, not overwritten.

## 30. Development waves and milestones

Milestones (Part 4): MS1 stabilised monolith + Wave 0 (~1.5 mo realistic); MS2 first usable slice (~4.5–5.5 mo); MS3 verified core + mobile (~10–13 mo); MS4 optimisation + security base (~15–19 mo); MS5a all 28 modules (~19–25 mo); MS5b + SentinelMind (~22–30 mo). Gates: every module passes Stage A→F; wave gates reviewed before next wave; `idea/part-06` ledger updated only on verified checks.

## 31. Risks

Two registers: Part 3 [`RISK_REGISTER.md`](research/RISK_REGISTER.md) (R01–R22) and Part 4 [`ROADMAP_RISK_REGISTER.md`](roadmap/part-04/ROADMAP_RISK_REGISTER.md) (RR-01–RR-18+). Top risks: 28-repo maintenance/burnout (R01/RR); E09/E10/E02 extraction coupling (R05/RR-01/02); contract drift (R04); security regression/token/egress (R06/RR-03–06); agent overclaiming (R19/RR-18); licence contamination (R09/RR-10); hardware limits (R10/RR-11); free-tier dependency (RR-12); SentinelMind creep (R14/RR-16); unresolved approvals blocking everything (R17). (The RR-14/A1 `tasks.py check` failure premise is resolved — check passes as of 2026-12-17.)

## 32. Decision and approval register

Canonical: [`APPROVAL_DECISION_REGISTER.md`](roadmap/part-04/APPROVAL_DECISION_REGISTER.md) — **resolved**:

- **D1–D10 (18 December 2026):** approve E11 `skylar-module-research`; 28-module/29-repo target with just-in-time staged creation; SentinelMind inside M14 mock-only; DevPilot inside M12 (Option B, read-only); Contract v1 + Part 3 additions frozen at Wave 0; scoped per-module bearer tokens; technology matrix defaults; Waves 0–4 order with gates; MCP optional and off; canonical repo names and docs layout.
- **Q1–Q17:** Q1, Q13, Q14, Q16 and Q17 resolved 17 December 2026 (lint fixed, research documented library-only, HSTS gated on TLS, no-coauthor/A5 implemented, uncommitted files committed); Q2–Q12 and Q15 resolved 18 December 2026 (MIT licence, private repos, loopback ports and data dirs, defer Phoenix, optional Semgrep/Trivy, Corsair and Hindsight identities, Wave 1A first, no Oracle VM, just-in-time repo profiles, M14 before SentinelMind, accept the code-drawn avatar for the prototype while the Figma artwork stays optional).
- Part 6 reconciliation: no status changes; new Part 6 findings registered separately in [`DECISION_AND_OPEN_QUESTION_RECONCILIATION.md`](roadmap/part-06/DECISION_AND_OPEN_QUESTION_RECONCILIATION.md) — none promoted into Q-register without user approval.

## 33. Source-of-truth policy

Canonical matrix: [`SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](roadmap/part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md). Summary: `idea/` = scope/requirements/ADRs/ledger; `docs/architecture/` = architecture + engineering standards; `docs/research/` = research/benchmarks index/decisions; `docs/roadmap/` = plans + workflow; `docs/reports/` = historical part reports (one copy each); this blueprint = consolidated overview only; benchmark raw data stays in `idea/benchmarks/`.

## 34. Documentation navigation

- Spec: [`idea/README.md`](../idea/README.md) → parts 1–10.
- Architecture: [`docs/architecture/README.md`](architecture/README.md) (14 Part 2 docs + 5 Part 5 standards).
- Research: [`docs/research/README.md`](research/README.md) (profiles, matrices, registers, benchmarks index).
- Roadmap: [`docs/roadmap/part-04/README.md`](roadmap/part-04/README.md), [`docs/roadmap/part-05/README.md`](roadmap/part-05/README.md), [`docs/roadmap/part-06/README.md`](roadmap/part-06/README.md).
- Reports: [`docs/reports/README.md`](reports/README.md).
- Machine/setup: [`setup/`](../setup/environment.md); SentinelMind spec: [`modules/sentinelmind/`](../modules/sentinelmind/README.md).

## 35. Remaining Parts 7–10

| Part | Scope | Input from Part 6 |
|---|---|---|
| 7 | Implementation readiness & final approval audit | [`PART_07_INPUT_AND_READINESS_GAPS.md`](roadmap/part-06/PART_07_INPUT_AND_READINESS_GAPS.md) |
| 8 | AI development-tool orchestration & governance | Consolidated tool rules (§23); deeper spec to be produced there |
| 9 | End-to-end workflow simulation & validation | Lifecycle + gates + contract draft as simulation basis |
| 10 | Final master plan & implementation authorisation | This blueprint + all registers; D1–D10 and Q1–Q17 resolved 17–18 December 2026 |

## 36. Limitations and unresolved issues

- **Nothing modular is implemented.** All E/M modules, contract v1, registry, adapters, DevPilot, SentinelMind are proposals pending approvals.
- D1–D10 and Q1–Q17 are resolved; Contract v1 is still draft and freezes at Wave 0; no module repo exists.
- Remaining known drift: the research package is not wired to `/api/research` or the UI — documented as library-only used through `open_url`; wiring is a feature decision, not a doc error. HSTS now emits only when TLS is configured and `idea/README.md` carries the current status (both fixed 17 December 2026). (`tasks.py check` passes — verified 2026-12-17.)
- Benchmark evidence remains single-machine small-n; all benchmark files are now committed.
- Effort estimates have wide error bars; free-tier quotas are point-in-time snapshots (access date 2026-12-16).
- Part 6 found additional consistency items — see the contradiction/gap register in [`REQUIREMENT_TRACEABILITY_AUDIT.md`](roadmap/part-06/REQUIREMENT_TRACEABILITY_AUDIT.md) and related Part 6 docs.

## 37. Change history

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-16 | Created by Part 6: consolidated Parts 1–5 outputs into single navigable reference; no spec/ledger/code changes; report locations standardised to `docs/reports/part-NN/` |
| 1.1 | 2026-12-17 | Updated by Part 10 final planning: Part 10 status section and reference-repository governance section added |
| 1.2 | 2026-12-17 | Final project audit: refreshed stale git state (tree now clean @ `899e97b`), `tasks.py check` result (now passing: 725 tests), benchmark commit state, A1/Q17 factual notes; no scope or decision changes |
| 1.3 | 2026-12-17 | Documentation-error resolution pass: Q1/Q13/Q14/Q16/Q17 resolved in the register; HSTS emitted only under TLS; A5 implemented (`no-coauthor.yml`, `sync_agent_rules.py`, `.githooks`, CI drift check); `idea/` ledgers and Appendix J refreshed to current state; test baseline now 726 |

---

## 38. Part 10 final planning status

Part 10 completed the final planning and governance stage. It produced `docs/roadmap/part-10/` and `docs/reports/part-10/PART_10_FINAL_REPORT.md`.

Part 10 verdict: `READY_WITH_EXPLICIT_PRECONDITIONS`.

Implementation is not authorised. D1–D10 and Q1–Q17 are resolved and ADR-019–026 align with the register, but the final master plan still waits for Wave 0, the frozen contract, live checks and explicit user approval for the modular work.

Part 9 results remain unchanged: 25 `PASS`, 14 `DRY_RUN`, 4 `BLOCKED`, 1 `UNAVAILABLE`, 0 `FAIL`.

Part 10 package index: [`docs/roadmap/part-10/README.md`](roadmap/part-10/README.md).

---

## External open-source reference-repository governance (post-Part-10)

- Canonical catalogue location: `docs/research/reference-repositories/`.
- Master register: `docs/research/reference-repositories/REFERENCE_REPOSITORY_MASTER_REGISTER.md`.
- User-starred references are marked `USER_STARRED_REFERENCE`. This status records user interest only. It does not approve adoption, licence use, dependency use, code copying or integration.
- The eight user-starred references are Paperclip, OpenJarvis, Future AGI, Zphisher, FalkorDB, Corsair, OLMES and Hindsight.
- `100_days_100_web_project` is explicitly excluded from the reference catalogue.
- Zphisher is restricted to defensive security research only. Do not run the toolkit, deploy phishing pages, collect credentials, capture tokens, create credential-harvesting infrastructure, provide operational phishing instructions or use it against real users or systems.
- Every module task packet must include a reference-research section. Implementation owners must recheck current maintenance, licence and architecture status before reuse.
- No reference repository is a SKYLAR repository, dependency, approved adoption or integrated component unless a separate evaluation and approval record exists.
