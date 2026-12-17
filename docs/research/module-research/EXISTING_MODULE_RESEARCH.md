# Existing module research profiles (E01–E11)

Status: **research only**. These capabilities exist today inside the central SKYLAR monorepo. Independent repositories are proposed, not created. Each profile uses the 21 fields defined in [README.md](README.md). Estimates are rough focus-days (2–3 hours each), not ledger status. Access date for research: 2026-12-16.

---

## E01 — `skylar-module-chat`

1. **Module ID and exact repository:** E01 — `skylar-module-chat`.
2. **Status:** Existing capability in the monorepo; independent repository proposed, not created.
3. **Purpose and scope:** Chat with conversations, history, context assembly and streamed answers. Owns conversation domain logic. Central React UI and auth stay in SKYLAR.
4. **Features:** Streaming and non-streaming chat; stop handling with partial answer saved; conversation list/history/delete; context-window trimming and older-turn summary; memory/document citation snapshots.
5. **Internal components:** Conversation service, message store, context builder, streaming adapter, summary generator, citation-snapshot builder.
6. **Recommended architecture:** Standalone FastAPI service with a repository port over local SQLite; fake model by default for tests; optional E03 adapter; SSE/chunked streaming. Existing central routes remain until a feature-flagged adapter passes parity tests.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, SQLAlchemy/aiosqlite, `uv`, pytest. No new chat framework.
8. **Suitable open-source references:** Existing SKYLAR chat code; OpenJarvis local-first/context-budget patterns (study); Hindsight memory-bank isolation only as a future optional integration study.
9. **Reusable tools and libraries:** Existing FastAPI/Pydantic/SQLAlchemy code and SSE handling; pytest; standard library. Avoid a heavy agent/chat framework.
10. **Dependencies:** Required E03 for model calls (fake provider in standalone tests). Optional E04 memory, E05 documents, E02 agents, E09 audit/policy.
11. **Data ownership:** Conversations, messages, summaries, stopped flags, citation/memory snapshots. Not memory rows, document chunks or model budget.
12. **API contract requirements:** Capabilities for `chat.stream` (SSE event schema: started/delta/done/error/stopped), `chat.complete`, conversation create/list/get/delete, message list. Async/stream modes; stop via cancellation; idempotency where side effects occur.
13. **Security boundaries:** No user token storage; central auth only; untrusted memory/document text stays fenced and labelled; stop saves only generated text; no vault/DB access by other modules; request limits and audit via central adapter.
14. **Testing strategy:** Streaming, disconnect/stop, context trimming, summary, persistence, citation snapshots, malformed input, auth boundary, prompt-injection fixtures, contract tests, standalone clean clone.
15. **CPU-only demonstration strategy:** Bundled sample conversations and deterministic fake provider; no Ollama/model download needed.
16. **Optional GPU/cloud strategy:** Optional live local model through E03/Ollama; cloud model only if E03 policy explicitly permits. No GPU required.
17. **Estimated development complexity:** Medium.
18. **Estimated development time:** 10–15 focus-days (~2–3 weeks at 5–6 sessions/week).
19. **Major risks:** Routes/DB/services are coupled in `main.py`; streaming parity regression; duplicate message state during transition; data migration mistakes.
20. **Acceptance criteria:** Clean standalone install/start; SSE and non-streaming chat work with fake E03; stop persists only generated text; history/context/summary tests pass; citations stay fenced; contract tests pass; no central imports or vault access.
21. **Integration readiness criteria:** Stage C checklist passed; E03 contract pinned; central adapter parity tests pass for stream/stop/history; export/delete hooks reviewed; feature flag rollback tested.

---

## E02 — `skylar-module-agent-orchestration`

