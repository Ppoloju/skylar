# Dependency Engineering and Critical Path

**Status:** Proposed dependency architecture (Part 4).  
**Rule:** Dependencies are versioned HTTP contracts (or explicitly scoped local adapters during monorepo extraction). Direct Python imports across module repositories and cross-module database joins are forbidden.

---

## 1. Ten Dependency Types

| Type | Definition | Blocks standalone dev? | Remediated by fake adapter? |
|---|---|---|---|
| 1. **Hard technical** | Runtime capability cannot function without an upstream service/interface (e.g., `E01` -> `E03` completion). | No (with fake) | **Yes** (fake provider/fixture) |
| 2. **Soft / optional** | Enrichment or optional mode; module must start and degrade gracefully when absent (e.g., `M12` -> `E03` explanation). | No | **Yes** |
| 3. **Contract** | Shared frozen schema (`contracts/modules/v1/`, streaming SSE, trace schema, permission model) required before interface coding. | **Yes** (until Wave 0 freezes schema) | Partially (stub draft) |
| 4. **Data** | Authoritative logical record ownership (`E04` memories -> `M03` graph; `E05` chunks -> `M03`/`M04`). | No (synthetic fixture) | **Yes** |
| 5. **Runtime** | External local process or binary required in live mode (Ollama, faster-whisper, Piper, SearXNG, JVM). | No (fake/offline mode) | **Yes** |
| 6. **Security** | Policy, scoped token, egress allow-list, or approval gate (`E07` -> `E09`; `E11` -> `E09`; `M15` -> `E07` contract). | No (local mock policy) | **Partially** (must test real security rules before Stage D/E) |
| 7. **Development-tool** | Local/cloud toolchain (`uv`, Python 3.12, Ruff, mypy, Node 24, JDK 21/Codespaces for SentinelMind). | Only if local host lacks it | **Yes** (Codespaces/CI) |
| 8. **Testing** | Downstream evaluation/regression harness (`E08`, `M02`, `M11`, `M15`) or synthetic lab target. | No | **Yes** |
| 9. **Integration** | Central `skylar` registry, adapter, feature flag, and UI wiring (`Stage D`). | No | No (blocks central `Stage D/E`) |
| 10. **Human approval** | Explicit user sign-off on D1–D10, Roadmap A choices, or high-risk gates (Phase 12, SentinelMind, write workflows). | **Yes** (stops repo creation) | **No** |

---

## 2. Complete 28-Module Dependency Matrix

