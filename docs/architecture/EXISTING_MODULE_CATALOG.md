# Existing module catalog (E01–E11)

Status: **extraction boundaries, partly implemented** (updated 2027-01-02). Most capabilities still live in the central monorepo. E03 has an independent repository (`modules/skylar-module-llm/`, contract v1.0.0, 6 capabilities, tests and docs). E11 now has an independent standalone repository (`modules/skylar-module-research/`, v0.1.0, contract v1.0.0, 5 capabilities, 21 tests, Stage C passed 2027-01-02); it is not yet wired to a central adapter or enabled in `config/modules.yaml`, so the central `/api/research` route and Research mode still use the in-monolith `packages/research`. E01–E02 and E04–E10 remain central code.

For every module: the central React UI stays in `skylar`; the module owns its domain API and logic. A module may ship a small demo page for standalone use.

## Summary

| ID | Module | Proposed repository | Extraction complexity | Independent execution now |
|---|---|---|---|---|
| E01 | Chat and Conversation Intelligence | `skylar-module-chat` | Medium | No; needs API + persistence split |
| E02 | AI Agent Orchestration and Routing | `skylar-module-agent-orchestration` | Medium–High | No; depends on tools, memory, LLM |
| E03 | Local LLM and Model Management | `skylar-module-llm` | Medium | Yes: independent repository `modules/skylar-module-llm/`, v0.1.0, with thin central health/stream adapter |
| E04 | Memory and Knowledge Intelligence | `skylar-module-memory` | Medium | No; tied to central DB routes |
| E05 | Document Intelligence and RAG | `skylar-module-rag` | Medium–High | No; shares memory package and DB |
| E06 | Voice Intelligence | `skylar-module-voice` | Low–Medium | Partly; voice package is separable |
| E07 | Tool Execution and Permission Management | `skylar-module-tools` | Medium–High | No; tied to API approvals and audit |
| E08 | AI Evaluation and Observability | `skylar-module-evaluation` | Low–Medium | Partly; scripts are separable |
| E09 | Security, Privacy and Audit Intelligence | `skylar-module-security` | High | No; cross-cutting middleware and policy |
| E10 | Data Management and Persistence | `skylar-module-data` | High | No; central DB layer |
| E11 | Web Research and Verification | `skylar-module-research` | Medium | Yes: independent repository `modules/skylar-module-research/`, v0.1.0, 5 capabilities, Stage C passed; central `/api/research` route and Research UI still use the monolith package; no central adapter yet |

---

## E01 — Chat and Conversation Intelligence

**Existing functionality**
- Streaming chat with local model, stop handling, saved partial answers.
- Conversation list, history, context window and older-turn summarisation.
- Memory and document citation snapshots attached to answers.

**Source files and packages**
- `backend/api/skylar_api/main.py` (chat, messages, conversations routes)
- `backend/api/skylar_api/context.py`
- `backend/api/skylar_api/models.py` (`ConversationRow`, `MessageRow`)
- `backend/api/skylar_api/db.py` (conversation/message queries)
- `frontend/src/components/ChatView.tsx`, `frontend/src/api/stream.ts`

**Extract**
- Chat service, conversation service, context builder, streaming contract and conversation data schema.
- A standalone API surface for chat, conversations and messages.

**Keep in central SKYLAR**
- Chat UI, token gate, rate limits, stop button wiring, request IDs, audit and security headers.
- Composition of memory, documents and model calls through module contracts.

**Independent execution requirements**
- Local SQLite store behind a repository interface; fake provider mode; own `.env.example`; `uv run` start command.

**Dependencies**
- E03 model runtime; optional E04 memory; optional E05 documents; E02 for tool-assisted chat.

**Data ownership**
- Conversations, messages, summaries, stopped flags and citation/memory snapshots.

**API contract**
- `POST /v1/capabilities/chat.stream`, `POST /v1/capabilities/chat.complete`, conversation/message management endpoints; long streams use chunked HTTP/SSE within the contract, not a forced synchronous call.

**Security boundaries**
- No direct user token storage; central platform passes authorised requests only. Untrusted content must stay fenced. Stop must persist only generated text.

**Tests required**
- Streaming, disconnect/stop, context trimming, summary, persistence, malformed input, auth boundary, standalone run.