1. **Module ID and exact repository:** E02 — `skylar-module-agent-orchestration`.
2. **Status:** Existing capability in the monorepo; independent repository proposed, not created.
3. **Purpose and scope:** Agent definitions, single-agent loop, coordinator routing, task board and run lifecycle. Owns agent-level orchestration, not module process orchestration.
4. **Features:** Agent registry/spec validation, `AGENTS.md`/skills loading, tool-call loop, step/token/time budgets, approval wait/resume, rule-first/model-second coordinator, task checkout lock, delegation depth, run records, cancellation, taint/lethal-trio checks.
5. **Internal components:** Registry/spec loader, loop, coordinator, task board, run store, budget guard, skill loader, trace emitter, store ports for tasks/runs/checkpoints.
6. **Recommended architecture:** Standalone Python service with SQLite/in-memory store; fake model and fake tool gate for tests; idempotent tool calls; checkpoints around side effects; optional E03/E07 adapters. Deterministic spine with bounded autonomy; single-agent default.
7. **Recommended technology stack:** Existing Python 3.12 `skylar_agents` code split into package, FastAPI wrapper, Pydantic, SQLAlchemy/SQLite or file store, pytest. Optional OTel-compatible JSON spans. No heavy agent framework.
8. **Suitable open-source references:** Paperclip (task checkout/budgets/governance), LangGraph (checkpoint interfaces/interrupts), CrewAI (deterministic Flow spine), OpenAI Agents SDK (agents-as-tools vs handoffs, guardrails), OpenJarvis (local-first primitives), Freefall (safety gate/graduated autonomy). AutoGen is archived; reject as dependency.
9. **Reusable tools and libraries:** Existing SKYLAR loop/coordinator/registry code, pytest, Pydantic, SQLite. Keep framework-specific code out unless measured need appears.
10. **Dependencies:** Required E03 and E07. Optional E04, E01, E09 audit, E08 evaluation. Never requires central registry or another module's source.
11. **Data ownership:** Agent definitions, skills, tasks, run records, checkpoints, delegation/budget counters. Not tool approval enforcement, final audit sink or module registry.
12. **API contract requirements:** `agent.run`, `coordinator.handle`, task create/lookup/finish, run status, cancel; async default for long runs; idempotency key for side effects; trace ID; capability risk metadata.
13. **Security boundaries:** Cannot bypass E07 gate; approvals checked atomically outside model context; lethal-trio/taint rule enforced; no raw shell; no central vault/master token; no process start/stop of other modules; untrusted content kept fenced.
14. **Testing strategy:** Loop/registry/coordinator tests; checkout locks; delegation depth; budget stops; approval denial/expiry/replay/argument mismatch; checkpoint replay does not repeat side effect; prompt-injection/taint cases; cancel; fake runtime; contract tests.
15. **CPU-only demonstration strategy:** Fake model + fake tools, sample agent and skill, in-memory/SQLite store; demo runs a bounded task without network/model.
16. **Optional GPU/cloud strategy:** Live local model via E03 only; cloud model only with central permission. No GPU.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 15–22 focus-days (~3–4 weeks).
19. **Major risks:** Hidden coupling to central DB/tool objects; duplicate orchestration with central registry; non-idempotent replay; over-complex multi-agent scope; stale tool approvals.
20. **Acceptance criteria:** Standalone fake run succeeds; all listed tests pass; E03/E07 interactions use explicit ports; checkpoint resume safe; no module lifecycle management; contract and standalone checks pass.
21. **Integration readiness criteria:** Store/tool-gate ports stable; E07 contract tests pass; trace schema shared with M02; central adapter passes parity, cancellation and failure-isolation tests; permissions/audit verified.

---

## E03 — `skylar-module-llm`

1. **Module ID and exact repository:** E03 — `skylar-module-llm`.
2. **Status:** Existing capability in the monorepo; independent repository proposed, not created.
3. **Purpose and scope:** Model provider adapters, routing, fallback, budget/timeout control, model catalogue and shared embedding runtime. Does not own M01 experiments or M11 public benchmarks.
4. **Features:** Ollama provider, cloud fallback (disabled by default), timeouts/retries/fallback, monthly budget checks, model list/selection, streaming and complete calls, embedding adapters.
5. **Internal components:** Provider protocol implementations, router, budget/usage tracker, model catalogue, timeout/retry layer, fake provider, embedding adapters.
6. **Recommended architecture:** Standalone FastAPI wrapper around existing provider/router code; fake provider default; optional local Ollama; no central secret store dependency. Embedding adapters move behind E03 contract in a later step.
7. **Recommended technology stack:** Existing Python 3.12 `llm` package, FastAPI/Pydantic, httpx, `uv`, pytest. No new orchestration library.
8. **Suitable open-source references:** OpenJarvis engine/model selection and local-first design; SKYLAR existing provider/router code.
9. **Reusable tools and libraries:** Existing `llm` package and fake provider; httpx; pytest. Avoid vendor SDKs as hard dependencies unless isolated in an adapter.
10. **Dependencies:** None required for core/fake mode. Optional local Ollama; optional configured cloud provider through explicit policy. M01/E08/M11 may call E03.
11. **Data ownership:** Provider catalogue, routing preferences, usage/budget counters and model metadata. Provider secrets stay in central secret storage, never in the module repo.
12. **API contract requirements:** Capabilities `llm.complete`, `llm.route`, `llm.embed`, model catalogue/list; streaming option with declared event schema; async for long calls; usage fields (tokens/cost/latency) and structured errors.
13. **Security boundaries:** Local-only default; cloud requires explicit central permission and budget; API keys never logged/returned; no prompt/response retention by default; untrusted text preserved; default-deny egress except configured provider endpoints.
14. **Testing strategy:** Timeouts (first token/chunk/total), retries/fallback, budget exhaustion, model selection, fake provider, embedding shape, redaction, streaming, contract tests, standalone run.
15. **CPU-only demonstration strategy:** Fake provider for tests/demo; optional tiny local Ollama model; recorded fixture responses.
16. **Optional GPU/cloud strategy:** Optional Ollama/model on CPU; GPU not required. Cloud model only with explicit user opt-in and budget; no private-data cloud default.
17. **Estimated development complexity:** Medium.
18. **Estimated development time:** 7–10 focus-days (~1.5–2 weeks).
19. **Major risks:** Embedding adapters currently under memory package; streaming parity; budget state inconsistent across modules; accidental key leakage; provider API drift.
20. **Acceptance criteria:** Fake complete/stream/embed pass; timeout/retry/fallback/budget tests pass; no key in logs/errors; catalogue correct; cost/token usage returned; standalone and contract checks pass; central routes remain working through adapter.
21. **Integration readiness criteria:** E03 contract pinned; embedding adapter contract agreed with E04/E05/M04; central budget/permission wiring tested; audit events for external calls; cloud disabled by default in integration test.