| Source | Required / Upstream | Type | Why it exists | Blocks standalone dev? | Fake adapter removes immediate dep? | Blocks central integration? | What must be completed first |
|---|---|---|---|---|---|---|---|
| **E01** `skylar-module-chat` | `E03`, (`E04`, `E05`, `E02`, `E09` opt), Contract v1 SSE | Hard (`E03`), Soft (`E04/E05/E02`), Contract, Integration | Chat completion/streaming needs LLM runtime; context pulls memory/RAG snapshots | No | **Yes** | **Yes** (`E03` + SSE schema) | Wave 0 SSE schema, `E03` Stage C, `main.py` route split |
| **E02** `skylar-module-agent-orchestration` | `E03`, `E07`, (`E04`, `E01`, `E09`, `E08` opt) | Hard (`E03`, `E07`), Security (`E07`/`E09`), Contract | Agent loop proposes tool calls through `E07` gate and calls models via `E03` | No | **Yes** | **Yes** (`E03` & `E07`) | Wave 0 idempotency/async contract, `E03` & `E07` contracts, store ports |
| **E03** `skylar-module-llm` | Contract v1, (`Ollama`/cloud opt) | Contract, Runtime (live mode) | Shared model router, budget guard, and embedding interface for `E01/E02/E04/E05` | No | **Yes** (fake provider) | **Yes** (`A1`/`A9` + Contract v1) | Wave 0 Contract v1, `A1` lint fix, embedding port decision |
| **E04** `skylar-module-memory` | `E03` (embedder), (`E10`, `E09`, `M03` opt) | Hard (`E03` live embed), Soft (`E10/E09/M03`), Data | Scoped memory uses `E03` embeddings (hashing embedder in demo); split from `documents.py` | No | **Yes** (`HashingEmbedder`) | **Yes** (`E03` embed contract) | `E03` embed interface, split `memory` from `E05` `documents.py` |
| **E05** `skylar-module-rag` | `E03` (embedder), (`E04`, `E10`, `M04` opt) | Hard (`E03` live embed), Soft (`E10/M04`), Data | Document chunk embeddings use `E03`; decoupled from `E04` memory package | No | **Yes** (`HashingEmbedder`) | **Yes** (`E03` embed contract) | `E03` embed interface, split `documents.py` from `packages/memory` |
| **E06** `skylar-module-voice` | Contract v1, (`Whisper/Piper` runtime, `E03` opt) | Contract, Runtime (live audio) | Audio STT/TTS binary/worker lifecycle; Piper GPL subprocess boundary (ADR-013) | No | **Yes** (fake STT/TTS) | **Yes** (Contract v1 media/bytes) | Wave 0 Contract v1, `A1`/`A9` baseline clean |
| **E07** `skylar-module-tools` | `E09` (policy/audit port), (`E11` `open_url` opt) | Security (`E09`), Soft (`E11`), Contract | Tool gate enforces risk/approvals and emits mandatory one-way audit events to `E09`/central | No | **Yes** (local audit/file port) | **Yes** (`E09` audit schema + `A2`) | Wave 0 Contract v1, `E09` audit port interface, approval/audit extraction |
| **E08** `skylar-module-evaluation` | (`E02–E06`, `E11` opt targets), Contract v1 | Testing, Soft | Runs SKYLAR regression suites against fake or live module adapters | No | **Yes** (fake targets) | **Yes** (`A1` script lint fix) | `A1` fix on `eval_memory.py` & `model_compare.py`, Wave 0 report schema |
| **E09** `skylar-module-security` | (`E10` storage port opt), `A2`, `A7` | Security, Contract, Human approval | Defines policy/audit/redaction/backup helpers; gateway enforcement stays central | **Yes** (helpers only in Wave 3) | Partially | **Yes** (central regression gate) | `A2` HSTS fix, `A7` Phase 12 threat review, Wave 2 stability |
| **E10** `skylar-module-data` | `A8` Postgres verify, Domain schema ports (`E01–E05`, `E02`, `E07`) | Data, Testing (`A8`), Contract | Provides managed persistence adapters/migrations; domains own row semantics | **Yes** (staged in Wave 3) | No (needs real SQLite/PG parity) | **Yes** (`A8` Postgres + migration parity) | `A8` Postgres CI verify, `db.py` domain split in Wave 2 |
| **E11** `skylar-module-research` | **D1 approval**, `E09` egress policy, (`E03`, `E07` opt), `A3` | Human approval (D1), Security (`E09` egress), Soft (`E03`) | Search/fetch/verify pipeline; strict SSRF/egress rules; `E07` `open_url` calls `E11` | **Yes** (repo creation blocked by D1) | **Yes** (fake search/pages) | **Yes** (D1 + `A3` + `E09` egress) | D1 user approval, `A3` README/route decision, Wave 0 egress contract |
| **M01** `skylar-module-llm-optimisation` | `E03` (adapter), (`E08`, `M11` opt) | Contract (`E03`), Testing (`E08`/`M11`) | Token/latency/quantisation experiments recommend routing policies to `E03` | No | **Yes** (recorded/fake metrics) | **Yes** (`E03` adapter + `E08` gate) | `E03` Stage C, `M11`/`E08` fixture formats |
| **M02** `skylar-module-agent-evaluation` | (`E02` trace schema, `E08`, `M11`, `E09` opt) | Contract (OTel trace schema), Soft | Analyses agent traces/reliability without re-implementing `E02` or `E08` | No | **Yes** (synthetic traces) | No (standalone first; `E02` schema for live) | Wave 0 OTel-compatible trace schema (`evidence`/`trace_id`) |
| **M03** `skylar-module-adaptive-memory` | `E04` (memory records), (`E05` chunks, `E03` embed, `M04` opt) | Data (`E04`/`E05`), Soft (`E03`) | Builds temporal GraphRAG indexes over `E04`/`E05` IDs without replacing canonical stores | No | **Yes** (synthetic notes fixture) | **Yes** (`E04` & `E05` contracts) | `E04` & `E05` Stage C contracts (Wave 2) |
| **M04** `skylar-module-multimodal` | (`E03`, `E05`, `M03` opt) | Soft, Data (`E05` citations), Runtime (ONNX opt) | Adds cross-modal embeddings while `E05` retains canonical document citations | No | **Yes** (fake encoder + tiny fixtures) | Soft (`E05` IDs if integrated) | Wave 0 media limits; `E05` contract if integrated |
| **M05** `skylar-module-federated-learning` | (`M08` opt tracking), Cloud GPU (real mode) | Soft (`M08`), Dev-tool (Kaggle optional) | Simulated FL/DP experiments; no live network clients | No | **Yes** (2–5 simulated clients) | No (standalone research) | Wave 0 template; optional `M08` contract |
| **M06** `skylar-module-industrial-anomaly` | (`M09` explanations, `M08` tracking opt) | Soft (`M09`, `M08`) | Synthetic sensor/defect analysis; delegates generic explanations to `M09` | No | **Yes** (synthetic series/images) | No (standalone research) | Wave 0 template; optional `M09` contract |
| **M07** `skylar-module-multilingual-nlp` | (`E03`, `E06`, `M04` opt) | Soft, Runtime (Indic models opt) | Language ID/code-mix/translation adapters; optional `E06` voice hook | No | **Yes** (rule/fake adapter) | Soft (`E03`/`E06` if integrated) | Wave 0 template; model licence review |
| **M08** `skylar-module-mlops` | (`M05`, `M06`, `M10`, `M16` opt inputs) | Soft | Local experiment tracking, artifact hashes, drift checks | No | **Yes** (tiny sklearn toy run) | No (standalone first) | Wave 0 template |
| **M09** `skylar-module-explainable-ai` | (`M06`, `M17`, `E09` opt) | Soft | Model-agnostic attribution, fairness, uncertainty reports | No | **Yes** (synthetic classifier) | No (standalone first) | Wave 0 template |
| **M10** `skylar-module-rl-decision` | (`M08` tracking, `M09` explain opt) | Soft | Toy RL environments, checkpoints, policy evaluation (supplies `M17`) | No | **Yes** (grid-world toy) | No (standalone first) | Wave 0 template |
| **M11** `skylar-module-llm-benchmarking` | `E03` or compatible adapter, (`E08`, `M01` opt) | Contract (`E03`/OpenAI-like), Soft | Versioned public/synthetic prompt & model comparisons | No | **Yes** (fake deterministic model) | Soft (`E03` adapter for local Ollama) | Wave 0 template; `E03` adapter for live local runs |
| **M12** `skylar-module-software-engineering` | **D4 approval**, (`E03` opt LLM, `E11` opt docs, `E08/M14/M13` opt adapters) | Human approval (D4), Soft | Repo/AST/graph analysis + DevPilot 18 capabilities (read-only default) | **Yes** (repo creation blocked by D4) | **Yes** (static offline mode, zero LLM) | **Yes** (D4 + Wave 0 contract) | D4 approval, Wave 0 contract & evidence schema |
| **M13** `skylar-module-cloud-devops` | (`M14` opt compliance, Trivy opt) | Soft (`M14`), Security (no live cloud) | Static IaC/Dockerfile/CI analysis and advisory deployment plans | No | **Yes** (synthetic Terraform/CI/Dockerfile) | Soft (`M14` compliance mapping) | Wave 0 template; optional `M14` interface |
| **M14** `skylar-module-security-compliance` | **D3 approval** (SentinelMind), (`E09`, `E11` opt), `A7` (SentinelMind runtime) | Human approval (D3), Security, Integration (`A7` for SentinelMind) | Base SCA/SBOM/compliance static scans + mock-only SentinelMind (`sentinelmind/`) | **Yes** (D3 for SentinelMind boundary; `A7` for SentinelMind runtime) | **Yes** (synthetic SBOM + mock SentinelMind) | **Yes** (`A7` Phase 12 before SentinelMind runtime) | D3 approval; M14 base in Wave 3; `A7` Gate 12 before SentinelMind S2–S6 |
| **M15** `skylar-module-agent-security` | `E07` permission contract, (`E02`, `E09`, `M02` opt) | Contract (`E07` risk/approval rules), Security | Controlled mock prompt-injection and permission-bypass test suites | No | **Yes** (mock agent/tool harness) | Soft (`E07`/`E02` contracts for live suite) | Wave 0 contract + frozen `E07` permission spec |
| **M16** `skylar-module-video-intelligence` | (`M04`, `M08` opt), Heavy CPU/Cloud GPU | Soft, Runtime (OpenCV/GPU) | Frame sampling, event timelines on synthetic/local clips; heavy CPU | No | **Yes** (tiny synthetic clip, few frames) | No (standalone research; heavy slot if integrated) | Wave 0 heavy resource class rules + privacy guard |
| **M17** `skylar-module-recommendation-rl` | (`M10` RL, `M09` XAI, `E03` opt) | Soft (`M10`, `M09`, `E03`) | Conversational RL recommendation simulation on synthetic catalogs | No | **Yes** (bandit/synthetic catalog) | No (standalone research) | Wave 0 template; `M10` & `M09` if composed |