**Can it separate without behaviour change?**
- Not yet. `main.py` combines routes, DB and services. Requires route extraction and a repository adapter around `Database`.

**Remaining work**
- Create API/service boundary, move models/queries, add adapter for central DB, add standalone server and contract tests.

---

## E02 — AI Agent Orchestration and Routing

**Existing functionality**
- Agent definitions in `AGENTS.md`, skills, agent registry and validation.
- Single-agent loop, tool calls, step and token budgets, approval wait.
- Coordinator with rule-first/model-second routing, task board, checkout lock, delegation depth and run records.

**Source files and packages**
- `backend/packages/agents/skylar_agents/` (`loop`, `coordinator`, `registry`, `runner`, `tasks`, `skills`, `spec`, `budgets`, `runs`, `taint`)
- `backend/agents/*/AGENTS.md`
- `backend/skills/`
- API task/run/coordinator routes in `backend/api/skylar_api/main.py`
- `frontend/src/components/AgentBoard.tsx`

**Extract**
- Agent registry, loop, coordinator, task board rules, run records, skills loader and budgets.

**Keep in central SKYLAR**
- Agent board UI, final request authentication, process lifecycle, central policy and audit sink.
- Module-level scheduling across repositories.

**Independent execution requirements**
- Fake LLM and fake tools; in-memory or SQLite run/task store; standalone demo with a sample agent.

**Dependencies**
- E03 model runtime; E07 tool gate and approval records; E04 optional memory; E09 policy/audit.

**Data ownership**
- Task rows, run records, agent definitions and skill packs.

**API contract**
- `POST /v1/capabilities/agent.run`, `POST /v1/capabilities/coordinator.handle`, task lookup/finish, run status, run cancellation.

**Security boundaries**
- The agent loop must never bypass the tool permission gate. Origin (typed vs voice) and lethal-trio taint checks stay enforced. No direct vault access.

**Tests required**
- Loop, registry validation, coordinator routing, task locks, delegation depth, budget stops, approval denial/expiry, prompt-injection and taint cases.

**Can it separate without behaviour change?**
- Not yet. It uses `CoordinatorStore` backed by the central DB and central tool objects. Needs explicit store and tool-gate ports.

**Remaining work**
- Define store port and tool-gate port; move API routes; add standalone fake runtime; keep central coordinator adapter.

---

## E03 — Local LLM and Model Management

**Existing functionality**
- Ollama provider, cloud fallback provider, router with timeout, retry, fallback and monthly budget.
- Model catalogue and selection endpoints.
- Embedding adapters currently live under `memory/embed.py` (`OllamaEmbedder`, `HashingEmbedder`).

**Source files and packages**
- `backend/packages/llm/llm/` (`providers`, `router`, `cloud`, `types`)
- `backend/scripts/ollama_client.py`
- Model routes in `backend/api/skylar_api/main.py`
- `frontend/src/components/ModelSelector.tsx`

**Extract**
- Provider interfaces, router, model selection logic, model catalogue and shared embedding runtime adapters.

**Keep in central SKYLAR**
- Settings UI, secret storage for any cloud key, central policy for cloud mode and budget approval.

**Independent execution requirements**
- Fake provider by default for tests; optional live Ollama; own config names; no central env file.

**Dependencies**
- None for core. Optional network to Ollama or a configured cloud provider.

**Data ownership**
- Model routing preferences and usage/budget counters. Provider secrets stay in central secret storage.

**API contract**
- `POST /v1/capabilities/llm.complete`, `POST /v1/capabilities/llm.route`, `GET` capability for model catalogue; streaming option.

**Security boundaries**
- Local-only is the default. Cloud calls require explicit central permission and budget. Keys never appear in logs or module responses.

**Tests required**
- Timeouts, first-token vs chunk timeout, retry, fallback, budget exhaustion, selection, fake provider, redaction.

**Can it separate without behaviour change?**
- Mostly for `llm` package. Embedding adapters need a small move or wrapper to make E03 the shared model runtime.

**Remaining work**
- Move embedding adapters behind E03, add HTTP wrapper, define budget/usage callback, package and publish.

---

## E04 — Memory and Knowledge Intelligence