---

## E04 — `skylar-module-memory`

1. **Module ID and exact repository:** E04 — `skylar-module-memory`.
2. **Status:** Existing capability in the monorepo; independent repository proposed, not created.
3. **Purpose and scope:** Long-term scoped memory, review, recall and supersession. Canonical memory owner. Not a graph store or document chunk store.
4. **Features:** Scopes (`user`, `shared`, `agent:<id>`, `task:<id>`), proposed/active/archived states, semantic recall with BM25+dense+RRF, memory review/edit/forget/export, prompt-block budget, agent memory tools.
5. **Internal components:** Memory service, scope policy, write/review workflow, embedding adapter port, retrieval/ranking (BM25 + dense + RRF), repository/store port, prompt-block builder.
6. **Recommended architecture:** Standalone FastAPI service with local SQLite; hashing/offline embedder default; optional E03 embedder; service-boundary scope checks; no direct central DB. Split from `memory.documents` before extraction.
7. **Recommended technology stack:** Existing Python 3.12 `memory` package, FastAPI, Pydantic, SQLAlchemy/aiosqlite, `uv`, pytest. Standard library math/numpy if already used; no graph dependency.
8. **Suitable open-source references:** Existing SKYLAR memory code; Hindsight (memory-bank isolation, write-time enrichment); Graphiti (temporal provenance pattern, via M03 not E04); Mem0 (study only; OSS graph limits).
9. **Reusable tools and libraries:** Existing memory service/retrieval/write code, pytest, SQLite. Do not add a vector DB service yet.
10. **Dependencies:** E03 embedding adapter for real embeddings (hashing demo fallback). Optional E10 persistence adapter, E09 audit, M03 graph index.
11. **Data ownership:** Memory rows, embeddings, scopes, review status, supersession links, memory provenance/timestamps. Not graph indexes or document chunks.
12. **API contract requirements:** Capabilities `memory.search`, `memory.remember`, `memory.list`, `memory.edit`, `memory.forget`, `memory.review`, `memory.export`; structured results with scores/scope/source/timestamps; async for export/large lists.
13. **Security boundaries:** Scope check at service boundary; `shared` writes remain proposals; no raw embeddings in responses; untrusted flag preserved; no central DB/vault; no memory tool bypass of scope; deletion/export enforced.
14. **Testing strategy:** Scope parsing/access matrix, review flow, hybrid ranking, prompt budget, edit re-embedding, supersession, forget/delete, export, malformed input, auth, standalone/contract tests.
15. **CPU-only demonstration strategy:** Hashing embedder + bundled synthetic memory notes; BM25+dense search works offline.
16. **Optional GPU/cloud strategy:** Optional local E03 embedding model; GPU not needed. No cloud embedding/private data export by default.
17. **Estimated development complexity:** Medium.
18. **Estimated development time:** 10–14 focus-days (~2–2.5 weeks).
19. **Major risks:** Shared `memory` package/DB with E05; scope leakage; retrieval quality regression; migration from central DB; graph/index duplication with M03.
20. **Acceptance criteria:** Standalone scope/review/recall/delete/export pass; shared writes stay proposals; no raw embeddings in responses; contract tests pass; no central imports/DB; clean clone demo works.
21. **Integration readiness criteria:** Store port/migration tested against central data; E03 embed contract pinned; M03 adapter reads only scoped records; central memory UI adapter parity; audit/export/delete hooks pass.

---

## E05 — `skylar-module-rag`