---

## 3. Critical Path & Parallelism Analysis

```mermaid
flowchart TB
  RA1["Roadmap A: A1 Lint Fix + A4 Docs + A9 Clean Check"] --> W0["Wave 0: Freeze Contract v1, Tokens, Registry & Templates"]
  W0 --> M12["M12: DevPilot MVP (Static Read-Only)"]
  W0 --> E03["E03: LLM + Shared Embed Contract"]
  W0 --> E08["E08: Eval Runner (Fake Mode)"]
  W0 --> E11["E11: Research Wrapper (if D1 approved)"]

  E03 --> E04["E04: Memory Split"]
  E03 --> E05["E05: RAG Split"]
  E03 --> E01["E01: Chat Extraction"]
  W0 --> E07p["E07/E09 Policy & Audit Ports"]
  E07p --> E07["E07: Tools & Approvals"]
  E03 --> E02["E02: Agent Orchestration"]
  E07 --> E02

  E04 --> M03["M03: Adaptive Memory (GraphRAG)"]
  E05 --> M03
  E02 --> E10p["E10: Storage Ports (after A8 Postgres)"]
  E07 --> E09h["E09: Non-Enforcement Helpers"]
  A7["Roadmap A: A7 Phase 12 Gate"] --> M14S["M14 SentinelMind S1-S6 (Mock-Only)"]
```