**Existing functionality**
- Scoped memory (`user`, `shared`, `agent:<id>`, `task:<id>`), proposed/active/archived states.
- Semantic recall with hybrid BM25 + dense cosine ranking and RRF.
- Memory review, edit, forget, export and prompt-block budget.
- Memory tools for agent use.

**Source files and packages**
- `backend/packages/memory/memory/` (`service`, `embed`, `retrieval`, `writes`, `types`; `documents` is E05)
- Memory routes in `backend/api/skylar_api/main.py`
- `backend/api/skylar_api/db.py` (memory queries)
- `frontend/src/components/MemoryView.tsx`

**Extract**
- Memory service, scopes, ranking, review queue, expiry and prompt-block builder.

**Keep in central SKYLAR**
- Memory view UI, user approval/review UI, central audit.

**Independent execution requirements**
- Own SQLite store; hashing/offline embedder; sample memory dataset; standalone API.

**Dependencies**
- E03 for embedding runtime; E10 optional for managed persistence; E09 audit adapter.

**Data ownership**
- Memory rows, embeddings, scope records, review status and supersession links.

**API contract**
- Search, remember, list, edit, forget, review, export capabilities; structured result with scores and scope.

**Security boundaries**
- Scope checks at service boundary. `shared` writes stay proposals. No raw embeddings in API responses. Untrusted flag preserved.

**Tests required**
- Scope parsing, review flow, retrieval quality, hybrid ranking, prompt budget, edit re-embedding, delete, auth.

**Can it separate without behaviour change?**
- Not yet. Shares `memory` package and DB with E05. Needs package split and repository port.

**Remaining work**
- Split memory and document code; create DB adapter; extract routes; add standalone embedder configuration.

---

## E05 — Document Intelligence and RAG

**Existing functionality**
- Upload PDF/DOCX, text extraction, chunk storage, embeddings, ranked passage retrieval and citation snapshots.
- Document list and delete.

**Source files and packages**
- `backend/packages/memory/memory/documents.py`
- Chunking and retrieval helpers in `memory/retrieval.py` and `memory/embed.py`
- Document routes in `backend/api/skylar_api/main.py`
- `DocumentRow`, `ChunkRow` in `backend/api/skylar_api/models.py`
- `frontend/src/components/KnowledgeView.tsx`

**Extract**
- Ingestion, parsing, chunking, chunk indexing, retrieval and citation builder.

**Keep in central SKYLAR**
- Upload UI, file-size middleware and user-facing citation display.

**Independent execution requirements**
- Own SQLite store; synthetic sample PDFs/DOCX; CPU hashing embedder mode; no bundled documents.

**Dependencies**
- E03 embedding runtime; E10 optional persistence. Optional E04 only if a shared retrieval helper is agreed.

**Data ownership**
- Documents, extracted chunks, chunk embeddings and citation metadata.

**API contract**
- Ingest, list, delete, search/retrieve, citation-backed answer capability.

**Security boundaries**
- Uploaded files are untrusted data. Size and type limits enforced. No original file bytes retained unless explicitly supported later. Path traversal and unsafe parsers blocked.

**Tests required**
- PDF/DOCX extraction, chunking, ranking, citation page mapping, delete cascade, oversize/bad file, standalone run.

**Can it separate without behaviour change?**
- Not yet. It is inside the same `memory` package and DB. The retrieval helpers must be shared by contract or separated.

**Remaining work**
- Split `documents.py`; define parser and embedder ports; extraction routes; standalone store; citation contract tests.

---

## E06 — Voice Intelligence

**Existing functionality**
- Speech-to-text with faster-whisper; text-to-speech with Piper; resident Piper worker.
- Speech API routes and browser voice controls.

**Source files and packages**
- `backend/packages/voice/voice/` (`engines`, `whisper`, `piper`, `piper_worker`, `types`)
- Voice routes in `backend/api/skylar_api/main.py`
- `frontend/src/api/speech.ts`, `VoiceControls.tsx`, `ChatVoice.test.tsx`

**Extract**
- `SpeechToText` and `TextToSpeech` interfaces, engines, worker lifecycle and audio clip types.

**Keep in central SKYLAR**
- Microphone permission UI, playback controls, kill-switch integration and route auth.