1. **Module ID and exact repository:** E05 — `skylar-module-rag`.
2. **Status:** Existing capability in the monorepo; independent repository proposed, not created.
3. **Purpose and scope:** Document ingestion, parsing, chunking, retrieval and citation-backed answers. Owns document/chunk/citation data. Not web research or memory scopes.
4. **Features:** PDF/DOCX upload and text extraction, chunk storage, embeddings, ranked retrieval, citation snapshots (file/page), list/delete documents, citation-backed answer capability.
5. **Internal components:** Upload/validation, parser adapters (PDF/DOCX), chunker, embedder port, chunk repository, retrieval/ranking, citation builder, deletion cascade.
6. **Recommended architecture:** Standalone FastAPI service with local SQLite, extract `documents.py` from shared `memory` package; parser and embedder ports; synthetic fixtures; optional E03 embedder. E05 keeps citation records even when M04 adds multimodal indexes.
7. **Recommended technology stack:** Python 3.12, FastAPI, Pydantic, SQLAlchemy/aiosqlite, existing document parser libraries, `uv`, pytest. No vector DB service or RAG framework in first version.
8. **Suitable open-source references:** Existing SKYLAR `memory.documents`; Haystack (components/pipelines pattern, study); Graphiti/LightRAG (graph patterns for M03, not E05 dependencies); Hindsight (write-time enrichment study).
9. **Reusable tools and libraries:** Existing PDF/DOCX parsing, chunking and embedding code; pytest; SQLite.
10. **Dependencies:** E03 embedding runtime (optional hashing demo mode). Optional E04 shared retrieval helper only through contract, E10 persistence, M04 multimodal index.
11. **Data ownership:** Documents, extracted text/chunks, page metadata, chunk embeddings, citation records. Not memory rows, web cache or graph edges.
12. **API contract requirements:** Capabilities `document.ingest`, `document.list`, `document.delete`, `document.retrieve`, `document.answer` with citations; async for ingestion; content-type/size limits; citation fields document_id/page/chunk_id/score.
13. **Security boundaries:** Uploaded files are untrusted data; type/size limits; no path traversal; unsafe/oversized parsers bounded; no original bytes retained unless explicitly supported; no central DB/vault; citations labelled untrusted; no arbitrary URL fetch (E11 owns web).
14. **Testing strategy:** PDF/DOCX extraction, chunk boundaries, ranking fixture, page citation mapping, delete cascade, oversize/bad/encrypted file, path safety, retrieval regression, auth, standalone/contract tests.
15. **CPU-only demonstration strategy:** Tiny synthetic PDF/DOCX bundled in fixtures and hashing embedder; no model download.
16. **Optional GPU/cloud strategy:** Optional local E03 embedding model; GPU not required. No private document upload to cloud by default.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 12–18 focus-days (~2–3 weeks).
19. **Major risks:** Package split from `memory`; parser security; citation/page accuracy; shared retrieval helper duplication; scaling with corpus.
20. **Acceptance criteria:** Standalone ingest/retrieve/cite/delete pass on synthetic PDF/DOCX; bad/oversize upload rejected; delete removes chunks/embeddings; citations page-correct on fixtures; contract tests pass; no central DB/imports.
21. **Integration readiness criteria:** Parser/embedder ports pinned; central upload middleware/UI adapter parity; data migration and delete/export tested; M04/E04 contracts tested; security review of parser limits.

---

## E06 — `skylar-module-voice`

1. **Module ID and exact repository:** E06 — `skylar-module-voice`.
2. **Status:** Existing capability in the monorepo; independent repository proposed, not created.
3. **Purpose and scope:** Speech-to-text and text-to-speech engines and audio interfaces. Not chat orchestration or multimodal retrieval.
4. **Features:** Speech-to-text with faster-whisper, text-to-speech with Piper, resident Piper worker lifecycle, speech API, audio clip types, engine selection/status.
5. **Internal components:** `SpeechToText`/`TextToSpeech` protocols, Whisper/Piper engine adapters, worker manager, fake engines, audio validation/temp-file handling, config.
6. **Recommended architecture:** Standalone FastAPI wrapper around existing voice package; fake engines default; optional local models managed outside Git; Piper runs as a separate program/process to keep GPL boundary. Central microphone/playback UI stays in SKYLAR.
7. **Recommended technology stack:** Existing Python 3.12 `voice` package, FastAPI/Pydantic, `uv`, pytest; optional faster-whisper and Piper binaries/models. No new speech framework.
8. **Suitable open-source references:** Existing SKYLAR voice code and ADR-013/014; Piper licence notice; faster-whisper docs. No need for new repo adoption.
9. **Reusable tools and libraries:** Existing engine adapters/worker, pytest, audio fixtures. Keep model binaries out of Git.
10. **Dependencies:** None for interface/fake mode. Optional local Whisper/Piper model files; optional E03 for future speech+LLM flow (not core).
11. **Data ownership:** Voice model paths/config, transient audio clips, voice settings. No long-term audio history by default.
12. **API contract requirements:** Capabilities `voice.transcribe`, `voice.synthesize`, `voice.engine_status`; audio bytes with declared `Content-Type`; timeouts; async mode for long audio; cancel; explicit size/duration limits.
13. **Security boundaries:** Audio is untrusted input; temp files private and deleted; no telemetry; no central vault; model downloads explicit; Piper invoked as separate process with GPL notice; no arbitrary file path write outside temp/data dir; default-deny egress.
14. **Testing strategy:** Fake engine interface, engine selection/fallback, worker startup/shutdown, timeout, corrupt/oversize audio, temp cleanup, auth, no-network, licence notice check, standalone/contract tests.
15. **CPU-only demonstration strategy:** Fake STT/TTS engines with a tiny bundled WAV; deterministic output; no model download.
16. **Optional GPU/cloud strategy:** Optional local Whisper/Piper on CPU with tiny models; GPU optional for larger Whisper, not needed. No cloud speech API by default.
17. **Estimated development complexity:** Low–Medium.
18. **Estimated development time:** 6–9 focus-days (~1–1.5 weeks).
19. **Major risks:** Model packaging/licence; Windows worker process leaks; latency regression; GPL distribution boundary; temp-audio leakage.
20. **Acceptance criteria:** Clean standalone fake demo; real optional engine path documented; worker stops cleanly; temp files deleted; corrupt audio rejected safely; contract tests pass; no central imports/vault; licence notice present.
21. **Integration readiness criteria:** Standalone Stage C pass; central voice route parity; kill-switch/worker stop tested; model paths configured outside repo; security/licence review recorded.