### Critical Path Findings

1. **Longest Integrated Platform Critical Path:**  
   `User Approvals (D1–D10)` -> `Roadmap A (A1, A4, A9)` -> `Wave 0 (Contract v1 + Registry/Token Spec)` -> `E03 (LLM + Embedding Interface)` -> `E04 & E05 (Memory/RAG Split)` & `E07 (Tool Gate Ports)` -> `E02 (Agent Orchestration)` -> `E10 (Storage Ports) & E09 (Helpers)` -> `Central Platform Full Integration (Stage E)`.
2. **Parallelizable Modules (Zero Runtime Cross-Blocking via Fakes):**  
   Once Wave 0 freezes Contract v1 and the repo template, `M12` (DevPilot MVP), `E03`, `E06`, `E08`, `E11` (if D1 approved), `M11`, `M02`, and `M15` can all be developed standalone in parallel (subject to **human/tool serialization**: one active coding owner per repo, and local laptop runs one heavy task at a time). Similarly in Wave 4, `M05`, `M06`, `M07`, `M08`, `M09`, `M10`, and `M16` have zero hard runtime blockers against each other.
3. **Strictly Sequential Dependencies:**
   - `A1` -> any existing-module extraction (`E01–E11`).
   - `E03` -> `E01`, `E04`, `E05`, `E02`, `M01`.
   - `E07` -> `E02` (agent orchestration cannot bypass the permission gate).
   - `E04` + `E05` -> `M03` (GraphRAG consumes canonical memory/document contracts).
   - `A8` (PostgreSQL parity) -> `E10` storage-port extraction.
   - `A7` (Phase 12 Gate) -> SentinelMind `S2–S6` runtime inside `M14`.