**Independent execution requirements**
- Fake engines for CPU-light testing; optional local models; sample WAV; own worker process management.

**Dependencies**
- None for the interface. Optional local Whisper/Piper model files, kept outside Git.

**Data ownership**
- Voice model paths, transient audio clips and voice settings. No long-term audio history by default.

**API contract**
- Transcribe, synthesize and engine-status capabilities; audio bytes follow the declared media format.

**Security boundaries**
- Audio is untrusted input. Temporary files are private and deleted. GPL/Piper boundary stays as ADR-013/014: invoke as separate process and document licence duties.

**Tests required**
- Fake engine interface, engine selection, worker shutdown, timeout, corrupt audio, auth and telemetry-free logs.

**Can it separate without behaviour change?**
- Partly. The package is already well isolated behind protocols. API routes and config still live in central code.

**Remaining work**
- Add standalone FastAPI wrapper, own config, demo with fake engines, packaging and licence notices.

---

## E07 — Tool Execution and Permission Management

**Existing functionality**
- Tool registry, built-in tools, workspace confinement, command allow-list.
- Permission gate with risk levels, approvals, expiry and single use.
- Audit events for suggested, approved, denied, attempted, completed and failed calls.
- API approval endpoints and Activity view.

**Source files and packages**
- `backend/packages/tools/tools/` (`registry`, `permissions`, `builtin`, `workspace`, `audit`, `types`)
- Approval/audit routes in `backend/api/skylar_api/main.py`
- `frontend/src/components/ApprovalPanel.tsx`, `ActivityView.tsx`

**Extract**
- Tool registry, risk model, permission gate, approval state machine and workspace-confined execution.

**Keep in central SKYLAR**
- Approval UI, audit viewer, user identity and central policy configuration.

**Independent execution requirements**
- Local allow-list and workspace; fake tool set; no access to central workspace unless explicitly configured.

**Dependencies**
- E09 policy/audit adapter. Optional E11 for `open_url` fetcher through E11 contract.

**Data ownership**
- Tool definitions, pending approvals and execution records; final audit copy is sent to E09/central.

**API contract**
- List tools, request execution, approval decision, approval status, cancellation.

**Security boundaries**
- Never bypass risk checks. Voice-origin writes need on-screen confirmation. No raw shell; allowed program names only. Approval is bound to arguments and single use.

**Tests required**
- Permission matrix, expiry, replay, command allow-list, path confinement, workspace escape, audit order, unknown tool.

**Can it separate without behaviour change?**
- Not yet. Tool gate is created in the API composition root and shares central audit and DB.

**Remaining work**
- Define approval/audit ports; extract API routes; standalone store; keep central gate adapter for other modules.

---

## E08 — AI Evaluation and Observability

**Existing functionality**
- Scripts for agent, memory, retrieval, model comparison, prompt curve, token benchmark, voice benchmark and long-prompt checks.
- Run telemetry fields (`steps`, `turns`, tokens, cost, TTFT, tools, errors).
- `tasks.py` check/security commands.

**Source files and packages**
- `backend/scripts/eval_agents.py`, `eval_memory.py`, `eval_retrieval.py`, `model_compare.py`, `prompt_curve.py`, `token_bench.py`, `voice_benchmark.py`, `long_prompt_check.py`, `bench.py`, `agent_loop_eval.py`
- `backend/scripts/eval/`
- `backend/tests/test_eval_*.py`, `test_prompt_curve.py`, `test_token_bench.py`
- Run telemetry in `skylar_agents/runs.py` and `RunRow`

**Extract**
- Benchmark runner, SKYLAR evaluation datasets and result reports. Observability data models can be exported as a library contract.

**Keep in central SKYLAR**
- Product UI for activity, run history and status. CI calls E08 for evaluation. Platform health and module monitoring stay central.

**Independent execution requirements**
- Synthetic/small fixtures; CPU lightweight mode; JSON/Markdown result output; no model download required.

**Dependencies**
- Optional E03, E04, E05, E06, E02 under test. Not a runtime dependency of the central chat path.

**Data ownership**
- Eval fixtures, run outputs, benchmark reports and comparison artifacts.