---

## E07 — `skylar-module-tools`

1. **Module ID and exact repository:** E07 — `skylar-module-tools`.
2. **Status:** Existing capability in the monorepo; independent repository proposed, not created.
3. **Purpose and scope:** Tool registry, risk/permission gate, approval workflow and workspace-confined execution. Owns enforcement of tool calls; not platform auth or final audit sink.
4. **Features:** Tool registry/built-ins, risk levels (`read`, `write`, `external`, `destructive`), approval request/decision/expiry/single-use, argument binding, workspace confinement, command allow-list by program name, audit events, tool cancellation.
5. **Internal components:** Tool registry, permission gate/state machine, approval store port, workspace resolver, command allow-list runner, fake tools, audit adapter port.
6. **Recommended architecture:** Standalone FastAPI service with local SQLite approval/execution store and temp workspace; no raw shell; central UI/audit adapter; E09 audit port. Existing central gate remains authoritative during transition.
7. **Recommended technology stack:** Existing Python 3.12 `tools` package, FastAPI/Pydantic, SQLAlchemy/SQLite, `uv`, pytest. No shell execution framework.
8. **Suitable open-source references:** Existing SKYLAR tools/permission code; OWASP AI Agent Security Cheat Sheet (approval outside context); Freefall safety gate/graduated autonomy; OpenJarvis sensitive-file deny list; Paperclip governance patterns.
9. **Reusable tools and libraries:** Existing registry/permission/workspace/audit code; pytest; Python `subprocess` with fixed argument arrays (no shell).
10. **Dependencies:** E09 policy/audit adapter required for integrated audit/policy. Optional E11 through `open_url` adapter; E02 calls E07, not vice versa.
11. **Data ownership:** Tool definitions, pending approvals, execution records, workspace files. Final platform audit stays central/E09; user tokens never owned.
12. **API contract requirements:** Capabilities `tool.list`, `tool.request_execution`, `approval.decide`, `approval.status`, `tool.cancel`; async for long execution; idempotency for side-effecting calls; risk/permission fields in capability metadata.
13. **Security boundaries:** Never bypass risk checks; unknown tool fail closed; approval bound to actor+exact arguments, single use, expiry, atomic consume; no shell by default; allow-listed program names; workspace/path confinement/symlink escape tests; voice-origin write requires on-screen confirmation; no central vault; egress deny by default.
14. **Testing strategy:** Permission/risk matrix, approval expiry/replay/argument mismatch, command allow-list, path confinement/escape, symlink, audit order, cancellation, unknown tool, concurrent approval race, standalone/contract tests.
15. **CPU-only demonstration strategy:** Fake tools and a temporary workspace; sample approval flow; no network/GPU.
16. **Optional GPU/cloud strategy:** Not applicable. Tool execution can be heavy if a tool is; the gate/scheduler must bound it; no GPU requirement.
17. **Estimated development complexity:** Medium–High.
18. **Estimated development time:** 15–22 focus-days (~3–4 weeks).
19. **Major risks:** Command/path escape; approval race/replay; coupling to central API/audit/DB; bypass by E02; workspace data leakage.
20. **Acceptance criteria:** All permission/approval/path/command tests pass; no shell by default; approval cannot be reused or altered; audit sequence verified; standalone fake demo and contract tests pass; no central DB/imports.
21. **Integration readiness criteria:** E09 audit/policy contract and E02 caller contract tested; central approval UI adapter parity; kill switch/cancel tested; security review and escape tests signed off; central gate remains backstop.