4. **Modules Kept in the Monolith Longer & High-Extraction-Risk Modules:**
   - **`E09` (Security) and `E10` (Data):** Highest coupling and regression risk (`main.py` middleware, `Database` class across 895 lines, 6 Alembic migrations). Keep authoritative enforcement and vault inside central `skylar` until Wave 3; extract only non-enforcement helpers (`E09`) and domain repository ports (`E10`).
   - **`E07` (Tools) and `E02` (Agents):** Medium-high extraction risk due to in-memory `ApprovalDesk`, `KillSwitch`, `DBAuditLog`, `RunTaint` lethal-trio enforcement, and `CoordinatorStore` checkout locks. Keep in monolith through Wave 1; extract in Wave 2 only behind explicit ports and parity tests.

---

## 4. Ownership & Overlap Prevention Controls

Every Part 3 ownership rule is locked into the roadmap:

| Boundary Domain | Authoritative Owner | Strict Non-Duplication Rule |
|---|---|---|
| **Evaluation & Benchmarks** | `E08` (SKYLAR regression suites) · `M02` (agent trace/reliability analytics) · `M11` (public/versioned LLM benchmarks) | `M02` and `M11` consume `E08` or shared schemas; `E08` never adds trace UI or public leaderboards. |
| **Memory & Retrieval** | `E04` (canonical memory records & scopes) · `E05` (documents, chunks, citations) · `M03` (derived graph/temporal indexes) · `M04` (multimodal embeddings/index) | `M03` reads via `E04`/`E05` contracts; `M04` never replaces `E05` page citations. |
| **Model Runtime vs Optimisation** | `E03` (runtime provider/router/embeddings) · `M01` (optimisation experiments & recommendations) | `M01` never serves production chat traffic; `E03` applies only explicitly approved policies. |
| **Web Fetch vs Static Analysis** | `E11` (web search/fetch/verify + egress guard) · `M12` (local repo/DevPilot) · `M13` (local IaC/CI) | `M12` and `M13` never build custom web crawlers; external docs/advisories route via `E11`/`M14` allow-lists. |
| **Security Enforcement vs Assessment vs Testing** | `E09` + Central Gateway (runtime auth, headers, kill switch, audit sink) · `M14` (SCA/SBOM/compliance + SentinelMind) · `M15` (controlled mock agent red-team) | `M14` and `M15` never run live attacks or weaken central gateway controls; `M12` DevPilot calls optional read-only adapters without replacing `E09`/`M14`/`M15`. |
| **Orchestration Layers** | `E02` (agent loop, `AGENTS.md`, task board, run budgets) · Central `skylar` Registry (module discovery, process start/stop, heavy slots, timeouts) | `E02` never manages module OS processes; modules never call the central registry control plane. |
| **RL Algorithms vs Recommendation** | `M10` (RL algorithms & toy environments) · `M17` (conversational recommendation catalogs & offline eval) | `M17` consumes `M10` algorithms without duplicating RL trainer infrastructure. |