**API contract**
- `POST /v1/capabilities/evaluation.run`, `GET /v1/status/{task_id}`, benchmark report retrieval.

**Security boundaries**
- Fixtures are public or synthetic. Never include private chats, secrets or real user documents in evaluation datasets. API keys are never written to reports.

**Tests required**
- Deterministic fake evaluation, metric calculation, report schema, regression threshold behaviour, no-network run.

**Can it separate without behaviour change?**
- Partly. Scripts are independent but import packages in the monorepo. Tests reference scripts. (The two scripts' lint/format failures were fixed and they are tracked since `8b8920c`; `tasks.py check` passes.)

**Remaining work**
- Package the runner, create a small HTTP/CLI contract, publish fixtures separately from private data.

---

## E09 — Security, Privacy and Audit Intelligence

**Existing functionality**
- Token auth and constant-time compare; device-token hashing; body size and rate limits; security headers; kill switch; remote bind rules; untrusted text wrapper; audit rows; backup/restore and export/delete endpoints.

**Source files and packages**
- `backend/api/skylar_api/headers.py`, `limits.py`, `devices.py`, `runs.py`, `approvals.py`
- `backend/api/skylar_api/main.py` (auth, kill switch, bind checks)
- `backend/packages/core/core/untrusted.py`, `logging.py`, `config.py` (bind/token policy)
- `backend/packages/tools/tools/audit.py`, `permissions.py`
- `backend/scripts/backup.py`, `gitleaks.sh`

**Extract**
- Security policy definitions, audit sink/schema, secret redaction, untrusted-text wrapping, backup manifest/encryption helpers and audit query service.

**Keep in central SKYLAR**
- Gateway middleware, auth dependency, kill-switch switch, bind/TLS configuration and user approval prompts. These guard the whole platform and must not be moved behind an optional module.

**Independent execution requirements**
- Local SQLite/JSONL audit store; policy evaluation CLI/API; backup verify demo on synthetic data.

**Dependencies**
- None for policy core. Central platform consumes E09.

**Data ownership**
- Audit events, policy documents, security configuration metadata and backup manifests. Core chat/memory rows belong to their domain modules.

**API contract**
- Policy check, audit append/query, backup verify/restore metadata, data classification lookup. Central gateway keeps its own enforcement point.

**Security boundaries**
- This module is a security boundary owner. It must be local-only, fail closed, never log secrets and never expose raw tokens. Do not duplicate M14 vulnerability scanning or M15 red-team testing here.

**Tests required**
- Token timing-safe check, redaction, header presence, rate limit, bind rules, kill switch, audit immutability/order, backup verify, untrusted wrapper.

**Can it separate without behaviour change?**
- No. Security code is deliberately woven into the request path. Extraction must be staged; central enforcement must remain authoritative.

**Remaining work**
- Define policy/audit interfaces first; move non-middleware helpers; keep a thin central enforcement layer; add standalone policy CLI.

---

## E10 — Data Management and Persistence

**Existing functionality**
- SQLAlchemy async engine for SQLite and PostgreSQL.
- Unified row models for conversations, messages, memories, documents, chunks, tasks, runs, devices, settings and audit.
- Alembic migrations, backup/restore, export and delete-all.

**Source files and packages**
- `backend/api/skylar_api/db.py`
- `backend/api/skylar_api/models.py`
- `backend/api/migrations/`
- `backend/scripts/backup.py`
- Export/delete routes in `backend/api/skylar_api/main.py`
- `backend/tests/test_migrations.py`, `test_data_export.py`, `test_backup.py`

**Extract**
- Persistence abstraction, migration tooling, backup manifest/verification and managed database adapter.

**Keep in central SKYLAR**
- Central vault ownership and user data export/delete authorization. Each domain module owns its domain rows and schemas even when E10 stores them.

**Independent execution requirements**
- A library/service that can run against SQLite with no central app. It must not be required for other modules to run standalone.

**Dependencies**
- None for core. SQLite by default; PostgreSQL optional through `DATABASE_URL`.

**Data ownership**
- Database engine, migration state, backup manifests and storage configuration. It does **not** own the meaning of conversation, memory, document or task rows; those belong to E01–E05, E02 and E07.

**API contract**
- Managed storage operations by domain namespace, migration status, export/import, backup verify. Avoid exposing arbitrary SQL.

**Security boundaries**
- The central vault is not opened to arbitrary modules. Module access is scoped through adapters or domain APIs. Backup passphrases and database paths stay private.

**Tests required**
- Migration/model parity, SQLite/PostgreSQL adapter parity where available, export/delete confirmation, backup verify and wrong passphrase, namespace isolation.

**Can it separate without behaviour change?**
- No. `Database` is a large central class used directly by the API and services. It needs a repository interface and per-domain adapters first.

**Remaining work**
- Split `db.py` by domain; define storage ports; separate E10 managed persistence from domain-owned schemas; add adapter tests.

---

## E11 — Web Research and Verification (proposed split from E05)

**Why this is a separate module**
The Part 1 audit found a complete `research` package with search providers, bounded page fetch, research pipeline, claim verification and a cache. It is separate from PDF/DOCX ingestion and is not owned by E01–E10. Folding it into E05 would mix web acquisition and document RAG. D1 approved E11 on 18 December 2026, and the central `/api/research` route and Research mode in Chat were wired the same day. The independent repository `skylar-module-research` now exists (v0.1.0, contract v1.0.0, 5 capabilities, 21 tests, Stage C passed 2027-01-02) and is registered as a Git submodule. It is standalone: no central adapter is wired and it is not enabled in `config/modules.yaml`.

**Existing functionality**
- SearXNG default search and DuckDuckGo fallback.
- Bounded page fetch with private-address blocking and `UntrustedText`.
- Research pipeline with numbered sources and claim verification.
- SQLite research cache.

**Source files and packages**
- `backend/packages/research/research/` (`search`, `fetch`, `pipeline`, `verify`, `cache`)
- `backend/tests/test_research*.py`, `test_fetch.py`, `test_search.py`, `test_searxng_script.py`
- `backend/scripts/searxng.py`
- `backend/api/skylar_api/main.py` imports `PageFetcher` for the `open_url` tool and wires `ResearchPipeline`, SQLite cache, `/api/research` and the page's Research mode.
- `frontend/src/components/ChatView.tsx` (Research mode) and research API/model types.

**Extract**
- Search providers, URL safety rules, fetcher, pipeline, claim verifier and cache.

**Keep in central SKYLAR**
- The central Research UI, user query limits and final source display implemented on 18 December 2026; the `open_url` tool stays in E07 and calls E11 via contract.

**Independent execution requirements**
- Fake search provider and fixture pages; optional local SearXNG; no live network needed for tests.

**Dependencies**
- E03 optional for answer synthesis; E09 for egress policy; E07 for tool integration.

**Data ownership**
- Research cache entries, fetched page metadata and source snapshots (short-lived). Cache keyed to query and URL.

**API contract**
- Module capabilities: `research.search`, `research.fetch`, `research.verify`, `research.run` and `research.clear` through contract v1 `/v1/execute`. Long research runs are async; `research.clear` is idempotent.

**Security boundaries**
- Egress default-deny allow-list; block loopback, private and link-local addresses unless explicitly allowed; size/time/redirect limits; fetched text is always untrusted.

**Tests required**
- Blocked-host matrix, redirect limit, size limit, untrusted wrapping, fallback provider, citation verification, cache expiry, standalone run.

**Can it separate without behaviour change?**
- Yes for the standalone module boundary. The repository now holds the standalone service, contract tests, fake provider, fetch guards, verification and cache. The central app still imports `PageFetcher` and uses its own `/api/research` route and Research UI until a thin adapter is added.

**Remaining work**
- Add a thin central adapter and a default-off `research` record in `config/modules.yaml`; route `/api/research` to the module behind the flag with monolith fallback. Agree the E09 egress policy interface (P7-B07), add scoped tokens and audit, optional E03 synthesis, live provider checks and Phase 10 ecosystem wiring.

---

## Extraction priority

1. E03, E06, E08, E11 are the cleanest package boundaries and can be split first.
2. E01, E04, E05, E02 need store ports and route extraction.
3. E07 needs approval/audit ports.
4. E09 and E10 are cross-cutting and must be staged carefully with central enforcement kept in place.