---

## E08 — `skylar-module-evaluation`

1. **Module ID and exact repository:** E08 — `skylar-module-evaluation`.
2. **Status:** Existing capability in the monorepo; independent repository proposed, not created.
3. **Purpose and scope:** SKYLAR's own evaluation suites, benchmark runner and regression reports. Not public LLM leaderboards (M11) or agent trace analytics (M02).
4. **Features:** Agent, memory, retrieval, model comparison, prompt curve, token benchmark, voice benchmark and long-prompt checks; JSON/Markdown reports; regression thresholds; deterministic fake mode.
5. **Internal components:** Fixture loader/versioning, runner, metric calculators, threshold comparator, report writers, adapter clients for modules under test, CLI/API wrapper.
6. **Recommended architecture:** Standalone runner with bundled synthetic/public fixtures; fake provider default; optional HTTP adapters to E02/E03/E04/E05/E06/E11; JSON/Markdown output; no central import. Fix lint/format in untracked scripts before extraction.
7. **Recommended technology stack:** Existing Python 3.12 scripts and pytest, `uv`, JSON/Markdown. Reference lm-evaluation-harness/OLMES concepts, not heavy dependencies.
8. **Suitable open-source references:** lm-evaluation-harness (pin version/logging), OLMES (declarative configs), pytest plugins (seeded/repeat runs). Existing SKYLAR eval scripts/tests.
9. **Reusable tools and libraries:** Existing evaluation scripts/fixtures/tests; pytest, pytest-cov, JSON schema. Do not bundle private data.
10. **Dependencies:** Optional E02/E03/E04/E05/E06/E11 under test. Not a runtime dependency of central chat.
11. **Data ownership:** Eval fixtures, run results, benchmark reports, metric definitions, threshold history. Never private chats/documents or keys.
12. **API contract requirements:** Capabilities `evaluation.run` (async), `evaluation.report`, `evaluation.list`; CLI equivalents; async status/cancel; report schema with config/version/seed/timings/exit status.
13. **Security boundaries:** Fixtures public/synthetic only; no secrets in outputs; no private data; default offline/fake mode; bounded runtimes; no central DB; report redaction; no arbitrary code execution from fixtures.
14. **Testing strategy:** Deterministic fake evaluation, metric calculation fixtures, report schema, regression thresholds, offline/no-network run, failed-step handling, lint/format on own scripts, standalone/contract tests.
15. **CPU-only demonstration strategy:** Bundled tiny fixtures and fake provider; completes in seconds/minutes, no model download.
16. **Optional GPU/cloud strategy:** Live model/voice benchmarks optional on demand. Cloud GPU only if explicitly configured for public/synthetic evaluation; not default.
17. **Estimated development complexity:** Low–Medium.
18. **Estimated development time:** 6–10 focus-days (~1–2 weeks).
19. **Major risks:** Flaky/non-deterministic metrics; private data leakage; coupled scripts; existing untracked scripts fail ruff; old results misinterpreted.
20. **Acceptance criteria:** Standalone fake evaluation runs offline; metrics/report/threshold tests pass; no secrets/private data; ruff/format/mypy/tests pass on module; contract tests pass; CLI documented.
21. **Integration readiness criteria:** Central CI calls E08 via pinned CLI/API; E08 outputs consumed by M02/M11 without duplicating; no central imports; report retention/redaction reviewed.

---

## E09 — `skylar-module-security`

1. **Module ID and exact repository:** E09 — `skylar-module-security`.
2. **Status:** Existing cross-cutting capability in the monorepo; extraction proposed but must be staged. Central enforcement remains authoritative.
3. **Purpose and scope:** Security policy definitions/helpers, audit schema/sink helpers, redaction, untrusted-text wrapper, privacy/backup manifest helpers, audit query service. Platform auth/middleware stay in central gateway.
4. **Features:** Policy check API/CLI, audit append/query, redaction helpers, untrusted wrapper contract, backup verification/manifest helpers, data classification lookup, security configuration metadata.
5. **Internal components:** Policy evaluator, audit adapter/query service, secret redactor, untrusted renderer wrapper, backup manifest verifier, data-class registry, local audit store.
6. **Recommended architecture:** Start as extracted library/helpers and local service for non-middleware logic; central gateway keeps auth, headers, rate limits, kill switch, bind/TLS and approval enforcement. Fail closed. No module can weaken gateway controls.
7. **Recommended technology stack:** Existing Python 3.12 core/security helpers, Pydantic, SQLite/JSONL audit store, cryptography (existing), `uv`, pytest. No new security platform.
8. **Suitable open-source references:** Existing SKYLAR headers/limits/devices/audit/untrusted code; OWASP ASVS 5.0.0; OWASP AISVS 1.01; Gitleaks. M14/M15 are separate.
9. **Reusable tools and libraries:** Existing `core.untrusted`, `core.logging`, config, headers, devices, backup helpers, pytest. Gitleaks in CI.
10. **Dependencies:** None core. Optional E10 storage adapter for audit/backup metadata. Central gateway consumes E09 helpers.
11. **Data ownership:** Policy documents, audit events/schema, security config metadata, backup manifests, privacy classification metadata. Not domain rows or vulnerability findings.
12. **API contract requirements:** Capabilities `policy.check`, `audit.append`, `audit.query`, `backup.verify`, `data.classify`; read/local writes; no raw SQL; pagination/limits; async for large queries; no auth bypass endpoints.
13. **Security boundaries:** Security boundary owner; local-only; fail closed; never log secrets/raw tokens; constant-time compare; audit immutability/order; untrusted wrapper; cannot disable gateway controls; no live exploitation/privileged monitoring (M14/M15 own adjacent areas).
14. **Testing strategy:** Token timing-safe check, redaction, header/limit/bind/kill-switch preservation tests in central, audit append/order/immutability, backup verify/wrong passphrase, data classification, untrusted wrapper, fail-closed policy cases, standalone/contract tests.
15. **CPU-only demonstration strategy:** Synthetic audit events, sample policy checks, temp SQLite/JSONL store, synthetic backup manifest; no network/GPU.
16. **Optional GPU/cloud strategy:** None; must stay fast/local. No cloud dependency.
17. **Estimated development complexity:** High.
18. **Estimated development time:** 18–28 focus-days (~3.5–5 weeks), staged.
19. **Major risks:** Breaking request-path security during extraction; false confidence; audit data leakage; policy duplication; module becoming bypass path; circular dependency with E07.
20. **Acceptance criteria:** Non-middleware helpers moved behind stable interfaces; central enforcement tests still pass; all audit/redaction/backup/policy tests pass; E07→E09 audit direction has no synchronous callback cycle; no secrets in logs/reports; standalone check passes.
21. **Integration readiness criteria:** Central gateway keeps authoritative enforcement and passes full security regression; interfaces versioned; audit sink compatibility verified; staged rollout/feature flag; security review before enabling optional helpers.

---

## E10 — `skylar-module-data`

1. **Module ID and exact repository:** E10 — `skylar-module-data`.
2. **Status:** Existing cross-cutting capability in the monorepo; extraction proposed but must be staged. Not an early standalone split.
3. **Purpose and scope:** Managed persistence engine/adapters, migrations, backup/export/import helpers by domain namespace. Domain modules still own row meaning and schemas.
4. **Features:** SQLAlchemy async engine for SQLite/PostgreSQL, Alembic migrations, namespaced storage operations, migration status, export/import, backup verification, storage config metadata.
5. **Internal components:** Engine/session factory, migration runner/status, per-domain repository adapters, export/import serializer, backup manifest/verifier, namespace guard.
6. **Recommended architecture:** Refactor `db.py` by domain first; expose a storage port library/service with SQLite default and PostgreSQL optional. Modules use scoped adapters, never central DB credentials; central vault stays central. No arbitrary SQL API.
7. **Recommended technology stack:** Existing Python 3.12 SQLAlchemy async, Alembic, aiosqlite, asyncpg, cryptography backup helpers, FastAPI wrapper for status/export/backup helpers, pytest.
8. **Suitable open-source references:** Existing SKYLAR `db.py`, `models.py`, migrations and backup tests; SQLAlchemy/Alembic docs. No new ORM.
9. **Reusable tools and libraries:** Existing Database class split into adapters, Alembic history, pytest, SQLite/PostgreSQL drivers (PostgreSQL optional).
10. **Dependencies:** None core. Used by existing modules through adapters; SQLite default. PostgreSQL optional through `DATABASE_URL`.
11. **Data ownership:** DB engine, migration state, storage adapters, backup manifests, storage config. Not semantic ownership of conversations/memories/documents/tasks.
12. **API contract requirements:** Capabilities `storage.migration_status`, `storage.export`, `storage.import`, `backup.verify`, namespaced read/write adapters; no arbitrary SQL; explicit confirmations; async; size limits.
13. **Security boundaries:** No raw central DB credentials to modules; namespace isolation; parameterised queries; backup passphrases private/never logged; central export/delete authorisation; no direct vault opening; no arbitrary SQL endpoint.
14. **Testing strategy:** Migration/model parity, SQLite parity, PostgreSQL where available in CI/Codespaces, export/delete confirmation, backup verify and wrong passphrase, namespace isolation, SQL injection attempts, standalone/contract tests.
15. **CPU-only demonstration strategy:** Temp SQLite database, synthetic rows, migration and backup-verify demo; no server/Docker.
16. **Optional GPU/cloud strategy:** None. PostgreSQL optional in CI/cloud; no GPU.
17. **Estimated development complexity:** High.
18. **Estimated development time:** 18–28 focus-days (~3.5–5 weeks), staged.
19. **Major risks:** Large refactor of central Database; breaking migrations; data loss; cross-module DB coupling; namespace confusion; backup compatibility.
20. **Acceptance criteria:** Per-domain adapters tested; migration/model parity passes; export/import/backup-verify pass with wrong-passphrase guard; namespace isolation; central app still runs SQLite; no arbitrary SQL; no data loss in migration test.
21. **Integration readiness criteria:** Domain ownership contracts agreed; central app regression and migration tests pass; backup/restore compatibility proven; adapters pinned; E09/E07 audit boundaries preserved; rollout with feature flag and rollback.

---

## E11 — `skylar-module-research`

1. **Module ID and exact repository:** E11 — `skylar-module-research`.
2. **Status:** Existing package `backend/packages/research` in monorepo; proposed additional boundary awaiting approval. No independent repo created; no research API route/UI wired.
3. **Purpose and scope:** Web search, bounded page fetch, research pipeline, claim verification and research cache. Separate from E05 document RAG.
4. **Features:** SearXNG default search and DuckDuckGo fallback; bounded page fetch with private-address blocking; untrusted text wrapping; numbered-source research pipeline; claim verification; SQLite research cache.
5. **Internal components:** Search provider adapters, URL safety validator, fetcher, research pipeline, claim verifier, cache store, standalone FastAPI wrapper, fake providers.
6. **Recommended architecture:** Standalone service around existing research package; fake search/fetch fixtures for default tests; optional local SearXNG/live network only with explicit allow-list policy; E07 `open_url` calls E11 via contract. Central route/UI is a later user feature, not part of extraction.
7. **Recommended technology stack:** Existing Python 3.12 `research` package, FastAPI/Pydantic, httpx/fetch code, SQLite cache, `uv`, pytest.
8. **Suitable open-source references:** Existing SKYLAR research code/tests; OpenJarvis `deep_research`/citation context shape (study); no need to adopt a research framework.
9. **Reusable tools and libraries:** Existing search/fetch/pipeline/verify/cache and untrusted wrapper; pytest; SQLite. No browser automation dependency.
10. **Dependencies:** E09 egress/policy rules required in integrated mode; E03 optional for answer synthesis; E07 optional caller (`open_url`). No central DB/vault.
11. **Data ownership:** Research cache entries, fetched page metadata, short-lived source snapshots, verification data. Not user documents, chats or memories.
12. **API contract requirements:** `research.run` async, `research.search`, `research.fetch`, `research.verify`, `research.cache_clear`; source list with URLs/titles/accessed time; cancellation; limits for query/URL/response; errors for blocked hosts.
13. **Security boundaries:** Default-deny egress allow-list; block loopback/private/link-local/metadata addresses unless explicitly approved for local SearXNG; redirect/size/time limits; fetched text always untrusted; never fetch arbitrary model-supplied URLs without policy; no raw HTML rendered; cache TTL/delete; no secrets in logs.
14. **Testing strategy:** Blocked-host/redirect/size/timeout matrix, untrusted wrapping, fallback provider, citation verification fixture, cache expiry/clear, SSRF cases, auth, offline/contract/standalone tests, existing research tests.
15. **CPU-only demonstration strategy:** Fake search provider + local fixture pages; pipeline/verify demo offline; no live network needed.
16. **Optional GPU/cloud strategy:** Optional final synthesis via E03 local model; no GPU. Live web/SearXNG optional and explicitly enabled; no paid search API default.
17. **Estimated development complexity:** Medium.
18. **Estimated development time:** 6–10 focus-days (~1–2 weeks).
19. **Major risks:** SSRF/private-network access; redirect/size abuse; untrusted prompt injection; live-web test flakiness; README claim that web research works end-to-end (route/UI missing); E11 approval unresolved.
20. **Acceptance criteria:** Standalone fake pipeline works; blocked-host/redirect/size tests pass; sources numbered; verification fixture passes; untrusted boundary preserved; default no network; no central imports; contract tests pass; docs state no central route/UI yet.
21. **Integration readiness criteria:** E09 egress policy contract approved; E07 `open_url` adapter tested; central UI/route is separately approved and built; live-network tests marked optional; cache retention/delete reviewed; E11 boundary approval recorded.

---

## Cross-module note

E09 and E10 are the hardest extractions. Do not split them first. Keep central gateway enforcement and central vault ownership in place while non-enforcement helpers and storage ports are prepared. E03, E06, E08 and E11 have the clearest package boundaries and are the best early candidates.
