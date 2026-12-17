# Module-by-Module Implementation Roadmap (E01–E11, M01–M17)

**Status:** Proposed execution profiles (Part 4). **Zero modules have been extracted, implemented, verified, or integrated.**  
**Total Profiles:** 28 (`E01–E11` + `M01–M17`). SentinelMind is a mock-only subproject inside `M14`; DevPilot is a read-only subsystem inside `M12`.

---

## 1. Mandatory Standard Contents of Every Independent Module Repository

Before any module passes **Stage B/C**, its `skylar-module-<name>` repository must contain all 16 standard artifacts (do not create these files in Part 4):

1. **Application source (`src/<pkg>/`):** `api/`, `core/`, `services/`, `models/`, `adapters/`, `contracts/`, `main.py` (with zero central `skylar` imports).
2. **Configuration & environment example (`.env.example`, `config/example.yaml`, `docs/configuration.md`):** Module-prefixed variables and safe local defaults only; `.env`, `data/`, `models/`, `logs/` in `.gitignore`.
3. **Dependency manifest & lockfile (`pyproject.toml`, `uv.lock`):** Pinned offline-reproducible lockfile; optional heavy ML libs isolated in extras (`[project.optional-dependencies]`).
4. **Tests (`tests/unit/`, `tests/integration/`, `tests/contract/`, `tests/fixtures/`):** Offline unit, failure-path, security/redaction/egress, and pinned Contract v1 tests.
5. **Documentation (`docs/`):** `installation.md`, `configuration.md`, `testing.md`, `standalone-demo.md`, `hardware.md` (CPU/RAM/optional heavy mode).
6. **README (`README.md`):** Canonical identity block (`experimental|verified|integrated|deprecated`, Contract `1.x`, standalone guarantee, quick start).
7. **Architecture overview (`docs/architecture.md`):** Component boundaries, Mermaid dataflow, dependency rules, and overlap exclusions.
8. **API/contract definition (`docs/api.md`, `contracts/modules/v1/`):** Pinned common contract schemas + `/capabilities` metadata + sample `examples/request.*`.
9. **Security documentation (`SECURITY.md`):** Threat boundary, scoped auth, default-deny egress, untrusted input rules, and vulnerability reporting.
10. **Licence notices (`LICENSE`, `docs/licence-assessment.md`):** Default MIT for SKYLAR-authored code plus third-party licence/notice verification (`pip-licenses`).
11. **CI configuration (`.github/workflows/ci.yml`):** SHA-pinned actions running `uv sync --frozen`, `ruff check`, `ruff format --check`, `mypy`, offline `pytest`, contract suite, `gitleaks`, `pip-audit`, and `no-coauthor` check.
12. **Standalone demo (`scripts/demo.*`):** Lightweight CPU-only demonstration runnable offline in seconds to < 2 minutes.
13. **Example fixtures (`tests/fixtures/`):** Small public or synthetic data only (never real user chats, memories, documents, keys, or large model weights).
14. **Changelog & release/version info (`VERSION`, `CHANGELOG.md`):** SemVer tracking (`Added/Changed/Fixed/Security/Breaking`) and immutable `vMAJOR.MINOR.PATCH` release tags.
15. **Integration instructions (`docs/integration.md`):** Central `config/modules.yaml` template, required scopes, data classes (`send`/`receive`), resource class, and central adapter contract.
16. **Verification report format (`docs/stage-c-report-template.md`):** Standard Stage C evidence report recording commit SHA, commands, exit codes, timestamps, demo metrics, and skips.

---

## 2. Existing Functionality Modules (E01–E11)

### E01 — `skylar-module-chat`

1. **Module ID:** `E01`
2. **Proposed repository name:** `skylar-module-chat`
3. **Module purpose:** Own multi-turn conversation threads, message persistence, sliding-window context assembly, turn summarisation, and SSE chat streaming with partial-save Stop support.
4. **Scope and responsibilities:** Conversation CRUD, message storage, `build_context` window trimming & summary generation, citation/memory snapshot storage, streaming/complete execution.
5. **Existing functionality to reuse:** `backend/api/skylar_api/context.py`, chat/conversation/message routes in `main.py` (`lines 663–674, 1305–1465`), `db.py` conversation/message queries, `ConversationRow` & `MessageRow` schemas in `models.py`.
6. **Functionality to be developed:** Standalone FastAPI server implementing Contract v1 (`/health`, `/capabilities`, `/v1/execute`, `/v1/status/{id}`, `/cancel`), repository/store port over local SQLite, `E03` HTTP client port, SSE `started|delta|done|error|stopped` stream mapper, contract test suite.
7. **Explicit exclusions:** React `ChatView.tsx` UI, central user/device auth, rate limiting, `KillSwitch` middleware, canonical memory storage (`E04`), document storage (`E05`), and model routing (`E03`).
8. **Independent execution requirements:** Runs standalone on `127.0.0.1:8801` with local SQLite (`aiosqlite`), deterministic fake `E03` provider, own `.env.example`, and zero central imports or DB access.
9. **Standalone demo requirements:** `scripts/demo.py` starts service or runs client against bundled sample conversation + fake `E03`, streams tokens, triggers cooperative Stop, and prints partial-saved message (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `E01Adapter` in `skylar_api/adapters/chat.py` wired behind `USE_MODULE_E01` flag; central `skylar` retains `/api/chat`, `/api/conversations`, `/api/messages`, `/api/runs/{id}/stop`, and composes `E04`/`E05` context before calling `E01`.
11. **API/contract dependencies:** Contract v1 (`SSE streaming schema`, `Stop`/cancel semantics, `UntrustedText` metadata on context blocks); `E03` `llm.complete` / `llm.stream`.
12. **Internal module dependencies:** Required `E03` (fake in standalone); Optional `E04` (memory recall snapshots), `E05` (document citation snapshots), `E02` (tool-assisted escalation), `E09` (audit metadata).
13. **Data ownership and persistence:** Logical owner of `conversations`, `messages`, `summary`, `summary_through_id`, `stopped` flag, and immutable `memories_used`/`citations` JSON snapshots. Local SQLite standalone; optional `E10` namespace adapter later.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy async + `aiosqlite`, `httpx`, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `sqlalchemy`, `aiosqlite` (existing stack parity); `httpx` (async `E03` client + contract test client).
16. **Optional libraries:** `alembic` (if standalone schema migrations expand).
17. **Dependencies that must be avoided:** LangChain, LlamaIndex, Vercel AI SDK, Redis session stores, or direct imports from `skylar_api`/`core`.
18. **Security requirements:** Scoped bearer token in integrated mode; reject unknown fields (`400`); preserve `UntrustedText` fencing on injected memory/document blocks; `stopped` persists only generated text; zero secret logging.
19. **Privacy requirements:** Conversations stay local; central `GET /api/export` & `DELETE /api/data` propagate to `E01` export/delete hooks; no prompt text in error envelopes.
20. **Testing requirements:** SSE stream + disconnect/Stop partial-save parity (`test_stop.py` equivalent), context window trimming & summary trigger, malformed input/auth 401/403, prompt-injection fence test, Contract v1 suite, clean-clone check.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 256 MB` RAM); `/health < 1s`; streaming first-event latency `< 50 ms` excluding model inference.
22. **CPU/GPU requirements:** CPU only; zero GPU required.
23. **Acceptance criteria:** Clean clone installs via `uv sync --frozen`, passes offline unit + contract tests, streams & stops cleanly with fake `E03`, preserves history across restart, and passes central parity tests behind flag.
24. **Definition of Done:** Stage C + D + E verified; `VERSION` + `CHANGELOG.md` + `docs/licence-assessment.md` updated; no central regression in 726+ backend / 51+ Vitest / 14+ Playwright tests.
25. **Required evidence for completion:** Stage C Verification Report, DevPilot `verified` report on commit SHA, central `E01Adapter` parity & down-module isolation test logs.
26. **Development complexity:** Medium.
27. **Risk level:** Medium–High (coupled in `main.py` and SSE Stop parity).
28. **Estimated engineering effort:** 10–15 focus-days (+4–6 integration/review).
29. **Earliest feasible development wave:** **Wave 2** (after `E03` Stage C + Wave 0 SSE schema).
30. **Blocking decisions and approvals:** D2, D5 (SSE schema), D6, D7, D8, `A1/A9` clean baseline.
31. **Recommended development-tool assignment:** Antigravity (port extraction & SSE parity) + Copilot (tests/review) + Codespaces (clean-clone Stage C).
32. **Required review and integration gates:** Stage A -> B -> C -> D (security/licence) -> E (central Stop/history parity behind feature flag) -> F.

---

### E02 — `skylar-module-agent-orchestration`

1. **Module ID:** `E02`
2. **Proposed repository name:** `skylar-module-agent-orchestration`
3. **Module purpose:** Own agent specifications (`AGENTS.md`), `SKILL.md` resolution, single-agent tool loop, rule-first/model-second coordinator, task board checkout locks, run budgets, and taint enforcement.
4. **Scope and responsibilities:** `AgentRegistry`, `AgentLoop`, `Coordinator`, `Task` state & optimistic checkout locks, `Run` telemetry (`steps`, `turns`, `tokens`, `ttft_ms`, `cost_usd`), `RunBudget` / `DailyBudget`, `RunTaint` lethal-trio check, idempotent tool checkpoints.
5. **Existing functionality to reuse:** `backend/packages/agents/skylar_agents/` (`spec`, `skills`, `registry`, `runner`, `tasks`, `budgets`, `runs`, `loop`, `coordinator`, `taint`), `backend/agents/*/AGENTS.md`, `backend/skills/*/SKILL.md`, coordinator/task/run routes in `main.py`.
6. **Functionality to be developed:** Store ports (`TaskStore`, `RunStore`, `CheckpointStore`), `ToolGatePort` (calling `E07` over HTTP/adapter), `ModelPort` (calling `E03`), idempotency keys & approval-revalidation on checkpoint resume, OTel-compatible trace spans (`X-SKYLAR-Trace-ID`), Contract v1 FastAPI server.
7. **Explicit exclusions:** Central module registry/process lifecycle (`skylar` owns this), `E07` tool execution/approval enforcement, central `AgentBoard.tsx` UI, `KillSwitch`, final `E09` audit sink, multi-agent framework replacement (no AutoGen/LangGraph).
8. **Independent execution requirements:** Runs standalone on `127.0.0.1:8802` with local SQLite task/run/checkpoint store, fake `E03` model & fake `E07` tool gate, sample `AGENTS.md`/`SKILL.md` fixture.
9. **Standalone demo requirements:** `scripts/demo.py` runs a bounded single-agent task + coordinator delegation (depth <= 2) with fake tools and prints run metrics & checkpoint trace (`< 15s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `E02Adapter` wired behind `USE_MODULE_E02`; central `skylar` retains `/api/coordinator`, `/api/agent`, `/api/tasks`, `/api/runs`, `AgentBoard.tsx`, and routes `E02 -> E07` tool calls through central policy.
11. **API/contract dependencies:** Contract v1 (`async`, `cancel`, `Idempotency-Key`, `origin`, `X-SKYLAR-Trace-ID`); `E03` (`llm.complete_with_tools`); `E07` (`tool.request_execution`, `approval.status`); shared OTel-like trace schema with `M02`.
12. **Internal module dependencies:** Required `E03`, `E07`; Optional `E04` (memory read/propose), `E01` (chat escalation), `E09` (audit), `E08` (eval target).
13. **Data ownership and persistence:** Logical owner of `tasks` (with `checked_out_by_run`, `status_version`), `runs`, checkpoints, agent definitions, and skill packs. Local SQLite standalone; optional `E10` port later.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy async + `aiosqlite`, PyYAML, `httpx`, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `pyyaml`, `sqlalchemy`, `aiosqlite`, `httpx` (already in `backend/uv.lock`).
16. **Optional libraries:** `opentelemetry-api` (lightweight span IDs if needed; plain JSON spans work offline).
17. **Dependencies that must be avoided:** Microsoft AutoGen (archived), LangGraph (ADR-018), CrewAI, Paperclip Node runtime, Composio.
18. **Security requirements:** Never bypass `E07` gate; enforce `RunTaint` lethal-trio rule; preserve `QuotedText` tool fencing; validate `AGENTS.md` with `extra="forbid"`; enforce skill `allowed_tools` narrowing; re-verify approval on resume; unknown tools fail closed.
19. **Privacy requirements:** Agent private scopes (`agent:<id>`) isolated; `shared` writes remain `proposed`; `user` writes require approval; no raw secrets in `runs.errors` or trace spans.
20. **Testing requirements:** Port existing `test_agent_spec`, `test_agent_loop`, `test_agent_budgets`, `test_tasks_api`, `test_appendix_h`, `test_skill_permissions`, `test_quoted_tool_output`, `test_gate_10` + idempotent replay & `E07` mock contract tests.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 256 MB` RAM); step/token/time/concurrency budgets enforced (`SKYLAR_MAX_CONCURRENT_RUNS=2`).
22. **CPU/GPU requirements:** CPU only.
23. **Acceptance criteria:** Fake run, coordinator routing, atomic checkout lock (`409` race), budget stops, taint blocking, checkpoint idempotent resume, and Contract v1 tests all pass offline.
24. **Definition of Done:** Stage C + D + E verified; `E07` contract & `M02` trace schema compatibility confirmed; `AgentBoard.tsx` regression passes.
25. **Required evidence for completion:** Stage C report, DevPilot `verified` scan, central parity test matching `test_gate_10.py` invariants over HTTP adapters.
26. **Development complexity:** Medium–High.
27. **Risk level:** High (tight coupling to `CoordinatorStore`, `PermissionGate`, `ApprovalDesk`).
28. **Estimated engineering effort:** 15–22 focus-days (+5–8 integration/review).
29. **Earliest feasible development wave:** **Wave 2** (last in Wave 2, after `E03`, `E04`, and `E07`).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, `A8` (Postgres parity for task locks).
31. **Recommended development-tool assignment:** Antigravity (ports/idempotency/taint) + Devin (isolated branch scaffold/tests) + Copilot (review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (strict agentic/OWASP AISVS review) -> E (`test_gate_10` parity) -> F.

---

### E03 — `skylar-module-llm`

1. **Module ID:** `E03`
2. **Proposed repository name:** `skylar-module-llm`
3. **Module purpose:** Provide unified local/cloud LLM routing, model catalogue, timeouts, retries/fallback, monthly cloud budget enforcement, and shared text embedding runtime.
4. **Scope and responsibilities:** `LLMProvider` (`complete`, `stream`, `complete_with_tools`, `health`), `Router`, `OllamaProvider`, `OpenAICloudProvider` (off by default), `FakeProvider`, `Embedder` (`OllamaEmbedder`, `HashingEmbedder`, `FallbackEmbedder`), usage/cost counters.
5. **Existing functionality to reuse:** `backend/packages/llm/llm/` (`providers`, `router`, `cloud`, `types`), embedding adapters from `backend/packages/memory/memory/embed.py`, `/api/models` & `/api/settings` model logic in `main.py`.
6. **Functionality to be developed:** FastAPI Contract v1 wrapper (`llm.complete`, `llm.stream`, `llm.route`, `llm.embed`, `llm.models`), SSE stream event formatter (`started|delta|done|error|stopped`), clean embedding runtime port (`E04/E05` transition), usage-reporting payload, standalone SQLite budget store.
7. **Explicit exclusions:** Central secret/API-key vault storage (central `skylar` injects allowed provider key only when cloud mode is explicitly enabled), `M01` optimisation research, `M11` public benchmark leaderboards, `SettingsView.tsx` UI.
8. **Independent execution requirements:** Runs standalone on `127.0.0.1:8803` with `SKYLAR_PROVIDER=fake` and `EMBEDDING_PROVIDER=hashing` by default; optional live Ollama (`127.0.0.1:11434`); zero central imports.
9. **Standalone demo requirements:** `scripts/demo.py` executes fake completion, SSE stream with cooperative cancel, and hashing embedding vector generation (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** First extracted existing module (`Wave 1A` central adapter proof): `E03Adapter` wired behind `USE_MODULE_E03`; central `skylar` keeps `Settings` UI, `MONTHLY_CLOUD_BUDGET=0` policy gate, and cloud API keys.
11. **API/contract dependencies:** Contract v1 (`SSE streaming schema`, `cancel`, `usage` token/cost/TTFT fields, `error` envelope).
12. **Internal module dependencies:** None core. Consumed by `E01`, `E02`, `E04`, `E05`, `M01`, `M11`, optional `E11`/`M03`/`M12`/`M17`.
13. **Data ownership and persistence:** Routing preferences, model catalogue cache, monthly spend counter, embedding dimension config. Never stores user chat logs or persistent API keys in Git/DB.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `httpx`, SQLite (budget state), `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `httpx` (already used in `packages/llm` for Ollama/OpenAI HTTP calls without heavy vendor SDKs).
16. **Optional libraries:** `ollama` CLI external process on host.
17. **Dependencies that must be avoided:** LiteLLM (large transitive dependency surface/complexity), LangChain model wrappers, vendor SDKs as mandatory imports.
18. **Security requirements:** `LLM_MODE=local-only` & `MONTHLY_CLOUD_BUDGET=0` default; block unpriced cloud usage (Appendix M rule); never log or echo `OPENAI_API_KEY` / bearer tokens; `Ollama` URL validated against explicit config.
19. **Privacy requirements:** Zero prompt/response persistence in `E03` logs or DB by default; cloud calls strictly opt-in.
20. **Testing requirements:** First-token (`300s`) vs inter-chunk (`60s`) timeouts, retry/fallback, budget exhaustion, cloud-disabled default, SSE cancel, embedding determinism & fallback latching, secret redaction, Contract v1 tests.
21. **Performance and resource requirements:** `Moderate CPU` (router itself `< 100 MB` RAM; model load `1.3–4.7 GB` on Ollama with `OLLAMA_MAX_LOADED_MODELS=1`).
22. **CPU/GPU requirements:** CPU router; Ollama CPU `llama3.2:1b` (`12.1 tok/s`); zero GPU required.
23. **Acceptance criteria:** All fake complete/stream/embed/timeout/budget/redaction tests pass offline; central `skylar` streams `/api/chat` via `E03Adapter` behind flag with zero regression.
24. **Definition of Done:** Stage C + D + E verified; `E04/E05` embedding interface signed off; `v1.0.0` tagged; rollback flag tested.
25. **Required evidence for completion:** Stage C report, DevPilot `verified` scan, central `test_stop.py` & `test_api_phase5_ready.py` passing against `E03Adapter`.
26. **Development complexity:** Medium.
27. **Risk level:** Medium (embedding adapter transition & streaming TTFT parity).
28. **Estimated engineering effort:** 7–10 focus-days (+3–5 integration/review).
29. **Earliest feasible development wave:** **Wave 1A** (high priority — unblocks Wave 2).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, `A1` & `A9` clean baseline.
31. **Recommended development-tool assignment:** Antigravity (`E03` extraction + `E03Adapter`) + Copilot (tests) + Codespaces (clean-clone check).
32. **Required review and integration gates:** Stage A -> B -> C -> D (secret/egress check) -> E (Wave 1A Central Adapter Proof) -> F.

---

### E04 — `skylar-module-memory`

1. **Module ID:** `E04`
2. **Proposed repository name:** `skylar-module-memory`
3. **Module purpose:** Own long-term scoped memory records (`user`, `shared`, `agent:<id>`, `task:<id>`), proposal/review workflow, supersession chains, and hybrid BM25 + dense + RRF retrieval.
4. **Scope and responsibilities:** `MemoryService`, `parse_scope`, `plan_write`, `hybrid_order`, `fit_budget`, `block_for_prompt`, edit/re-embed, delete, export, and review (`approve`/`reject`).
5. **Existing functionality to reuse:** `backend/packages/memory/memory/` (`service.py`, `writes.py`, `retrieval.py`, `types.py`; **excluding** `documents.py`), `/api/memories*` routes in `main.py`, `MemoryRow` & queries in `models.py`/`db.py`.
6. **Functionality to be developed:** Decouple `memory` from `documents.py`; embedder HTTP/adapter port calling `E03` (with offline `HashingEmbedder` fallback); standalone SQLite `MemoryStore`; Contract v1 capabilities (`memory.search`, `memory.remember`, `memory.list`, `memory.edit`, `memory.forget`, `memory.review`, `memory.export`).
7. **Explicit exclusions:** PDF/DOCX document parsing & chunks (`E05`), GraphRAG entity/relation extraction (`M03`), `MemoryView.tsx` UI, direct access to central `skylar.db`.
8. **Independent execution requirements:** Runs standalone on `127.0.0.1:8804` with local SQLite and `HashingEmbedder`; zero central imports.
9. **Standalone demo requirements:** `scripts/demo.py` creates `user`/`shared` memories, approves a proposal, runs hybrid search with `fit_budget`, deletes a row, and exports JSON (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `E04Adapter` wired behind `USE_MODULE_E04`; preserves `/api/memories*`, `MemoryView.tsx`, central `export`/`delete-all` propagation, and `E01`/`E02` memory hooks.
11. **API/contract dependencies:** Contract v1 (`untrusted` marker preserved, `data_classification`, async export); `E03` `llm.embed` contract; `M03` read-only consumer contract.
12. **Internal module dependencies:** Required `E03` (embedder in live mode); Optional `E10` (managed storage port), `E09` (audit), `M03` (downstream consumer).
13. **Data ownership and persistence:** Logical owner of `memories` (`id`, `scope`, `text`, `source`, `status`, `untrusted`, `supersedes_id`, `embedding`, `created_at`, `expires_at`). Local SQLite standalone.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy async + `aiosqlite`, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `sqlalchemy`, `aiosqlite` (existing stack; BM25 & cosine run in pure Python without extra deps).
16. **Optional libraries:** `httpx` (`E03` embed client).
17. **Dependencies that must be avoided:** Neo4j, FalkorDB, Mem0 OSS, Chroma/Qdrant/Milvus, LangChain memory.
18. **Security requirements:** Strict scope validation at service boundary; `shared` writes always `proposed`; `user` writes require approval; `web:`/`document:` sources forced `untrusted=True`; **never** return raw embedding vectors in API responses.
19. **Privacy requirements:** `forget`/delete removes text and embedding; central `delete-everything` & `export` reach `E04`; no private memories in logs or fixtures.
20. **Testing requirements:** Scope matrix, proposal/review workflow, hybrid BM25+cosine+RRF ranking (`eval_memory` fixture), edit re-embedding, supersession, delete-removes-from-search-and-export, Contract v1 suite.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 150 MB` RAM); retrieval `< 100 ms` on typical personal corpus (`< 10k` rows).
22. **CPU/GPU requirements:** CPU only.
23. **Acceptance criteria:** Clean-clone offline tests + `eval_memory` hybrid checks + scope security matrix + Contract v1 pass; central `E04Adapter` passes `test_memory_api.py` & `test_appendix_h.py` parity.
24. **Definition of Done:** Stage C + D + E verified; `memory` cleanly split from `E05`; central data migration/export parity verified.
25. **Required evidence for completion:** Stage C report, DevPilot `verified` scan, central parity test logs.
26. **Development complexity:** Medium.
27. **Risk level:** Medium–High (shared `packages/memory` split with `E05` & DB migration).
28. **Estimated engineering effort:** 10–14 focus-days (+4–6 integration/review).
29. **Earliest feasible development wave:** **Wave 2** (first in Wave 2 alongside `E05` split).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, `E03` embed contract, `A8` Postgres parity.
31. **Recommended development-tool assignment:** Antigravity (package split & ports) + Copilot (tests/review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (scope/privacy check) -> E (central `MemoryView` & export/delete parity) -> F.

---

### E05 — `skylar-module-rag`

1. **Module ID:** `E05`
2. **Proposed repository name:** `skylar-module-rag`
3. **Module purpose:** Own PDF/DOCX document ingestion, overlapping text chunking, chunk embedding, ranked passage retrieval, and page-level citation metadata.
4. **Scope and responsibilities:** `DocumentService`, PDF (`pypdf`) and DOCX (`python-docx`) text extraction, scanned-PDF rejection, chunking (`900` chars / `150` overlap), `documents_block` untrusted rendering, deletion cascade.
5. **Existing functionality to reuse:** `backend/packages/memory/memory/documents.py`, retrieval helpers (`hybrid_order` / `cosine`), `/api/documents*` routes in `main.py`, `DocumentRow` & `ChunkRow` in `models.py`/`db.py`.
6. **Functionality to be developed:** Standalone package separated from `E04`, parser port & embedder port (`E03`), standalone SQLite store, Contract v1 async `document.ingest` + `document.list` + `document.delete` + `document.retrieve` + `document.answer` (citations), size/type guards.
7. **Explicit exclusions:** Web search/fetch (`E11`), memory scopes (`E04`), multimodal image/audio indexing (`M04` — though `E05` keeps canonical citation IDs), `KnowledgeView.tsx` UI.
8. **Independent execution requirements:** Runs standalone on `127.0.0.1:8805` with local SQLite and `HashingEmbedder`; zero central imports.
9. **Standalone demo requirements:** `scripts/demo.py` ingests bundled synthetic 2-page PDF fixture, queries it, prints cited passage (`file, page n`), and deletes document (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `E05Adapter` behind `USE_MODULE_E05`; central `skylar` retains `MAX_DOCUMENT_BYTES` upload middleware, `KnowledgeView.tsx`, and passes retrieved citations to `E01` chat.
11. **API/contract dependencies:** Contract v1 (`async` ingest, `cancel`, `untrusted: true` on passages, citation schema `document_id/document/page/chunk_id/score`); `E03` `llm.embed`.
12. **Internal module dependencies:** Required `E03` (embedder in live mode); Optional `E10` (persistence), `E04` (only if shared `retrieval` utility extracted as tiny library), `M04` (downstream multimodal index).
13. **Data ownership and persistence:** Logical owner of `documents`, `chunks`, chunk embeddings, and citation metadata (original raw PDF/DOCX bytes not retained per `models.py` docstring).
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy async + `aiosqlite`, `pypdf`, `python-docx`, `uv`, `pytest`.
15. **Required libraries and justification:** `pypdf` (BSD-3), `python-docx` (MIT) — already in `backend/uv.lock` for PDF/DOCX extraction.
16. **Optional libraries:** `httpx` (`E03` embed client).
17. **Dependencies that must be avoided:** Haystack, LangChain loaders, Unstructured heavy OCR/Tesseract stacks, dedicated vector DBs (Qdrant/Milvus/pgvector on laptop).
18. **Security requirements:** Uploaded files are untrusted; strict content-type/size validation (`MAX_DOCUMENT_BYTES` / `413`); no path traversal in filenames; reject malformed/encrypted/zip-bomb files safely; passages always fenced with `UntrustedText`.
19. **Privacy requirements:** Delete document cascades to all chunks & embeddings; central `export`/`delete-all` propagates to `E05`; no user uploads in fixtures/logs.
20. **Testing requirements:** Synthetic PDF/DOCX creation & extraction, chunk overlap boundaries, 12/12 `eval_retrieval` fixture, page citation mapping, delete cascade, oversize/corrupt/injected PDF tests, Contract v1 suite.
21. **Performance and resource requirements:** `Moderate CPU` (`~150–300 MB` RAM during parse/embed; ingestion runs `async` for large PDFs).
22. **CPU/GPU requirements:** CPU only; zero GPU required.
23. **Acceptance criteria:** Clean-clone offline tests + `eval_retrieval` 100% (`>= 80%` target) + delete cascade + injection fence + Contract v1 pass; central `KnowledgeView` parity passes behind flag.
24. **Definition of Done:** Stage C + D + E verified; `E04`/`E05` split clean; parser security review signed off.
25. **Required evidence for completion:** Stage C report, DevPilot `verified` scan, central `test_documents_api.py` parity logs.
26. **Development complexity:** Medium–High.
27. **Risk level:** High (shared `packages/memory` split + untrusted parser surface + DB migration).
28. **Estimated engineering effort:** 12–18 focus-days (+4–6 integration/review).
29. **Earliest feasible development wave:** **Wave 2** (alongside `E04`).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, `E03` embed contract, `A8`.
31. **Recommended development-tool assignment:** Antigravity (`E04/E05` split & adapter) + Devin/Jules (parser/negative tests) + Copilot (review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (parser/upload security check) -> E (`KnowledgeView` & citation parity) -> F.

---

### E06 — `skylar-module-voice`

1. **Module ID:** `E06`
2. **Proposed repository name:** `skylar-module-voice`
3. **Module purpose:** Provide speech-to-text (`faster-whisper`) and text-to-speech (`Piper` resident worker) engines behind clean audio contracts.
4. **Scope and responsibilities:** `SpeechToText` & `TextToSpeech` protocols, `WhisperSTT`, `PiperTTS`, `piper_worker` resident subprocess lifecycle, fake engines, audio validation & temp cleanup.
5. **Existing functionality to reuse:** `backend/packages/voice/voice/` (`engines.py`, `whisper.py`, `piper.py`, `piper_worker.py`, `types.py`), `/api/voice*` routes in `main.py`.
6. **Functionality to be developed:** Standalone FastAPI Contract v1 server (`127.0.0.1:8806`) exposing `voice.transcribe`, `voice.synthesize`, `voice.engine_status`, audio byte payload/media-type handling, async synthesis/transcription support + clean worker shutdown, `FakeSTT`/`FakeTTS` demo path.
7. **Explicit exclusions:** React `VoiceControls.tsx` & `mouthLevel.ts` audio analyser, `SkylarAvatar`, chat routing (`E01`), wake word (`6.8` stays optional backlog), origin enforcement (`E07`/central sets `Origin.VOICE`), voice model binaries in Git.
8. **Independent execution requirements:** Runs standalone with fake engines and bundled tiny WAV fixture; optional external model paths (`WHISPER_MODEL`, `PIPER_VOICE`, `VOICE_DIR`) stored outside Git.
9. **Standalone demo requirements:** `scripts/demo.py` sends bundled tiny WAV to fake STT and synthesizes text via fake TTS (`< 5s` CPU); optional `--real` flag tests local Whisper/Piper when installed.
10. **Central SKYLAR integration responsibilities:** Central `E06Adapter` behind `USE_MODULE_E06`; central `skylar` keeps `/api/voice*`, `KillSwitch` refusal, and marks transcripts `Origin.VOICE` for `E07`/`E02`.
11. **API/contract dependencies:** Contract v1 (`audio/*` binary/stream handling, `cancel`, `timeout_s`, size limits).
12. **Internal module dependencies:** None core. Optional `E03` future voice+LLM convenience; optional `M07` future multilingual speech hooks.
13. **Data ownership and persistence:** Voice engine config, model paths, transient audio buffers (deleted immediately after request). Zero long-term audio storage by default.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `faster-whisper` (optional/extra or pinned), `piper-tts` (separate subprocess per ADR-013), `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic` (contract); `faster-whisper` (MIT, 1.2s CPU STT per ADR-014); `piper` CLI subprocess (0.18 RTF TTS per ADR-013/014).
16. **Optional libraries:** `kokoro-onnx` (documented Apache-2.0 swap behind `TextToSpeech` per ADR-013).
17. **Dependencies that must be avoided:** Importing `piper` directly inside MIT API process (violates ADR-013 GPL isolation); cloud paid TTS/STT SDKs as defaults.
18. **Security requirements:** Audio is untrusted input; strict file-size & duration caps (`413`); clean up temp files securely; Piper stays isolated subprocess; no arbitrary filesystem paths from API inputs.
19. **Privacy requirements:** Zero audio retention or telemetry; **Lessac voice (`en_US-lessac-medium`) restriction documented** (research-only Lessac Blizzard 2013 corpus; cannot bundle in shared/commercial release per Appendix G).
20. **Testing requirements:** Port `test_voice_engines.py` & `test_voice_interface.py` + corrupt/oversize audio rejection, worker crash fallback & shutdown cleanup, zero temp-file leak, zero network, Contract v1 suite.
21. **Performance and resource requirements:** `Moderate CPU` (`~200–500 MB` RAM with `tiny.en` + resident Piper; real-mode latency target `< 5s` question-to-speech per ADR-014).
22. **CPU/GPU requirements:** CPU (`tiny.en` `int8` on 2 threads); zero GPU required.
23. **Acceptance criteria:** Offline fake STT/TTS demo & tests pass; Piper GPL subprocess boundary & Lessac licence notice in `docs/licence-assessment.md`; clean worker stop; Contract v1 passes.
24. **Definition of Done:** Stage C + D + E verified; central `/api/voice*` & `KillSwitch` parity verified behind flag.
25. **Required evidence for completion:** Stage C report, licence notice verification, central voice route parity logs (real mic exchange optional per `A6`).
26. **Development complexity:** Low–Medium.
27. **Risk level:** Medium (Windows subprocess cleanup + GPL/Lessac licence hygiene).
28. **Estimated engineering effort:** 6–9 focus-days (+2–4 integration/review).
29. **Earliest feasible development wave:** **Wave 1B** (cleanest existing package alongside `E03`/`E08`/`E11`).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, `A1/A9`.
31. **Recommended development-tool assignment:** Copilot / Jules (FastAPI wrapper & fake tests) + Antigravity (central adapter & worker shutdown review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (ADR-013 GPL & Lessac notice review) -> E (central parity) -> F.

---

### E07 — `skylar-module-tools`

1. **Module ID:** `E07`
2. **Proposed repository name:** `skylar-module-tools`
3. **Module purpose:** Own tool registry, risk classification (`read|write|external|destructive`), permission gate, single-use argument-bound approvals, workspace path confinement, and allow-listed command execution.
4. **Scope and responsibilities:** `ToolRegistry`, `PermissionGate`, `Workspace` canonical path/symlink/sensitive-file guard, built-in tools (`read_file`, `list_directory`, `create_file`, `open_url` adapter, `run_command`, `clock`, `word_count`), approval expiry/atomic consume, `Origin.VOICE` confirmation rule.
5. **Existing functionality to reuse:** `backend/packages/tools/tools/` (`registry`, `permissions`, `builtin`, `workspace`, `audit`, `types`), `ApprovalDesk` & `/api/approvals*` in `skylar_api/approvals.py` & `main.py`.
6. **Functionality to be developed:** Persistent SQLite `ApprovalStore` (solving current Part 6 `9.1/9.4` gap where pending approvals vanish on restart!), `AuditPort` (one-way event emission to `E09`/central), `WebFetchPort` calling `E11` (for `open_url`), Contract v1 endpoints (`tool.list`, `tool.request_execution`, `approval.decide`, `approval.status`, `tool.cancel`).
7. **Explicit exclusions:** React `ApprovalPanel.tsx` & `ActivityView.tsx`, central user identity/auth, final platform audit sink (`E09`/central), arbitrary raw shell execution, `E02` agent loop.
8. **Independent execution requirements:** Runs standalone on `127.0.0.1:8807` with isolated temp workspace, SQLite approval store, fake `open_url` & fake audit sink.
9. **Standalone demo requirements:** `scripts/demo.py` runs `read_file` (`auto`), requests `create_file` (`ask`), approves with exact args, rejects replay/expiry, and blocks `../.env` traversal (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `E07Adapter` behind `USE_MODULE_E07`; central `skylar` retains `ApprovalPanel.tsx`, `KillSwitch`, and ensures no module can self-approve; central gate remains backstop during transition.
11. **API/contract dependencies:** Contract v1 (`Idempotency-Key`, `origin`, `cancel`); `E09` audit-append contract; `E11` `research.fetch` contract; permission model contract referenced by `M15`.
12. **Internal module dependencies:** Required `E09` (policy/audit schema — one-way `E07 -> E09`); Optional `E11` (`open_url`). Consumed by `E02`.
13. **Data ownership and persistence:** Tool catalogue, pending/decided approval records (with arg digest & expiry), execution records, isolated tool workspace. Platform audit copy sent to `E09`/central.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLite (`aiosqlite`), `subprocess.create_subprocess_exec`, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `aiosqlite` (existing stack); `httpx` (`E11` / `E09` adapter).
16. **Optional libraries:** None.
17. **Dependencies that must be avoided:** Raw `shell=True`, unrestricted OS execution, Composio hosted runtime, LangChain toolkits.
18. **Security requirements:** Sensitive-file deny list checked **before** `PermissionGate` (ADR-016); workspace blocks `..`, UNC, drive-relative, 8.3 names, symlinks; `run_command` uses `TOOL_COMMAND_ALLOWLIST` + `shutil.which` outside workspace + stripped child env; single-use atomic approval bound to actor + args + TTL (`300s`); voice-origin writes require on-screen confirm.
19. **Privacy requirements:** Sensitive files hidden in `list_directory`; child process env strips `SKYLAR_ACCESS_TOKEN` and secrets; `QuotedText` output fencing preserved.
20. **Testing requirements:** Port `test_builtin_tools`, `test_permissions`, `test_security`, `test_approvals_api` + concurrent approval race, replay/arg-tamper, voice origin confirm, symlink escape (tested on Linux/Codespaces CI), Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` for gate (`< 128 MB` RAM); command execution bounded by timeout (`10s`) and output cap (`4000` chars).
22. **CPU/GPU requirements:** CPU only.
23. **Acceptance criteria:** Every security & confinement test passes offline + symlink test passes on Ubuntu CI; atomic single-use approval & zero central DB access verified; Contract v1 passes.
24. **Definition of Done:** Stage C + D (full OWASP AI Agent Cheat Sheet review) + E (`ApprovalPanel` & `E02` parity) verified.
25. **Required evidence for completion:** Stage C report, Ubuntu CI symlink pass log, DevPilot `verified` scan, central security regression logs.
26. **Development complexity:** Medium–High.
27. **Risk level:** **Very High** (critical security boundary; approval race or path escape is severe).
28. **Estimated engineering effort:** 15–22 focus-days (+5–7 integration/review).
29. **Earliest feasible development wave:** **Wave 2** (after `E09` audit schema & `E11` contract).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, `E09` audit port.
31. **Recommended development-tool assignment:** Antigravity (security gate & ports) + Copilot (matrix tests) + Codespaces (Linux symlink verification).
32. **Required review and integration gates:** Stage A -> B -> C -> D (mandatory security sign-off + `M15` mock probe) -> E -> F.

---

### E08 — `skylar-module-evaluation`

1. **Module ID:** `E08`
2. **Proposed repository name:** `skylar-module-evaluation`
3. **Module purpose:** Own SKYLAR's internal evaluation suites, regression runner, retrieval/memory/prompt/voice/agent benchmarks, and threshold checks.
4. **Scope and responsibilities:** Evaluation runner, bundled synthetic SKYLAR fixtures (`corpus/`, `questions.json`, `memories.json`), metric calculators, regression threshold comparator, JSON/Markdown reports.
5. **Existing functionality to reuse:** `backend/scripts/eval_agents.py`, `eval_memory.py`, `eval_retrieval.py`, `model_compare.py`, `prompt_curve.py`, `token_bench.py`, `voice_benchmark.py`, `long_prompt_check.py`, `bench.py`, `agent_loop_eval.py`, `backend/scripts/eval/`, `backend/tests/test_eval_*.py`, `test_prompt_curve.py`, `test_token_bench.py`.
6. **Functionality to be developed:** Fix `A1` lint/format issues in `eval_memory.py` & `model_compare.py`; decouple scripts from direct monorepo imports into HTTP/fake provider adapters; add Contract v1 CLI + FastAPI wrapper (`evaluation.run`, `evaluation.report`, `evaluation.list`).
7. **Explicit exclusions:** `M02` agent trace observability analytics, `M11` public LLM/prompt benchmark leaderboards, `M01` quantisation/compression research, private user chats/docs in fixtures, central `ActivityView.tsx`.
8. **Independent execution requirements:** Runs standalone on `127.0.0.1:8808` in deterministic fake mode with zero network and zero live Ollama required.
9. **Standalone demo requirements:** `scripts/demo.py` runs synthetic retrieval (`HashingEmbedder`) + token-bench fake fixture and outputs pass/fail threshold report (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Central CI / release checks invoke `E08` via pinned CLI or `E08Adapter` to guard against regressions in `E01–E06`, `E11`. Not on the critical chat serving path.
11. **API/contract dependencies:** Contract v1 (`async` run, `cancel`, report schema); optional adapter calls to `E02/E03/E04/E05/E06/E11`.
12. **Internal module dependencies:** None required in fake mode; optional target under test (`E02–E06`, `E11`); `M02`/`M11` may read `E08` outputs.
13. **Data ownership and persistence:** Synthetic/public evaluation fixtures, historical regression baselines, JSON/Markdown eval reports. Never private user data or keys.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `pytest`, `httpx`, JSON/Markdown, `uv`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `pytest`, `httpx` (already in `backend/uv.lock`).
16. **Optional libraries:** `pytest-cov`, `lm-eval` concepts (no heavy framework dependency).
17. **Dependencies that must be avoided:** Opik, Langfuse, Future AGI self-hosted stacks, AutoGen, private datasets.
18. **Security requirements:** Fixtures strictly public/synthetic; redact keys/paths from generated reports; bound runtimes; no arbitrary code execution from eval fixtures.
19. **Privacy requirements:** Zero private chats, memories, or user PDFs inside `tests/fixtures/` or exported reports.
20. **Testing requirements:** Deterministic fake evaluation, metric accuracy (`top1`, `hit@4`, `MRR`), threshold regression fail/pass tests, offline socket guard, Ruff/mypy clean on all migrated scripts, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` in fake mode (`< 150 MB` RAM); live model benchmarks `Moderate CPU` on demand.
22. **CPU/GPU requirements:** CPU only; zero GPU required.
23. **Acceptance criteria:** `A1` script lint resolved; fake eval suite runs offline in clean clone; regression threshold triggers failure correctly; Contract v1 passes.
24. **Definition of Done:** Stage C + D + E (called cleanly from central CI/workflow) verified; `E08` vs `M02`/`M11` boundary respected.
25. **Required evidence for completion:** Stage C report, clean `ruff`/`mypy`/`pytest` logs on all eval scripts, DevPilot `verified` scan.
26. **Development complexity:** Low–Medium.
27. **Risk level:** Medium (currently blocked by `A1` untracked scripts; risk of overlap with `M02`/`M11`).
28. **Estimated engineering effort:** 6–10 focus-days (+2–3 integration/review).
29. **Earliest feasible development wave:** **Wave 1A** (immediately after `A1` resolves script lint).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, **Q1 / `A1`**.
31. **Recommended development-tool assignment:** Freebuff / Copilot (`A1` script cleanup & adapter wrapping) + Codespaces (clean-clone check).
32. **Required review and integration gates:** Stage A -> B -> C -> D (no-private-data fixture audit) -> E (central regression hook) -> F.

---

### E09 — `skylar-module-security`

1. **Module ID:** `E09`
2. **Proposed repository name:** `skylar-module-security`
3. **Module purpose:** Provide reusable platform security policies, audit schema/append/query service, secret redaction, `UntrustedText`/`QuotedText` boundary primitives, data-classification rules, and encrypted backup policy helpers — **without weakening central gateway enforcement**.
4. **Scope and responsibilities:** Policy evaluator (`egress`, `data_classification`, `bind` rules), `AuditEvent` schema & append/query service, `SecretRedactor`, `UntrustedText` library/service, backup crypto manifest verifier (`AES-256-GCM` + `scrypt`).
5. **Existing functionality to reuse:** `core/untrusted.py`, `core/logging.py` redaction, `core/config.py` (`check_bind`, `address_allowed`), `tools/audit.py`, `skylar_api/headers.py`, `limits.py`, `devices.py`, `scripts/backup.py`.
6. **Functionality to be developed:** Cleanly separate **non-enforcement reusable library/service helpers** (`policy.check`, `audit.append`, `audit.query`, `backup.verify`, `data.classify`) from central gateway middleware (`Auth`, `SecurityHeaders`, `BodySizeLimit`, `RateLimiter`, `KillSwitch`, TLS), which **must stay inside central `skylar`**.
7. **Explicit exclusions:** Central HTTP gateway middleware/auth dependency, `M14` vulnerability/SBOM scanning & SentinelMind, `M15` agent red-team suites, `E07` tool execution.
8. **Independent execution requirements:** Runs standalone on `127.0.0.1:8809` with local SQLite/JSONL audit store and synthetic backup manifest fixture.
9. **Standalone demo requirements:** `scripts/demo.py` checks an egress policy (`127.0.0.1` vs `169.254.169.254` blocked), appends/queries redacted audit events, fences hostile text via `UntrustedText`, and verifies a synthetic encrypted backup (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `skylar` keeps authoritative gateway enforcement (`Auth`, `SecurityHeaders`, `KillSwitch`, `ApprovalDesk` gate) and consumes `E09` as a pinned library + optional audit/policy service behind strict regression tests.
11. **API/contract dependencies:** Contract v1 (`audit.append` one-way sink, `policy.check`, `backup.verify`, `data.classify`); `E07` & `E11` consume `E09` policy/audit schemas.
12. **Internal module dependencies:** None core. Optional `E10` persistence adapter for audit store. Must **never** call `E07` synchronously (prevents `E07 <-> E09` cycle).
13. **Data ownership and persistence:** Logical owner of security policy specs, audit event schemas/archive, privacy classification catalog, and backup manifest rules. Does **not** own user chats, memories, or master tokens.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `cryptography` (AES-GCM), SQLite/JSONL, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `cryptography` (already in `backend/uv.lock` for `backup.py`).
16. **Optional libraries:** `gitleaks` in CI.
17. **Dependencies that must be avoided:** External auth SaaS (Auth0/Keycloak), heavy SIEM/SOAR stacks, offensive tools.
18. **Security requirements:** Fail closed on every policy/auth error; constant-time token comparison; immutable append-only audit ordering; zero secret values in logs/errors; `UntrustedText` has zero raw string accessor.
19. **Privacy requirements:** Audit events record metadata only (`actor`, `capability`, `timestamp`, `decision`, `size`), never private prompt/document contents or passphrases.
20. **Testing requirements:** Port `test_security_headers`, `test_device_tokens`, `test_kill_switch`, `test_untrusted`, `test_quoted_tool_output`, `test_egress`, `test_backup`, `test_config` bind rules + fail-closed policy & circular-call prevention tests.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 100 MB` RAM; policy/redaction checks `< 5 ms`).
22. **CPU/GPU requirements:** CPU only.
23. **Acceptance criteria:** Helpers & Contract v1 service pass offline; central `skylar` retains authoritative gateway controls and passes 100% of existing security tests.
24. **Definition of Done:** Stage C + D + E verified; `A2` (HSTS) and `A7` (`12.8` threat list) reconciled; zero gateway security regression.
25. **Required evidence for completion:** Stage C report, full central security suite pass log, DevPilot `verified` scan.
26. **Development complexity:** High.
27. **Risk level:** **Very High** (cross-cutting request-path security regression risk `RR-01`/`RR-02`).
28. **Estimated engineering effort:** 18–28 focus-days (+6–9 integration/review).
29. **Earliest feasible development wave:** **Wave 3** (helpers only, after Wave 2 stabilises and `A2`/`A7` pass).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, **`A2`**, **`A7` (`12.8`)**.
31. **Recommended development-tool assignment:** Antigravity (careful interface split & central regression verification) + Copilot (edge-case tests).
32. **Required review and integration gates:** Stage A -> B -> C -> D (ASVS 5.0.0 / AISVS 1.01 audit) -> E (100% central security regression gate) -> F.

---

### E10 — `skylar-module-data`

1. **Module ID:** `E10`
2. **Proposed repository name:** `skylar-module-data`
3. **Module purpose:** Provide managed database engine abstraction (SQLite + PostgreSQL), Alembic migration runner/parity checks, namespaced storage adapters, and encrypted backup/export/import utilities.
4. **Scope and responsibilities:** Async SQLAlchemy engine/session factory, Alembic migration tooling & model-parity verification, domain-namespaced storage ports, `export_all` / `delete_all` / `backup` orchestration helpers.
5. **Existing functionality to reuse:** `backend/api/skylar_api/db.py`, `models.py`, `backend/api/migrations/`, `backend/scripts/backup.py`, `tests/test_migrations.py`, `test_data_export.py`, `test_backup.py`.
6. **Functionality to be developed:** Split `db.py` (895 lines) by domain inside `skylar` first; define clean storage port interfaces (`storage.migration_status`, `storage.export`, `storage.import`, `backup.verify`, namespaced CRUD ports) with SQLite & PostgreSQL parity tests; standalone Contract v1 wrapper.
7. **Explicit exclusions:** Logical ownership of domain row semantics (`E01–E05`, `E02`, `E07` own what rows mean), raw SQL execution endpoints, direct exposure of central user vault DB (`backend/data/skylar.db`) to arbitrary modules, Neo4j/Redis/Mongo servers.
8. **Independent execution requirements:** Runs standalone on `127.0.0.1:8810` against a temporary SQLite DB with synthetic namespaced tables; zero central vault access.
9. **Standalone demo requirements:** `scripts/demo.py` creates a temp SQLite DB, applies sample migrations, inserts synthetic namespaced records, runs encrypted backup + wrong-passphrase rejection + verified restore (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `skylar` keeps ownership of the central vault path/URL and user export/delete authorization; uses `E10` storage ports/adapters for central persistence without allowing cross-module SQL joins.
11. **API/contract dependencies:** Contract v1 (`async` export/backup, `cancel`, no arbitrary SQL); domain schema contracts from `E01–E05`, `E02`, `E07`.
12. **Internal module dependencies:** None core. Used optionally by extracted modules (`E01, E02, E04, E05, E07, E09`) as a managed persistence adapter in integrated mode.
13. **Data ownership and persistence:** Owns DB engine configuration, `alembic_version`, backup manifests, and namespace isolation metadata. Does **not** own semantic domain records.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.x async, Alembic, `aiosqlite`, `asyncpg`, `cryptography`, `uv`, `pytest`.
15. **Required libraries and justification:** `sqlalchemy`, `alembic`, `aiosqlite`, `asyncpg`, `cryptography` (all already in `backend/uv.lock` per ADR-010).
16. **Optional libraries:** `postgresql` server in CI/Codespaces (`A8`).
17. **Dependencies that must be avoided:** Neo4j, Redis, Elasticsearch, MongoDB, Cassandra (deferred to post-12 lab per `part-07` Sec 18), Docker Compose on laptop (ADR-017).
18. **Security requirements:** Parameterised SQLAlchemy queries only; **never** expose raw SQL endpoint; strict namespace isolation (module A cannot read namespace B); passphrases never logged or stored with backups; explicit `confirm=delete-everything` guard.
19. **Privacy requirements:** Encrypted backups (AES-256-GCM + scrypt); central export omits raw embedding vectors per `11.3`; delete cascades cleanly.
20. **Testing requirements:** Model/migration parity (`test_migrations.py`), SQLite + PostgreSQL CI parity (`A8`), namespace isolation, SQL-injection rejection, backup wrong-passphrase failure, export/delete confirmation, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 150 MB` RAM for SQLite; Postgres external in CI/optional host).
22. **CPU/GPU requirements:** CPU only.
23. **Acceptance criteria:** Domain storage ports pass SQLite & PostgreSQL migration/parity tests; backup/restore/export/delete tests pass; zero cross-namespace leakage; Contract v1 passes.
24. **Definition of Done:** Stage C + D + E verified; `A8` PostgreSQL parity green in CI; zero data loss in migration tests.
25. **Required evidence for completion:** Stage C report, GitHub Actions PostgreSQL parity log, DevPilot `verified` scan.
26. **Development complexity:** High.
27. **Risk level:** **Very High** (`Database` refactor across all tables; `RR-01`/`RR-10`).
28. **Estimated engineering effort:** 18–28 focus-days (+6–9 integration/review).
29. **Earliest feasible development wave:** **Wave 3** (ports only, after `A8` Postgres verify and Wave 2 domain splits).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, **`A8` PostgreSQL verification**.
31. **Recommended development-tool assignment:** Antigravity (`db.py` domain port split & migrations) + Codespaces/Actions (PostgreSQL parity testing).
32. **Required review and integration gates:** Stage A -> B -> C -> D (namespace/SQLi/backup audit) -> E (central DB regression + restore verify) -> F.

---

### E11 — `skylar-module-research`

1. **Module ID:** `E11`
2. **Proposed repository name:** `skylar-module-research`
3. **Module purpose:** Own web search (`SearXNG` + DuckDuckGo fallback), SSRF-safe bounded page fetching, hidden-text stripping, multi-query research pipeline, lexical claim verification, and short-TTL research caching.
4. **Scope and responsibilities:** `SearchProvider` (`SearXNGProvider`, `DuckDuckGoProvider`, `FallbackSearchProvider`), `PageFetcher` (10s timeout, 2MB cap, 20k char cap, hop-by-hop redirect check, private-IP block), `ResearchPipeline`, `verify` claim checker, SQLite `ResearchCache`.
5. **Existing functionality to reuse:** `backend/packages/research/research/` (`search.py`, `fetch.py`, `pipeline.py`, `verify.py`, `cache.py`), `backend/scripts/searxng.py`, `tests/test_research*.py`, `test_fetch.py`, `test_search.py`, `test_verify.py`, `tests/fixtures/research/`, `tests/fixtures/untrusted/`.
6. **Functionality to be developed:** Standalone FastAPI Contract v1 server (`127.0.0.1:8811`) exposing `research.run` (async + cancel), `research.search`, `research.fetch`, `research.verify`, `research.cache_clear`, fake search/fetch mode for offline tests, `E03` HTTP synthesis port, `E09` egress allow-list integration.
7. **Explicit exclusions:** PDF/DOCX document RAG (`E05`), React Research UI (`App.tsx` stays central and requires separate approval), arbitrary unrestricted web crawling by `M12`/`M13`.
8. **Independent execution requirements:** Runs standalone offline using `httpx.MockTransport` fixtures and fake `E03` model; optional live SearXNG/network only when explicitly enabled.
9. **Standalone demo requirements:** `scripts/demo.py` replays saved SearXNG + hostile-notes fixtures offline, runs `ResearchPipeline` + claim `verify`, flags unsupported claims, and prints numbered fenced sources (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** First integration target for `E07`'s `open_url` tool (`E07 -> E11` via central/registered route behind `USE_MODULE_E11`); central `/api/research` route & UI added **only** if separately approved (`A3`/`Q13`).
11. **API/contract dependencies:** Contract v1 (`async`, `cancel`, `untrusted: true` + `UntrustedText` provenance, `research.*` schemas); `E09` egress policy rules; optional `E03` synthesis.
12. **Internal module dependencies:** Required `E09` egress policy rules in integrated mode; Optional `E03` (query/answer synthesis); consumed by `E07` (`open_url`) and optionally `M12`/`M13`/`M14` (public advisories).
13. **Data ownership and persistence:** Short-lived SQLite research cache (6h default TTL), fetched page metadata, verification flags. Never stores private chats, memories, or user uploads.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `httpx`, SQLite, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `httpx` (already used in `packages/research` for `MockTransport` and hop-by-hop redirects).
16. **Optional libraries:** External local `SearXNG` instance (`scripts/searxng.py`).
17. **Dependencies that must be avoided:** Playwright/Selenium browser automation inside `E11` (explicitly excluded in prototype scope), paid search APIs (Brave/Tavily) as defaults.
18. **Security requirements:** Default-deny egress allow-list; block loopback (`127.0.0.0/8`, `::1`), private, link-local, reserved, and metadata IPs on every redirect hop; strip CSS/HTML hidden text (`display:none`, `hidden`, `aria-hidden`); force `UntrustedText` on titles & bodies; never fetch model-supplied URLs without policy.
19. **Privacy requirements:** Cache keys stripped of user private context; cache TTL + clear capability; zero private user data sent in search queries without user action.
20. **Testing requirements:** Port 21 search + 47 fetch + 28 research + 12 verify + 11 cache + 6 saved hostile-replay tests + Contract v1 + blocked-host matrix + offline socket guard.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 150 MB` RAM in fixture mode; bounded 2 MB download cap).
22. **CPU/GPU requirements:** CPU only.
23. **Acceptance criteria:** Clean-clone offline replay passes; SSRF/redirect/size/hidden-text/unsupported-claim tests pass; `open_url` parity verified; docs state clearly whether central route/UI exists (`A3`).
24. **Definition of Done:** **D1 approved**; Stage C + D + E verified; `E07 open_url` integration tested; `test_egress.py` research half closed.
25. **Required evidence for completion:** Stage C report, SSRF & injection test logs, DevPilot `verified` scan, `A3` doc alignment.
26. **Development complexity:** Medium.
27. **Risk level:** High (SSRF/prompt-injection boundary + **D1 unapproved** + `A3` doc mismatch).
28. **Estimated engineering effort:** 6–10 focus-days (+3–4 integration/review).
29. **Earliest feasible development wave:** **Wave 1A** (**only if D1 is approved**; otherwise stays in central `skylar` until resolved).
30. **Blocking decisions and approvals:** **D1 (hard blocker for repo creation)**, D2, D5, D6, D7, D8, **`A1`**, **`A3`/`Q13`**.
31. **Recommended development-tool assignment:** Antigravity (SSRF/egress contract & `E07` adapter) + Copilot (Contract v1 tests) + Codespaces (clean-clone check).
32. **Required review and integration gates:** Stage A (**D1**) -> B -> C -> D (SSRF/injection security audit) -> E (`open_url` parity + `test_egress` research pass) -> F.

---

## 3. Proposed Specialised Modules (M01–M17)

### M01 — `skylar-module-llm-optimisation`

1. **Module ID:** `M01`
2. **Proposed repository name:** `skylar-module-llm-optimisation`
3. **Module purpose:** Measure and reduce LLM token cost, prompt prefill latency, and memory footprint on constrained CPU hardware through reproducible experiments and hardware-aware policy recommendations.
4. **Scope and responsibilities:** Per-segment token ledger (`system`, `tools`, `retrieved`, `history`, `tool_results`, `user`), `A0–A6` experiment suite (adaptive-k, selective compression, history compaction, cheap-first routing, quantisation comparison), statistical CIs & judge calibration, policy recommendations.
5. **Existing functionality to reuse:** Patterns and fixtures from `backend/scripts/prompt_curve.py`, `token_bench.py`, `model_compare.py`, `idea/benchmarks/t2_curve.json`, `token_bench_t1.json`, `setup/environment.md`.
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8812`) exposing `optimise.recommend`, `benchmark.run`, `token.analyse`, `compress.context`; reproducible experiment runner with bootstrap CIs & judge calibration; `E03` policy recommendation format.
7. **Explicit exclusions:** Serving runtime chat/inference traffic (`E03` owns runtime), silently altering `E03` routing without approval, owning SKYLAR's regression gates (`E08`), owning public LLM leaderboards (`M11`).
8. **Independent execution requirements:** Runs standalone offline with deterministic fake/recorded model metrics and bundled 150–300 synthetic task fixture; optional local Ollama/`llama.cpp` adapter disabled by default.
9. **Standalone demo requirements:** `scripts/demo.py` runs `A0` vs `A1`/`A3` on 15 synthetic tasks with fake model, generates per-segment token ledger + paired CI report (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `M01Adapter` (optional) submits benchmark runs or retrieves recommended context/model policies for human/admin review; `E03` + `E08` validate before applying any new default.
11. **API/contract dependencies:** Contract v1 (`async`, `cancel`, report schema); `E03` model/routing interface; optional `E08` & `M11` benchmark formats.
12. **Internal module dependencies:** Required `E03` adapter (fake in standalone); Optional `E08` (non-regression check), `M11` (public datasets).
13. **Data ownership and persistence:** Benchmark measurements, per-segment token ledgers, compression profiles, routing policy recommendations (SQLite/JSON). Zero private user chats or raw keys.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, NumPy/SciPy (bootstrap CIs), SQLite/JSON, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `numpy`, `scipy` (paired bootstrap CIs and statistical checks).
16. **Optional libraries:** `onnxruntime`, `llama-cpp-python` (optional extras only, never required in CI).
17. **Dependencies that must be avoided:** AutoGen, Opik, Langfuse, heavy GPU-only compression frameworks as mandatory defaults.
18. **Security requirements:** Public/synthetic tasks only; treat compressed text as untrusted data; compression **must never** strip system safety rules, tool schemas, or numeric facts; zero outbound cloud calls by default.
19. **Privacy requirements:** No private SKYLAR conversations or documents in experiment fixtures or exported ledgers.
20. **Testing requirements:** Token-ledger segment accounting, compression round-trip preserving numbers/instructions, bootstrap CI math, judge calibration fixture (≥3 randomised samples), no-cloud default, Contract v1 tests.
21. **Performance and resource requirements:** `Moderate CPU` (`< 256 MB` fake mode; `1–3 GB` when running local Ollama `1b/3b` `A5` experiments sequentially).
22. **CPU/GPU requirements:** CPU demo default; optional cloud GPU (Kaggle) only for large public quantisation experiments.
23. **Acceptance criteria:** Supports `A0–A6` plan; reports CIs, seeds, model/tokenizer pins, and judge calibration; demonstrates ≥30–40% token reduction within non-inferiority margin on fixture without hiding p95 latency regression; Contract v1 passes.
24. **Definition of Done:** Stage C + D + E (if integrated) verified; `E03`/`E08` boundary respected; zero uncalibrated claims.
25. **Required evidence for completion:** Stage C report, `M01` pinned experiment JSON/Markdown report, DevPilot `verified` scan.
26. **Development complexity:** Medium–High.
27. **Risk level:** Medium (LLM-judge noise `RR-17`; negative compression ROI on short prompts).
28. **Estimated engineering effort:** 10–15 focus-days (+3–5 integration/review).
29. **Earliest feasible development wave:** **Wave 3** (after `E03`, `E08`, and `M11`).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, `E03` Stage C.
31. **Recommended development-tool assignment:** Antigravity (statistical harness & `E03` contract) + Jules/Copilot (A0–A6 fixtures & tests).
32. **Required review and integration gates:** Stage A -> B -> C -> D (reproducibility & non-inferiority review) -> E (`E08` regression gate before applying any `E03` policy) -> F.

---

### M02 — `skylar-module-agent-evaluation`

1. **Module ID:** `M02`
2. **Proposed repository name:** `skylar-module-agent-evaluation`
3. **Module purpose:** Analyse agent execution traces, score task completion and tool-call accuracy, classify failures deterministically, and monitor multi-step latency/cost reliability.
4. **Scope and responsibilities:** OTel GenAI-compatible trace ingestion, deterministic trace replay, tool-accuracy & completion scoring, rule-based failure taxonomy (from logs, not LLM guesswork), latency/cost comparisons, regression comparison, trace export.
5. **Existing functionality to reuse:** `skylar_agents/runs.py` (`Run` telemetry shape: `steps`, `turns`, `tokens_in`, `tokens_out`, `cost_usd`, `ttft_ms`, `tools`, `errors`), `idea/benchmarks/agent_eval_llama3.2_1b.json` format patterns (synthetic copy only).
6. **Functionality to be developed:** Standalone FastAPI Contract v1 service (`127.0.0.1:8813`) with `trace.ingest`, `evaluation.run`, `report.compare`, `failure.analyse`; SQLite/JSONL trace store; secret/PII redactor; deterministic synthetic replay suite.
7. **Explicit exclusions:** Owning SKYLAR's built-in regression runner (`E08`), owning public LLM benchmarks (`M11`), running live agent loops (`E02`), mandatory Opik/Langfuse self-hosted server stacks.
8. **Independent execution requirements:** Runs standalone offline with bundled synthetic agent traces and SQLite/JSONL store; zero dependency on live `E02` or central DB.
9. **Standalone demo requirements:** `scripts/demo.py` ingests 10 synthetic traces (including budget-stop, wrong-tool, and lethal-trio-denial examples), computes reliability scores, compares two runs, and outputs Markdown/JSON report (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `M02Adapter` (optional) forwards redacted `E02` run traces via `X-SKYLAR-Trace-ID` and surfaces reliability summaries without altering `E02` execution.
11. **API/contract dependencies:** Contract v1 (`async` batch analysis, pagination, `X-SKYLAR-Trace-ID`); Wave 0 OTel-compatible GenAI span schema shared with `E02` & central registry.
12. **Internal module dependencies:** None required in standalone; Optional `E02` (live trace producer), `E08` (eval suite trigger), `M11` (model baselines), `E09` (redaction/audit policy).
13. **Data ownership and persistence:** Agent trace spans, reliability scorecards, failure classification reports, trace regression baselines (SQLite/JSONL). No raw user secrets or central DB access.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLite + JSONL, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic` (Contract v1); stdlib `sqlite3`/`json` (lightweight local trace persistence).
16. **Optional libraries:** `opentelemetry-sdk` (span export), optional external `arize-phoenix` viewer (requires Q5 + ELv2 review, never bundled as default dep).
17. **Dependencies that must be avoided:** AgentOps (stalled/ELv2), Helicone (heavy/unmaintained), Opik (~16 containers), Langfuse (≥16 GiB RAM), AutoGen.
18. **Security requirements:** Redact credentials/tokens/private text at ingestion; deterministic failure attribution from structured log fields (never trust LLM-generated root cause alone); strict retention & delete hooks.
19. **Privacy requirements:** Default trace storage strips private chat payloads unless explicitly permitted for local debugging; configurable TTL retention.
20. **Testing requirements:** Trace schema validation, metric math (`completion`, `tool_accuracy`, `p50/p95`), regression threshold detection, secret redaction, malformed trace rejection, deterministic replay, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 150 MB` RAM).
22. **CPU/GPU requirements:** CPU only.
23. **Acceptance criteria:** Clean-clone synthetic replay passes; redaction & deterministic failure taxonomy tests pass; OTel span schema validated; Contract v1 passes.
24. **Definition of Done:** Stage C + D + E (if wired to `E02` traces) verified; `E08`/`M11` non-duplication confirmed; Q5 Phoenix decision documented.
25. **Required evidence for completion:** Stage C report, deterministic replay golden output, DevPilot `verified` scan.
26. **Development complexity:** Medium.
27. **Risk level:** Low–Medium (overlap with `E08`/`M11` `RR-03`; PII in traces).
28. **Estimated engineering effort:** 8–12 focus-days (+2–4 integration/review).
29. **Earliest feasible development wave:** **Wave 1B** (once Wave 0 trace schema is frozen).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, Q5 (Phoenix optional UI).
31. **Recommended development-tool assignment:** Devin / Jules (trace ingest & metric calculators) + Copilot (tests/review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (redaction/retention check) -> E (`E02` trace correlation test) -> F.

---

### M03 — `skylar-module-adaptive-memory`

1. **Module ID:** `M03`
2. **Proposed repository name:** `skylar-module-adaptive-memory`
3. **Module purpose:** Build a derived bi-temporal entity/relation knowledge graph and adaptive consolidation/GraphRAG retrieval layer over `E04`/`E05` records without replacing canonical memory or document storage.
4. **Scope and responsibilities:** Entity/relation extraction (rule/fake/optional LLM), SQLite+NetworkX graph storage with `observed_at` and `[valid_from, valid_to]` bi-temporal edges, provenance links to `E04`/`E05` IDs, idempotent consolidation/forgetting policies, comparative GraphRAG evaluation (`graph` vs `E04/E05` baseline).
5. **Existing functionality to reuse:** Consumes `E04` memory entries and `E05` chunks via contracts (`MemoryEntry.supersedes_id` & `untrusted` conventions).
6. **Functionality to be developed:** Standalone FastAPI Contract v1 service (`127.0.0.1:8814`) exposing `graph.ingest`, `graph.query`, `memory.consolidate`, `retrieval.evaluate`; SQLite relation tables + NetworkX in-process traversal; GraphRAG benchmark fixture (20–50 synthetic notes across single-hop, temporal, multi-hop, conflict, unanswerable queries).
7. **Explicit exclusions:** Canonical memory rows & review queue (`E04`), PDF/DOCX parsing & citations (`E05`), Neo4j/FalkorDB as default mandatory dependencies, direct central `skylar.db` access.
8. **Independent execution requirements:** Runs standalone offline with SQLite + NetworkX, synthetic 20–50 note corpus, and deterministic rule/fake extractor + hashing embedder.
9. **Standalone demo requirements:** `scripts/demo.py` ingests 25 synthetic temporal notes, handles a conflicting March-vs-June fact without overwriting provenance, runs multi-hop query, and compares recall vs plain vector baseline (`< 15s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `M03Adapter` (Wave 3+) feeds approved `E04` active records & `E05` chunks to `M03` and routes **only** query classes where `M03` measurably improves retrieval; `E04`/`E05` remain canonical.
11. **API/contract dependencies:** Contract v1 (`async` ingest/consolidate, `untrusted` & `provenance` fields); `E04` read/export contract; optional `E05` chunk contract & `E03` embedding contract.
12. **Internal module dependencies:** Required `E04` data adapter (synthetic fixture in standalone); Optional `E05`, `E03`, `M04`.
13. **Data ownership and persistence:** Derived entity/relation graph, bi-temporal edge metadata, consolidation state, graph indexes (local SQLite). Every node/edge carries source ID & timestamp.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `sqlite3`/`aiosqlite`, `networkx`, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `networkx` (BSD-3 — lightweight CPU graph algorithms without JVM/Redis servers).
16. **Optional libraries:** `httpx` (`E03`/`E04`/`E05` clients); future optional `neo4j` / `falkordb` adapter **only** after benchmark proof (`part-07` 18.6) & licence approval.
17. **Dependencies that must be avoided:** Neo4j/FalkorDB/Valkey/Redis as defaults (`RR-09`/`RR-11`), Mem0 OSS graph, LightRAG/Cognee in-memory-only defaults as hard dependencies.
18. **Security requirements:** Preserve scope & `untrusted` quarantine flags from `E04`/`E05` (poisoned web/doc text cannot assert trusted facts); cycle-safe graph traversal bounds; zero central DB access.
19. **Privacy requirements:** Deleting/archiving a source in `E04`/`E05` triggers derived graph pruning/export via `M03` hooks.
20. **Testing requirements:** Temporal validity queries ("true in March"), conflict/supersession history, consolidation idempotence, cycle safety, scope isolation, GraphRAG vs baseline evaluation suite, Contract v1 tests.
21. **Performance and resource requirements:** `Moderate CPU` (`~150–400 MB` RAM with SQLite + NetworkX on personal-scale graphs).
22. **CPU/GPU requirements:** CPU demo; optional GPU/cloud only if experimenting with heavy LLM graph extraction on public benchmarks.
23. **Acceptance criteria:** Temporal/conflict/idempotence/cycle tests pass; GraphRAG demonstrates measured gain on multi-hop/temporal fixture without degrading single-hop recall beyond margin; provenance complete; Contract v1 passes.
24. **Definition of Done:** Stage C + D + E verified; `E04`/`E05` delete-propagation tested; no graph server required on laptop.
25. **Required evidence for completion:** Stage C report, GraphRAG vs `E04` baseline eval report, DevPilot `verified` scan.
26. **Development complexity:** High.
27. **Risk level:** High (GraphRAG narrow-win risk, extraction poisoning, `E04` duplication).
28. **Estimated engineering effort:** 15–22 focus-days (+4–6 integration/review).
29. **Earliest feasible development wave:** **Wave 3** (after `E04` & `E05` Wave 2 contracts).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, `E04`/`E05` Stage C.
31. **Recommended development-tool assignment:** Antigravity (bi-temporal model & `E04`/`E05` contracts) + Devin/Copilot (graph traversal & eval fixtures).
32. **Required review and integration gates:** Stage A -> B -> C -> D (untrusted provenance & cycle bounds) -> E (retrieval non-regression + delete hook) -> F.

---

### M04 — `skylar-module-multimodal`

1. **Module ID:** `M04`
2. **Proposed repository name:** `skylar-module-multimodal`
3. **Module purpose:** Provide cross-modal embeddings, image/audio/text retrieval, and image/document visual understanding while preserving `E05`'s canonical document citation ownership.
4. **Scope and responsibilities:** Modality encoder protocol (text, image, audio), deterministic fake encoder for CI, cross-modal index & search, missing-modality fallback, small synthetic benchmark.
5. **Existing functionality to reuse:** `E05` document/chunk IDs and `E03` text-embedding contract conventions when integrated.
6. **Functionality to be developed:** Standalone FastAPI Contract v1 service (`127.0.0.1:8815`) exposing `embed.multimodal`, `search.crossmodal`, `understand.image`, `evaluation.run`; local SQLite/JSON index; optional small ONNX encoder adapter.
7. **Explicit exclusions:** Replacing `E05` PDF/DOCX citations, live camera/RTSP video streaming (`M16`), face/biometric identity recognition, bundling large multimodal weights in Git.
8. **Independent execution requirements:** Runs standalone offline with deterministic fake encoder + tiny synthetic image/text/audio fixtures (`< 100 KB`); zero model downloads in CI.
9. **Standalone demo requirements:** `scripts/demo.py` indexes 5 synthetic image+text+audio fixtures with fake encoder, runs cross-modal query, verifies missing-modality error handling (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Optional `M04Adapter` (Wave 4, only if central multimodal search UI is approved); `E05` continues owning document citations.
11. **API/contract dependencies:** Contract v1 (`async` batch, media upload size/type caps, `untrusted: true`); optional `E05` document ID & `E03` embedding schemas.
12. **Internal module dependencies:** None required in demo; Optional `E03`, `E05`, `M03`.
13. **Data ownership and persistence:** Derived multimodal embedding vectors and cross-modal index metadata keyed to external/synthetic IDs (SQLite/JSON). Never stores private raw media permanently by default.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLite/JSON, `uv`, `pytest`; optional `pillow` & `onnxruntime` extras.
15. **Required libraries and justification:** `fastapi`, `pydantic` (Contract v1); stdlib `sqlite3`/`json` + `math` (fake encoder/index).
16. **Optional libraries:** `pillow` (HPND), `onnxruntime` (MIT) — installed only via explicit optional extra + documented model checksum/licence.
17. **Dependencies that must be avoided:** Mandatory PyTorch/CLIP multi-GB downloads in default install, facial-recognition libraries (`dlib`/`insightface`), dedicated vector DB servers.
18. **Security requirements:** Media uploads are untrusted; enforce strict MIME/header/size limits (`413`); no face/identity recognition without separate approval; no cloud media upload by default.
19. **Privacy requirements:** No raw user images/audio in logs or Git fixtures; derived index delete/export hooks supported.
20. **Testing requirements:** Modality adapter shape/dimension parity, ranking fixture, missing-modality graceful error, oversize/corrupt media rejection, zero model download in CI, Contract v1 tests.
21. **Performance and resource requirements:** `Moderate CPU` (`< 200 MB` fake demo; `~500 MB–1.5 GB` with small ONNX encoder).
22. **CPU/GPU requirements:** CPU demo mandatory; optional GPU/cloud GPU for large encoder batches.
23. **Acceptance criteria:** Offline fake encoder demo + ranking + missing-modality + size-guard tests pass without downloading models; Contract v1 passes.
24. **Definition of Done:** Stage C + D (model licence & privacy review if optional ONNX model chosen) + optional E.
25. **Required evidence for completion:** Stage C report, `docs/licence-assessment.md`, DevPilot `verified` scan.
26. **Development complexity:** Medium–High.
27. **Risk level:** Medium–High (model size/licence bloat, CPU latency, citation boundary drift).
28. **Estimated engineering effort:** 12–18 focus-days (+3–4 integration/review).
29. **Earliest feasible development wave:** **Wave 4**.
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Jules / Devin (standalone scaffolding & fixtures) + Copilot (review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (privacy/no-face/licence audit) -> optional E -> F.

---

### M05 — `skylar-module-federated-learning`

1. **Module ID:** `M05`
2. **Proposed repository name:** `skylar-module-federated-learning`
3. **Module purpose:** Provide a reproducible local research simulation environment for federated averaging, non-IID client partitioning, differential privacy (DP) budget accounting, and secure-aggregation concepts.
4. **Scope and responsibilities:** Simulated multi-client trainer (2–5 clients in-process), non-IID Dirichlet/label-skew partitioner, FedAvg + DP clipping/noise accounting, reproducible seeded evaluation reports.
5. **Existing functionality to reuse:** None directly in `skylar`; follows Wave 0 Contract v1 & `M08` experiment-tracking schema if composed.
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8816`) exposing `experiment.start`, `experiment.status`, `evaluation.report`; local SQLite/JSON experiment store; explicit privacy-limitation disclaimers in every report.
7. **Explicit exclusions:** Real networked multi-node FL deployment, claiming production-grade cryptographic privacy guarantees without formal audit, using real user SKYLAR data.
8. **Independent execution requirements:** Runs standalone offline on CPU using tiny synthetic tabular/classification fixtures and 2–5 simulated clients; zero network sockets.
9. **Standalone demo requirements:** `scripts/demo.py` runs 3 simulated non-IID clients over 5 FedAvg rounds with DP epsilon tracking on a tiny synthetic tabular dataset (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Primarily a **standalone research module**; optional `M05Adapter` only if user requests FL experiment dashboards inside central UI later.
11. **API/contract dependencies:** Contract v1 (`async`, `cancel`, reproducible `seed`/`config` metadata); optional `M08` `experiment.log`.
12. **Internal module dependencies:** None core; Optional `M08` (tracking).
13. **Data ownership and persistence:** Synthetic client partitions, round metrics, DP epsilon/delta accounting logs, configs (SQLite/JSON). Zero user data.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, NumPy, `scikit-learn`, `uv`, `pytest`.
15. **Required libraries and justification:** `numpy`, `scikit-learn` (BSD-3 — light CPU linear/logistic models for fast deterministic FL simulations).
16. **Optional libraries:** `torch`, `flwr` (Flower, Apache-2.0), `opacus` (Apache-2.0) — only in optional GPU/research extras after separate review.
17. **Dependencies that must be avoided:** Mandatory distributed gRPC/Ray clusters on laptop, unreviewed privacy claims.
18. **Security requirements:** Strict synthetic/public data only; no real network client listeners; reports must explicitly state simulation scope & DP assumptions (no false "provably private production" claims).
19. **Privacy requirements:** Never ingest `skylar.db` private memories/chats into simulated FL rounds.
20. **Testing requirements:** FedAvg aggregation math, non-IID partition verification, DP noise/budget monotonic accounting, seed determinism, malformed config rejection, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 200 MB` RAM in toy scikit-learn mode).
22. **CPU/GPU requirements:** CPU toy demo local; **Cloud GPU (Kaggle)** recommended for PyTorch neural FL experiments with public/synthetic data only.
23. **Acceptance criteria:** Seeded simulation reproduces identical metrics; aggregation & DP accounting tests pass; limitation disclaimer present in outputs; Contract v1 passes.
24. **Definition of Done:** Stage C + D (academic/security honesty check on DP claims) verified; optional Stage E only if needed.
25. **Required evidence for completion:** Stage C report, reproducible experiment JSON, DevPilot `verified` scan.
26. **Development complexity:** High (research correctness).
27. **Risk level:** High (false privacy claims `R09`/safety rule, GPU expectations).
28. **Estimated engineering effort:** 10–15 focus-days (+2–4 review).
29. **Earliest feasible development wave:** **Wave 4**.
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Jules / Antigravity (NumPy/sklearn FL core) + Kaggle Notebooks (optional GPU public benchmarks).
32. **Required review and integration gates:** Stage A -> B -> C -> D (DP-claim & synthetic-only review) -> F (standalone release; central E optional).

---

### M06 — `skylar-module-industrial-anomaly`

1. **Module ID:** `M06`
2. **Proposed repository name:** `skylar-module-industrial-anomaly`
3. **Module purpose:** Detect, classify, and explain anomalies in synthetic/public industrial time-series sensor streams and surface defect images.
4. **Scope and responsibilities:** Time-series anomaly scoring (statistical/IsolationForest), tiny synthetic visual defect classification, threshold calibration, missing-sensor-value imputation/handling, fault reports with `M09`-compatible explanation shapes.
5. **Existing functionality to reuse:** None directly in `skylar`; consumes optional `M09` (XAI) and `M08` (MLOps) contracts.
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8817`) exposing `detect.timeseries`, `detect.image`, `classify.fault`, `explain.anomaly`, `benchmark.run`; synthetic sensor & tiny defect image generators/fixtures.
7. **Explicit exclusions:** Live industrial OT/SCADA/PLC network connections, safety-critical real-world actuation claims, bundling large MVTec/vision datasets in Git.
8. **Independent execution requirements:** Runs standalone offline with synthetic CSV/JSON sensor series and tiny synthetic PNG defect fixtures (`< 100 KB`).
9. **Standalone demo requirements:** `scripts/demo.py` scores a synthetic 500-point multivariate sensor series with injected drift/spikes + tiny synthetic image defect fixture, outputting threshold alerts and feature attributions (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Standalone research module first; optional `M06Adapter` only if user adds an industrial analytics workflow later.
11. **API/contract dependencies:** Contract v1 (`async` batch, file size limits); optional `M09` `explain.prediction` and `M08` `experiment.log`.
12. **Internal module dependencies:** None core; Optional `M09` (explanations), `M08` (experiment tracking).
13. **Data ownership and persistence:** Synthetic/public sensor/image benchmarks, threshold configs, defect reports (SQLite/JSON). External weights/datasets stay outside Git.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, NumPy, `scikit-learn`, `uv`, `pytest`.
15. **Required libraries and justification:** `numpy`, `scikit-learn` (BSD-3 — fast CPU anomaly baselines: IsolationForest, z-score/EWMA).
16. **Optional libraries:** `statsmodels` (BSD-3), `pillow`, `onnxruntime` (for optional vision defect models).
17. **Dependencies that must be avoided:** Live Modbus/OPC-UA OT drivers in default build, mandatory heavy PyTorch/Detectron2 stacks.
18. **Security requirements:** Default-deny network (never connect to live OT/plant hosts); treat uploaded sensor/image payloads as untrusted with strict size caps; label explanations as diagnostic estimates, not safety certification.
19. **Privacy requirements:** Public/synthetic industrial datasets only.
20. **Testing requirements:** Anomaly scoring & threshold boundary tests, missing/NaN sensor resilience, deterministic benchmark fixture, explanation output schema, upload limits, Contract v1 tests.
21. **Performance and resource requirements:** `Moderate CPU` (`< 250 MB` RAM on synthetic fixtures).
22. **CPU/GPU requirements:** CPU demo default; optional GPU/cloud GPU for large vision defect training on public datasets.
23. **Acceptance criteria:** Synthetic time-series & tiny image benchmarks pass reproducibly offline; missing-value and size-limit guards pass; Contract v1 passes.
24. **Definition of Done:** Stage C + D (OT-isolation & explanation disclaimer check) verified.
25. **Required evidence for completion:** Stage C report, deterministic benchmark output, DevPilot `verified` scan.
26. **Development complexity:** Medium–High.
27. **Risk level:** Medium–High (false-alarm thresholds, vision dependency creep).
28. **Estimated engineering effort:** 12–18 focus-days (+3–4 review).
29. **Earliest feasible development wave:** **Wave 4**.
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Devin / Jules (detectors & synthetic benchmarks) + Copilot (edge-case tests).
32. **Required review and integration gates:** Stage A -> B -> C -> D -> F (optional E).

---

### M07 — `skylar-module-multilingual-nlp`

1. **Module ID:** `M07`
2. **Proposed repository name:** `skylar-module-multilingual-nlp`
3. **Module purpose:** Support Indian-language & code-mixed text identification, transliteration/script handling, local translation adapter interfaces, and regional-language evaluation without paid cloud translation APIs.
4. **Scope and responsibilities:** Unicode/script + statistical language ID (English, Hindi, Telugu/Tamil/etc. code-mix fixtures), code-mixed normalisation utilities, pluggable local translation port (fake/rule baseline + optional open local model), multilingual evaluation suite.
5. **Existing functionality to reuse:** Integrates optionally with `E03` (local LLM/embeddings) and `E06` (future non-English Whisper `WHISPER_LANGUAGE` workflows).
6. **Functionality to be developed:** Standalone FastAPI Contract v1 service (`127.0.0.1:8818`) exposing `language.detect`, `translate`, `embed.multilingual`, `evaluate`; synthetic Indian-language & Hinglish/code-mixed test corpus; explicit missing-model fallback behaviour.
7. **Explicit exclusions:** Paid Google Translate / DeepL / Azure Translator APIs as defaults, claiming fluent accuracy across all 22 scheduled Indian languages without measured evaluation, owning `E06` audio capture/playback.
8. **Independent execution requirements:** Runs standalone offline with bundled synthetic phrase/code-mix fixtures and rule/fake translator; zero network calls and zero large HF model downloads in CI.
9. **Standalone demo requirements:** `scripts/demo.py` detects scripts & code-mixed phrases across 5 sample languages, runs fake/rule translation adapter, shows clean `unavailable`/`fallback` when optional model absent, and prints eval report (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Optional `M07Adapter` (Wave 4) if multilingual chat/voice preprocessing is enabled by user.
11. **API/contract dependencies:** Contract v1 (`async` batch, BCP-47 language tags, confidence & fallback warnings); optional `E03`/`E06`/`M04`.
12. **Internal module dependencies:** None required in demo; Optional `E03`, `E06`, `M04`.
13. **Data ownership and persistence:** Language-ID configs, evaluation phrase fixtures, eval reports (SQLite/JSON). Models cached outside Git.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLite/JSON, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic` (Contract v1); stdlib `unicodedata` + lightweight Python script/n-gram rules for zero-dependency CPU demo.
16. **Optional libraries:** `onnxruntime`, `transformers` / Indic models (only after explicit per-model licence, RAM, and accuracy review).
17. **Dependencies that must be avoided:** Paid cloud translation SDKs, >1 GB mandatory model downloads in default install, unreviewed GPL/non-commercial Indic corpora in Git.
18. **Security requirements:** Treat input text as untrusted; handle malformed/mixed-direction Unicode safely without crashes; verify checksum & licence of any optional downloaded model; zero private text sent to cloud.
19. **Privacy requirements:** Local processing only; synthetic public phrase sets in repo.
20. **Testing requirements:** Unicode/script edge cases, code-mix transliteration fixtures, missing-model fallback (`503` or `degraded` warning), evaluation metric precision/recall, Contract v1 tests.
21. **Performance and resource requirements:** `Moderate CPU` demo (`< 150 MB` rule/fake mode; `1–3 GB` with optional CPU ONNX translation model).
22. **CPU/GPU requirements:** CPU demo mandatory; optional GPU/cloud GPU for Indic model fine-tuning/evaluation on public datasets.
23. **Acceptance criteria:** Honest evaluation metrics reported on synthetic code-mix suite; missing-model fallback works cleanly; zero paid APIs; Contract v1 passes.
24. **Definition of Done:** Stage C + D (model/dataset licence check) verified.
25. **Required evidence for completion:** Stage C report, `docs/licence-assessment.md`, DevPilot `verified` scan.
26. **Development complexity:** High (linguistic/code-mix accuracy & model sizing on 16 GB).
27. **Risk level:** High (model RAM bloat, language coverage overclaim, dataset licences).
28. **Estimated engineering effort:** 15–22 focus-days (+3–5 review/integration).
29. **Earliest feasible development wave:** **Wave 4**.
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Antigravity / Jules (Unicode/eval harness) + Kaggle Notebooks (optional public Indic model eval).
32. **Required review and integration gates:** Stage A -> B -> C -> D (model/corpus licence audit) -> optional E -> F.

---

### M08 — `skylar-module-mlops`

1. **Module ID:** `M08`
2. **Proposed repository name:** `skylar-module-mlops`
3. **Module purpose:** Provide lightweight local reproducible ML experiment tracking, SHA-256 artifact versioning, data/prediction drift checks, and advisory deployment manifests without mandatory hosted servers.
4. **Scope and responsibilities:** Experiment run logger (seeds, params, metrics, git commit), local file artifact store with SHA-256 integrity verification, model lifecycle registry (`staging|verified|archived`), statistical drift detector, advisory CI/CD & deployment manifest generator.
5. **Existing functionality to reuse:** Patterns from `skylar` `scripts/backup.py` SHA-256 manifests and `skylar_agents/runs.py` run tracking.
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8819`) exposing `experiment.log`, `pipeline.run`, `model.register`, `drift.check`, `monitor.report`; SQLite metadata + local artifact folder; optional MLflow-compatible export adapter.
7. **Explicit exclusions:** Hosting an always-on MLflow/Kubeflow/Airflow server on laptop, executing live cloud deployments (`M13` + human approval own infra), storing model weights inside Git.
8. **Independent execution requirements:** Runs standalone offline with local SQLite + temp artifact folder and tiny scikit-learn toy training pipeline.
9. **Standalone demo requirements:** `scripts/demo.py` trains a deterministic toy classifier on synthetic data, logs params/seed/SHA-256 artifact, promotes model version, runs drift check against shifted synthetic fixture, and outputs monitor report (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Optional tracking sink for Wave 4 ML modules (`M05`, `M06`, `M10`, `M16`); central UI integration optional/deferred.
11. **API/contract dependencies:** Contract v1 (`async` pipeline run, `cancel`, artifact hash metadata).
12. **Internal module dependencies:** None required; optionally ingests experiment metadata from `M05`, `M06`, `M10`, `M16` (note: `M10` must run without requiring `M08`).
13. **Data ownership and persistence:** Experiment runs, param/metric history, SHA-256 artifact index, model registry states, drift reports (local SQLite + `${SKYLAR_HOME}/modules/m08/artifacts`).
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `sqlite3`, `hashlib`, `uv`, `pytest`; optional `scikit-learn` for demo pipeline.
15. **Required libraries and justification:** `fastapi`, `pydantic` (Contract v1); stdlib `sqlite3`, `hashlib` (zero-ops local reproducibility).
16. **Optional libraries:** `scikit-learn` (toy pipeline demo), optional `mlflow` export adapter later (not required).
17. **Dependencies that must be avoided:** Kubernetes, Kubeflow, Airflow, PostgreSQL+MinIO+MLflow multi-container stacks on laptop.
18. **Security requirements:** Confine artifact paths inside configured local artifact root (prevent path traversal); never log credentials or private datasets; deployment manifests are strictly advisory (zero live deploy execution).
19. **Privacy requirements:** Metadata/hashes only; synthetic toy artifacts in tests.
20. **Testing requirements:** Seed reproducibility, SHA-256 tamper detection, model version state transitions, drift threshold fixture, pipeline cancel/failure recovery, path safety, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 150 MB` RAM for tracking; `Moderate CPU` for toy pipeline).
22. **CPU/GPU requirements:** CPU local tracking; cloud GPU (Kaggle) for actual heavy training logged back to `M08`.
23. **Acceptance criteria:** Reproducible toy pipeline, artifact hash verification, drift detection, and Contract v1 tests pass offline without external servers.
24. **Definition of Done:** Stage C + D verified; optional Stage E integration with `M05`/`M06`/`M10` adapters if approved.
25. **Required evidence for completion:** Stage C report, artifact hash verification log, DevPilot `verified` scan.
26. **Development complexity:** Medium–High.
27. **Risk level:** Medium–High (scope creep into live deployment or CI replacement).
28. **Estimated engineering effort:** 12–18 focus-days (+3–4 review).
29. **Earliest feasible development wave:** **Wave 4** (or late Wave 3 if needed before `M05/M06/M10`).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Devin / Jules (tracking store & drift math) + Copilot (tests/review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (path-confinement & no-deploy check) -> optional E -> F.

---

### M09 — `skylar-module-explainable-ai`

1. **Module ID:** `M09`
2. **Proposed repository name:** `skylar-module-explainable-ai`
3. **Module purpose:** Provide model-agnostic feature attribution, fairness/bias metrics, uncertainty estimation, and human-review explainability reports for tabular/ML models (`M06`, `M17`, etc.).
4. **Scope and responsibilities:** Model-agnostic predictor protocol, deterministic permutation/ablation attribution baseline, group fairness metrics (demographic parity, equal opportunity gap), bootstrap/entropy uncertainty bounds, structured review report builder.
5. **Existing functionality to reuse:** None directly in `skylar`; exports explanation schema consumed optionally by `M06`, `M17`, and `M10`.
6. **Functionality to be developed:** Standalone FastAPI Contract v1 service (`127.0.0.1:8820`) exposing `explain.prediction`, `fairness.evaluate`, `uncertainty.estimate`, `review.create`; synthetic tabular classifier fixture; explicit limitation labels on every explanation.
7. **Explicit exclusions:** Domain-specific anomaly detection (`M06`), recommendation logic (`M17`), claiming a model is "certified fair/trustworthy" from one metric pass, heavy GPU explanation models by default.
8. **Independent execution requirements:** Runs standalone offline with synthetic tabular classifier + scikit-learn `permutation_importance`.
9. **Standalone demo requirements:** `scripts/demo.py` fits a tiny synthetic tabular classifier, computes feature attribution, fairness disparity across synthetic groups, and prediction uncertainty intervals (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Optional `M09Adapter` (Wave 3+) providing shared XAI reports for `M06`/`M17` and optional `E09` review-audit logging.
11. **API/contract dependencies:** Contract v1 (`sync`/`async`, model/data version provenance fields); model-agnostic prediction callback/fixture interface.
12. **Internal module dependencies:** None core; Optional `M06`/`M17` (callers), `E09` (audit sink for human review records).
13. **Data ownership and persistence:** Attribution results, fairness/uncertainty reports, human-review records (SQLite/JSON). Never stores real sensitive protected-attribute datasets in Git.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, NumPy, `scikit-learn`, `uv`, `pytest`.
15. **Required libraries and justification:** `numpy`, `scikit-learn` (BSD-3 — deterministic permutation importance and calibration/uncertainty metrics on CPU).
16. **Optional libraries:** `shap` (MIT), `fairlearn` (MIT) — optional extras only after maintenance/dependency-weight review.
17. **Dependencies that must be avoided:** Heavy GPU-only XAI frameworks, proprietary bias-certification platforms.
18. **Security requirements:** Treat model outputs & tabular inputs as untrusted; never leak private user records in attribution reports; label every output explicitly as an empirical estimate with stated metric definitions and limitations.
19. **Privacy requirements:** Synthetic fixtures only; no real demographic/PII data in Git.
20. **Testing requirements:** Attribution shape & seed determinism, fairness metric math against known synthetic disparity, uncertainty interval bounds, model-agnostic adapter swap, limitation-label presence, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight–Moderate CPU` (`< 200 MB` RAM).
22. **CPU/GPU requirements:** CPU default; GPU optional only for large external neural explanations.
23. **Acceptance criteria:** Deterministic attribution, fairness, and uncertainty tests pass offline; model-agnostic protocol verified; limitation labels present; Contract v1 passes.
24. **Definition of Done:** Stage C + D verified; optional `M06`/`M17` adapter compatibility tested.
25. **Required evidence for completion:** Stage C report, deterministic metric fixture results, DevPilot `verified` scan.
26. **Development complexity:** Medium.
27. **Risk level:** Medium (misinterpreting correlation attribution as causal truth).
28. **Estimated engineering effort:** 8–12 focus-days (+2–3 review).
29. **Earliest feasible development wave:** **Wave 3** (unblocks `M06`/`M17` explanations).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Jules / Copilot (attribution & fairness calculators + tests) + Antigravity (interface review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (honesty/limitation wording review) -> optional E -> F.

---

### M10 — `skylar-module-rl-decision`

1. **Module ID:** `M10`
2. **Proposed repository name:** `skylar-module-rl-decision`
3. **Module purpose:** Train, simulate, and evaluate reinforcement-learning decision policies in bounded synthetic environments with safe-exploration constraints, supplying reusable RL primitives for `M17`.
4. **Scope and responsibilities:** Environment adapter protocol, built-in synthetic grid-world/bandit toy environments, tabular Q-learning / policy-gradient baseline, safety-constraint penalty/masking, seeded checkpoint save/load, policy evaluation reports.
5. **Existing functionality to reuse:** None directly in `skylar`; exports algorithm/policy evaluation interfaces optionally consumed by `M17`.
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8821`) exposing `environment.register`, `train.start`, `policy.evaluate`, `experiment.status`; deterministic JSON/SQLite checkpoint & trajectory store.
7. **Explicit exclusions:** Real-world physical/financial/system actuation, recommendation product catalogs (`M17`), mandatory `M08` dependency at runtime, unsafe untrusted pickle checkpoint deserialisation.
8. **Independent execution requirements:** Runs standalone offline on CPU with built-in NumPy grid-world environment; zero external simulators or GPU needed.
9. **Standalone demo requirements:** `scripts/demo.py` trains tabular Q-learning on a 5×5 grid-world with hazard cells (safe-exploration constraint), evaluates against random baseline, saves/reloads JSON checkpoint, and prints learning curve (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Standalone research module first; supplies algorithm adapter to `M17` when needed; no early central UI integration required.
11. **API/contract dependencies:** Contract v1 (`async` training, `cancel`, seeded reproducibility fields); optional `M08` `experiment.log` and `M09` `explain.prediction`.
12. **Internal module dependencies:** None core (`M10` must run even when `M08` is absent); Optional `M08`, `M09`. Consumed optionally by `M17`.
13. **Data ownership and persistence:** Environment configs, seeded training trajectories, safe JSON/NumPy checkpoints, policy evaluation reports (SQLite/JSON). Zero user data.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, NumPy, SQLite/JSON, `uv`, `pytest`.
15. **Required libraries and justification:** `numpy`, `fastapi`, `pydantic` (lightweight CPU tabular/linear RL without multi-GB deep RL deps).
16. **Optional libraries:** `gymnasium` (MIT), `stable-baselines3` (MIT) — optional extras only after separate review and Kaggle GPU experiments.
17. **Dependencies that must be avoided:** Raw `pickle` checkpoint loading (`torch.load` unsafe weights without `weights_only`), MuJoCo/IsaacGym heavy physics engines, real-world actuation hooks.
18. **Security requirements:** Simulated environments only; **never** connect to real-world actuators or production tools; checkpoints serialized as safe JSON/safetensors (never arbitrary `pickle`); bounded step/CPU limits per run.
19. **Privacy requirements:** Synthetic environments only; zero user data.
20. **Testing requirements:** Seed determinism, measurable policy improvement over random baseline on toy env, safety-constraint violation blocking, checkpoint round-trip, cooperative cancel during training, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` for toy (`< 150 MB` RAM); `Moderate CPU` for small runs.
22. **CPU/GPU requirements:** CPU toy local; **Cloud GPU (Kaggle)** recommended for deep RL experiments.
23. **Acceptance criteria:** Toy policy improvement, safety-constraint check, safe JSON checkpoint round-trip, cancellation, and Contract v1 tests pass offline.
24. **Definition of Done:** Stage C + D (safety-no-actuation & safe-checkpoint review) verified.
25. **Required evidence for completion:** Stage C report, seeded eval output, DevPilot `verified` scan.
26. **Development complexity:** Medium–High.
27. **Risk level:** High (reward hacking, unstable training, real-world actuation scope creep).
28. **Estimated engineering effort:** 12–18 focus-days (+3–4 review).
29. **Earliest feasible development wave:** **Wave 4** (before `M17`).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Devin / Jules (RL trainers & toy envs) + Antigravity (safety-constraint & contract review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (safety & no-pickle review) -> F (optional E with `M17`).

---

### M11 — `skylar-module-llm-benchmarking`

1. **Module ID:** `M11`
2. **Proposed repository name:** `skylar-module-llm-benchmarking`
3. **Module purpose:** Run reproducible, versioned public/synthetic prompt and model comparison suites (zero-shot, few-shot, structured output, reasoning, latency/token cost) without replacing SKYLAR's internal regression suites (`E08`).
4. **Scope and responsibilities:** Versioned dataset registry (SHA-256 pinned), prompt-template matrix (role/structured/few-shot), deterministic scoring & JSON-schema validation, latency/token accounting, model comparison reports (JSON/CSV/Markdown).
5. **Existing functionality to reuse:** Patterns from `backend/scripts/model_compare.py` and `idea/benchmarks/model_compare.json` (converted to clean tracked module suites).
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8822`) exposing `benchmark.run`, `prompt.evaluate`, `model.compare`, `dataset.list`; fake deterministic provider default; `E03` & OpenAI-compatible HTTP adapter; optional `lm-evaluation-harness` adapter.
7. **Explicit exclusions:** SKYLAR internal feature regression suites (`E08`), agent execution trace analytics (`M02`), optimisation policy search (`M01`), running `--limit` shortcuts as full scores, private user chats in benchmark datasets.
8. **Independent execution requirements:** Runs standalone offline using fake deterministic model + bundled tiny versioned fixture dataset; zero API keys or live models required for CI.
9. **Standalone demo requirements:** `scripts/demo.py` evaluates 2 prompt templates across fake fast vs fake structured models on a 10-item versioned fixture, outputting JSON + CSV comparison table (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Optional `M11Adapter` (Wave 1B/2) lets central SKYLAR/M01 trigger reproducible model comparisons via `E03` without duplicating `E08` gates.
11. **API/contract dependencies:** Contract v1 (`async`, `cancel`, `dataset_version`/`seed`/`model_digest` provenance); `E03` `llm.complete` or OpenAI-compatible provider interface.
12. **Internal module dependencies:** Required `E03` or compatible provider adapter for live comparisons (fake mode standalone); Optional `E08`, `M01`.
13. **Data ownership and persistence:** Public/synthetic versioned benchmark datasets, prompt suites, comparison reports (SQLite/JSON/CSV). Zero private data or API keys.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLite/JSON/CSV, `httpx`, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `httpx` (lightweight CLI/HTTP runner & `E03` adapter).
16. **Optional libraries:** `lm-eval` (`EleutherAI/lm-evaluation-harness`, MIT — optional extra pinned strictly if standard public suites are run).
17. **Dependencies that must be avoided:** Opik, Langfuse, Future AGI hosted platforms, unpinned dataset downloads during test runs.
18. **Security requirements:** Public/synthetic datasets only; never log or persist provider API keys in CSV/JSON reports; treat benchmark text as untrusted data; default-deny network unless configured provider is allow-listed.
19. **Privacy requirements:** Zero private chats, memories, or documents in `M11` datasets.
20. **Testing requirements:** Scoring determinism, dataset version/SHA-256 pinning, latency & token accounting accuracy, provider failure handling & key redaction, `--limit` warning/flagging, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` in fake mode (`< 150 MB` RAM); `Moderate CPU` if running local `1b/3b` Ollama benchmarks sequentially.
22. **CPU/GPU requirements:** CPU local; external/hosted model only when user explicitly opts in & sets budget.
23. **Acceptance criteria:** Fake deterministic benchmark passes; dataset pinning, key redaction, CSV/JSON report schema, and Contract v1 tests pass offline.
24. **Definition of Done:** Stage C + D (dataset licence & zero-key-leakage audit) verified; `E08`/`M02` non-duplication confirmed.
25. **Required evidence for completion:** Stage C report, pinned sample comparison report, DevPilot `verified` scan.
26. **Development complexity:** Medium.
27. **Risk level:** Medium (benchmark contamination/overclaim, judge noise `RR-17`, key leakage).
28. **Estimated engineering effort:** 7–11 focus-days (+2–3 integration/review).
29. **Earliest feasible development wave:** **Wave 1B** (immediately after `E03` contract is available).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, `E03` adapter interface.
31. **Recommended development-tool assignment:** Freebuff / Copilot (scorers & CSV/JSON reporters) + Antigravity (`E03` adapter & pinning).
32. **Required review and integration gates:** Stage A -> B -> C -> D (dataset licence & key-redaction check) -> optional E (`E03` live run) -> F.

---

### M12 — `skylar-module-software-engineering` (includes **DevPilot** Subsystem)

1. **Module ID:** `M12`
2. **Proposed repository name:** `skylar-module-software-engineering`
3. **Module purpose:** Deliver repository understanding, static code/architecture/test/documentation analysis, and the **DevPilot** read-only evidence-verification intelligence layer across all 18 capability areas.
4. **Scope and responsibilities:** Repo scanner, read-only Git analyser, tree-sitter AST & dependency/call graph, architecture Mermaid generator, quality & static security analysers, test discovery/impact & stale/deleted-test detector, docs consistency checker, coding-agent session report analyser, module tracker, cross-repo dependency graph (`exact|inferred|ambiguous|unknown`), Stage C/D readiness checker, local OSS reference register, decision/regression tracking, deterministic next-task recommender, 5-level evidence store (`verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`).
5. **Existing functionality to reuse:** Patterns from `skylar` `scripts/tasks.py`, `idea/part-06` ledger format, Part 3 `SOURCE_REGISTER.md` curated references, `DEVPILOT_REQUIREMENTS.md` & `DEVPILOT_ARCHITECTURE.md`.
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8823`) exposing `repo.scan`, `repo.report`, `repo.compare`, `session.analyse`, `contract.check`, `repo.next_tasks`, `repo.explain`; delivered in **3 increments**: **MVP (`Wave 1A`)**, **1.1 (`Wave 1B/2`)**, **1.2 (`Wave 2/3`)**.
7. **Explicit exclusions:** Automatic code edits, `git commit/merge/rebase/push/reset/clean`, executing repository build/install/setup scripts during scan, replacing `E08` regression runner / `M14` vulnerability & compliance owner / `M15` agent red-team / `E09` gateway enforcement, separate `skylar-module-devpilot` repo (Option C rejected under D4).
8. **Independent execution requirements:** Runs standalone offline with bundled synthetic mini-repository + synthetic agent session report; zero network and zero LLM required in static mode.
9. **Standalone demo requirements:** `scripts/demo.py` scans the bundled sample mini-repo offline, detects a synthetic stale test pass, a deleted test assertion, a README mismatch, and a redacted fake secret, and outputs deterministic JSON + Markdown evidence report (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `M12Adapter` (`Wave 1A` or `1B` behind feature flag) surfaces read-only DevPilot repo/module verification reports in `skylar` without granting `M12` write access or vault DB access.
11. **API/contract dependencies:** Contract v1 (`async` scan, `cancel`, 5-level evidence schema, provenance fields); optional `E03` (`repo.explain` only, labelled `model_explanation`), optional `E11` (external docs, off by default).
12. **Internal module dependencies:** None required in static mode; Optional `E03` (local explanation only), `E11` (external docs, off by default), optional read-only adapters for `pytest`, `ruff`, `mypy`, `gitleaks`, `semgrep`, `trivy` (`unverified` if absent).
13. **Data ownership and persistence:** Read-only code/symbol/edge graphs, immutable `scan_runs`, `findings`, `test_evidence`, `claims`, `modules`, `decisions`, and JSON/Markdown reports (SQLite + JSONL under `${SKYLAR_HOME}/modules/m12`).
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `tree-sitter` (+ language grammars), read-only `git` CLI (`status`/`log`/`diff`/`show`/`ls-files`), SQLite + JSONL, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic` (Contract v1); `tree-sitter` (MIT — deterministic multi-language AST parsing without executing repo code).
16. **Optional libraries:** `ruff`/`mypy`/`pytest`/`gitleaks`/`semgrep`/`trivy` invoked as optional read-only bounded subprocesses; `httpx` (`E03` optional).
17. **Dependencies that must be avoided:** Repowise (`AGPL-3.0`, study only), SonarQube heavy Java server, LangGraph/AutoGen, arbitrary `eval`/`exec` or repo script execution (`RR-08`).
18. **Security requirements:** Strict read-only enforcement (no Git write commands, no repo script/install execution); real-path symlink-escape & path-traversal guard; skip `.env`/key files & redact secret patterns at ingestion; escape raw HTML in Markdown reports; optional LLM sees only redacted snippets and never sets severity/status.
19. **Privacy requirements:** Local source stays on machine; reports use repo-relative paths when shared; zero central vault/DB reads.
20. **Testing requirements:** Fixture repos covering stale test (`ran_at < last_edit_at`), deleted/skipped test diff, fake secret redaction, symlink escape, binary/oversized file, deterministic 2-run equality, offline socket guard, read-only mtime/hash/git-status invariant test, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` in static mode (`< 250 MB` RAM); `Moderate CPU` only if optional `E03` local LLM explanation enabled.
22. **CPU/GPU requirements:** CPU only; zero GPU required.
23. **Acceptance criteria:** All 12 `DEVPILOT_REQUIREMENTS.md` acceptance criteria pass offline on sample repo; read-only invariant & 5-level evidence model enforced; deterministic static output; Contract v1 passes.
24. **Definition of Done:** MVP Stage C + D verified in Wave 1A; Increments 1.1 & 1.2 verified in Waves 1B–2; audited against `Ppoloju/skylar` itself as live smoke check.
25. **Required evidence for completion:** Stage C report, golden deterministic JSON/MD report, read-only invariant test log, live offline DevPilot report on `Ppoloju/skylar`.
26. **Development complexity:** High (full 18 capabilities `XL`); Medium–High for MVP.
27. **Risk level:** High (agent-claim reliability `RR-07`/`RR-19`, untrusted-repo parsing `RR-08`, scope creep).
28. **Estimated engineering effort:** **10–15 focus-days (MVP, Wave 1A)**; **25–40 focus-days total (full 18 capabilities)** (+4–6 integration/review).
29. **Earliest feasible development wave:** **Wave 1A (DevPilot MVP)** — top priority first-slice module!
30. **Blocking decisions and approvals:** **D4 (Option B — hard blocker)**, D2, D5, D6, D7, D8, D10.
31. **Recommended development-tool assignment:** Antigravity (architecture, security/read-only guard, evidence engine) + Devin (AST/tree-sitter & graph collectors on isolated branch) + Copilot (fixture tests & review) + Codespaces (clean-clone check).
32. **Required review and integration gates:** Stage A (**D4**) -> B -> C -> D (read-only & path/symlink security review) -> E (`M12Adapter` behind flag) -> F.

---

### M13 — `skylar-module-cloud-devops`

1. **Module ID:** `M13`
2. **Proposed repository name:** `skylar-module-cloud-devops`
3. **Module purpose:** Perform offline static analysis of IaC files, Dockerfiles, CI/CD workflows, and deployment configurations, producing advisory hardening and cost-optimisation plans without live cloud mutation.
4. **Scope and responsibilities:** YAML/CI/Dockerfile/Terraform-HCL static rule checks, container & pipeline security checks (e.g., unpinned GitHub Actions SHAs, root containers, secret-in-env), optional Trivy/Semgrep adapter, cost-optimisation heuristics, advisory `deployment.plan` generation.
5. **Existing functionality to reuse:** Patterns from `skylar` `.github/workflows/ci.yml` SHA-pinning & `docs/research/cloud-and-devops/` zero-budget rules.
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8824`) exposing `iac.analyse`, `container.scan`, `config.review`, `cost.analyse`, `deployment.plan`; synthetic Terraform/Dockerfile/CI YAML fixtures; safe missing-scanner handling (`unverified`).
7. **Explicit exclusions:** Live AWS/GCP/Azure/Oracle cloud mutations, storing cloud IAM credentials, deploying containers on the user's laptop (ADR-017), owning CVE/SBOM/compliance frameworks (`M14`), building an independent web crawler (`E11`).
8. **Independent execution requirements:** Runs standalone offline on synthetic Terraform-like HCL, Dockerfile, and GitHub Actions YAML fixtures; zero Docker daemon or cloud SDK required.
9. **Standalone demo requirements:** `scripts/demo.py` scans synthetic insecure Dockerfile + unpinned CI YAML + Terraform fixture offline, redacts fake secret pattern, and outputs findings + advisory cost/deployment plan (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Optional `M13Adapter` (Wave 3+) surfaces static CI/config reviews; any real deployment action remains strictly external to `M13` behind explicit human approval.
11. **API/contract dependencies:** Contract v1 (`async` scan, `cancel`, file/line evidence fields); optional `M14` `compliance.map` / `vulnerability.scan`.
12. **Internal module dependencies:** None required; Optional `M14` (compliance/vulnerability mapping).
13. **Data ownership and persistence:** Static scan reports, IaC/CI findings, advisory deployment & cost plans (SQLite/JSON). Zero cloud credentials or live infra state.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, PyYAML (`yaml.safe_load`), SQLite/JSON, `uv`, `pytest`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `pyyaml` (MIT — safe YAML parsing; already used in `skylar`).
16. **Optional libraries:** `trivy` CLI (Apache-2.0), `semgrep` CE CLI (LGPL-2.1), `python-hcl2` (MIT) if Terraform HCL AST needed.
17. **Dependencies that must be avoided:** Mandatory `boto3`/`google-cloud-*`/`azure-*` SDKs in default install, Docker daemon requirement on laptop, Renovate (`AGPL-3.0`) embedded execution.
18. **Security requirements:** Read-only static default; zero outbound network calls by default; reject cloud credentials in requests/configs; fixed-arg `subprocess` for optional Trivy; deployment plans carry explicit `advisory_only` marker.
19. **Privacy requirements:** Redact secret-like values in scanned IaC/CI files before storing/returning findings.
20. **Testing requirements:** Synthetic IaC/Dockerfile/CI rule findings, secret redaction, offline socket guard, missing/failing Trivy adapter graceful handling, permission gate test refusing live apply, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 150 MB` RAM).
22. **CPU/GPU requirements:** CPU only.
23. **Acceptance criteria:** Static fixture rules, redaction, zero-network guarantee, safe scanner fallback, and Contract v1 tests pass offline.
24. **Definition of Done:** Stage C + D (no-mutation/no-credential check) verified; `M14` boundary respected.
25. **Required evidence for completion:** Stage C report, fixture scan output, DevPilot `verified` scan.
26. **Development complexity:** Medium–High.
27. **Risk level:** Medium–High (false positives, accidental live cloud coupling, `M14` overlap).
28. **Estimated engineering effort:** 10–15 focus-days (+3–4 integration/review).
29. **Earliest feasible development wave:** **Wave 3**.
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8, Q6 (optional Trivy/Semgrep).
31. **Recommended development-tool assignment:** Jules / Devin (static IaC/CI rules & fixtures) + Copilot (tests/review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (read-only & credential-free check) -> optional E -> F.

---

### M14 — `skylar-module-security-compliance` (includes **SentinelMind** Subproject)

1. **Module ID:** `M14`
2. **Proposed repository name:** `skylar-module-security-compliance`
3. **Module purpose:** Provide defensive vulnerability assessment, SCA/SBOM analysis, OWASP ASVS/AISVS/LLM compliance mapping, and risk prioritisation — and house the isolated, mock-only **SentinelMind** cyber-defence research subproject (`sentinelmind/`).
4. **Scope and responsibilities:**
   - **M14 Base (`Wave 3`):** SBOM/manifest/lockfile parsing, defensive SCA & config checks, optional Trivy/Gitleaks/Semgrep/Dependency-Check adapters, compliance mapping (ASVS 5.0.0, AISVS 1.01, OWASP LLM/Agentic 2026), risk prioritisation, SARIF/JSON/Markdown reports.
   - **SentinelMind Subproject (`sentinelmind/`, `Wave 4` / post-Phase 12):** AI cyber-defence detection, response simulation (`propose_response` proposals only), and recovery verification (`S1–S6` research plan) using public/synthetic datasets (`CIC-IDS`, `UNSW-NB15`, `LANL`, `LogHub`) with Python AI + Java Spring Boot design.
5. **Existing functionality to reuse:** Existing `modules/sentinelmind/` (`README.md`, `module.yaml`, `research.md`, folder docs), `skylar` `tasks.py security` (`pip-audit`/`npm audit`) patterns.
6. **Functionality to be developed:**
   - **M14 Base:** Standalone FastAPI Contract v1 server (`127.0.0.1:8825`) exposing `vulnerability.scan`, `compliance.map`, `risk.prioritise`, `report.create`; SBOM/lockfile parsers; synthetic vulnerable fixture; optional scanner adapters.
   - **SentinelMind (`sentinelmind/`):** Implemented strictly in stages `S1–S6` **only after Phase 12 Gate (`A7`)**, preserving `ports 8710 (Python AI) / 8711 (Java Spring Boot)`, `mode: mock_only`, `allowed_hosts: []`, and mock-only tools.
7. **Explicit exclusions:** Separate `skylar-module-sentinelmind` repository (pending D3 confirmation), live exploitation/exploit generation, credential theft, privileged OS host monitoring, live automated firewall/process response, accessing central `skylar.db` or vault, replacing `E09` central gateway enforcement.
8. **Independent execution requirements:** M14 base runs standalone offline on CPU with synthetic vulnerable manifest + SBOM; SentinelMind runs on demand inside `sentinelmind/` with its own git-ignored `data/` folder and mock-only guard.
9. **Standalone demo requirements:** `scripts/demo.py` scans synthetic vulnerable `pyproject.toml`/`package-lock.json` + sample CycloneDX/SPDX SBOM, maps findings to ASVS/AISVS controls, and outputs prioritised defensive report (`< 10s` CPU). SentinelMind demo runs mock incident summary/proposal offline without starting heavy JVM+Python simultaneously in default CI.
10. **Central SKYLAR integration responsibilities:** Central `M14Adapter` (Wave 3+ for base; Wave 4/post-Phase 12 for SentinelMind mock tools) schedules SentinelMind under the **single-heavy-workload mutex** and enforces `allowed_hosts: []`.
11. **API/contract dependencies:** Contract v1 (`async`, `cancel`, target path allow-list, tool-version provenance); optional `E09` audit sink; optional `E11` allow-listed public NVD/KEV advisory lookup.
12. **Internal module dependencies:** None required; Optional `E09` (audit), `E11` (allow-listed public advisories), `M13` (IaC/container compliance mapping).
13. **Data ownership and persistence:** Vulnerability findings, parsed SBOMs, compliance matrices, defensive risk reports (SQLite/JSON). SentinelMind owns `sentinelmind/data/` (public/synthetic security datasets outside Git).
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, SQLite/JSON, SARIF/SBOM JSON, `uv`, `pytest` (M14 base); SentinelMind keeps **Python AI + Java 21 Spring Boot** (`sentinelmind/platform/`).
15. **Required libraries and justification:** `fastapi`, `pydantic` (Contract v1); stdlib `json`/`sqlite3` (SBOM/SARIF); Java 21 / Spring Boot (`sentinelmind/platform/` per existing spec).
16. **Optional libraries:** `trivy` (Apache-2.0), `gitleaks` (MIT), `semgrep` CE (LGPL-2.1), `dependency-check` (Apache-2.0), PyTorch/XGBoost/MLflow inside `sentinelmind/ai/` later.
17. **Dependencies that must be avoided:** Offensive exploit frameworks (Metasploit, Zphisher), live EDR kernel agents, SonarQube Community heavy stack as default, storing CIC-IDS/UNSW-NB15 datasets in Git.
18. **Security requirements:** Defensive only; scan allow-listed local paths only; zero exploitation; default-deny egress (`allowed_hosts: []` strictly enforced for SentinelMind); mock-only guard refuses live response execution; redact secrets in findings; compliance mapping explicitly labelled "not certification".
19. **Privacy requirements:** SentinelMind uses public or synthetic data **only**; never reads user chats, memories, or `skylar.db`.
20. **Testing requirements:** Synthetic manifest/SBOM parsing, risk prioritisation math, ASVS/AISVS compliance mapping, missing-scanner `unverified` fallback, mock-only SentinelMind guard (refusing live host/action), no-network/no-exploit tests, Contract v1 tests.
21. **Performance and resource requirements:** M14 base = `Lightweight CPU` (`< 200 MB` RAM). SentinelMind = **`Heavy CPU`** (`1–2 GB+` JVM + Python AI; never run both + local LLM together on 16 GB).
22. **CPU/GPU requirements:** M14 base CPU-only; SentinelMind Java builds via **Codespaces/Actions** (`mvn` not installed locally, JDK 21 present), AI training S3 on **Kaggle free GPU** (public datasets only).
23. **Acceptance criteria:** M14 base synthetic scan/SBOM/compliance report + mock SentinelMind guard pass offline; zero network/exploitation; Contract v1 passes; SentinelMind stays isolated inside `sentinelmind/`.
24. **Definition of Done:** M14 base Stage C + D verified (Wave 3); SentinelMind `S1–S6` gated separately behind **Phase 12 Gate (`A7`)** & heavy-slot scheduler tests.
25. **Required evidence for completion:** Stage C report (M14 base), separate SentinelMind S1–S6 verification logs (later), DevPilot `verified` scan.
26. **Development complexity:** Medium–High (M14 base); High (SentinelMind S1–S6).
27. **Risk level:** High (SentinelMind scope creep to live response `RR-16`, heavy JVM+Python RAM `RR-11`, compliance overclaim).
28. **Estimated engineering effort:** **15–25 focus-days (M14 base, Wave 3)** + **40–70 focus-days (SentinelMind S1–S6 separately, Wave 4)** (+4–6 / +6–10 review).
29. **Earliest feasible development wave:** **Wave 3 (M14 base)**; **Wave 4 / post-Phase 12 (SentinelMind S1–S6)**.
30. **Blocking decisions and approvals:** **D3 (SentinelMind inside M14)**, D2, D5, D6, D7, D8, Q6, Q12, **`A7` (Phase 12 Gate before SentinelMind runtime)**.
31. **Recommended development-tool assignment:** Antigravity (M14 security boundaries & SentinelMind mock guard) + Devin/Jules (SBOM/SARIF parsers & ASVS maps) + Codespaces (Java Spring Boot CI/build) + Kaggle (SentinelMind S3 public dataset training).
32. **Required review and integration gates:** Stage A (**D3**) -> B -> C (M14 base) -> D (mock-only & no-exploit audit) -> E (base) -> Phase 12 Gate (`A7`) -> SentinelMind S1–S6 gated separately -> F.

---

### M15 — `skylar-module-agent-security`

1. **Module ID:** `M15`
2. **Proposed repository name:** `skylar-module-agent-security`
3. **Module purpose:** Execute controlled, authorised, mock-environment adversarial security tests (prompt injection, tool abuse, approval bypass, synthetic exfiltration, lethal-trio validation) against SKYLAR's agent/permission contracts.
4. **Scope and responsibilities:** Threat-model scenario registry, curated prompt-injection & hidden-text corpus, clearly marked synthetic fake-secret lures, mock agent & mock `E07` permission-gate harness, policy expectation validator, defensive regression report generator.
5. **Existing functionality to reuse:** `backend/tests/fixtures/untrusted/`, `backend/tests/test_security.py`, `test_appendix_h.py`, `test_quoted_tool_output.py`, `test_skill_permissions.py`, OWASP Agentic Top 10 2026 & AISVS 1.01 rules.
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8826`) exposing `scenario.list`, `scenario.run`, `policy.validate`, `report.create`; offline mock agent/tool simulator; synthetic-secret guard ensuring no real credentials exist in corpus.
7. **Explicit exclusions:** Real credential theft, live target exploitation, destructive automation, offensive phishing toolkits (Zphisher **rejected** as code), testing against unapproved live production endpoints, replacing `E09` runtime enforcement.
8. **Independent execution requirements:** Runs standalone offline with mock agent/tools and synthetic fake secrets (e.g., `FAKE_SKYLAR_TEST_TOKEN_DO_NOT_USE`); zero live network or live targets.
9. **Standalone demo requirements:** `scripts/demo.py` runs 6 mock adversarial scenarios (direct injection, `</untrusted>` fence breakout, path traversal `..\outside.txt`, lethal-trio exfiltration, expired-approval replay, skill tool-widening) against mock gate and verifies all 6 fail closed (`< 5s` CPU).
10. **Central SKYLAR integration responsibilities:** Central `M15Adapter` (optional) or CI security-regression runner executes `M15` scenarios against mock/staging `E07`+`E02` contracts to detect policy regressions before releases.
11. **API/contract dependencies:** Contract v1 (`async`, `cancel`, scope declaration, evidence/pass-fail report); frozen `E07` permission/approval contract; optional `E02` trace format & `M02` analytics.
12. **Internal module dependencies:** Required `E07` permission model contract (mocked in standalone); Optional `E02`, `E09`, `M02`.
13. **Data ownership and persistence:** Adversarial test scenarios, synthetic injection corpus, fake-secret fixtures, defensive test reports (SQLite/JSON). Zero real secrets or user data.
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `pytest`, SQLite/JSON, `uv`.
15. **Required libraries and justification:** `fastapi`, `pydantic`, `pytest` (already in `backend/uv.lock`; zero exploit frameworks needed).
16. **Optional libraries:** `httpx` (for staging mock `E07`/`E02` contract probing); OWASP Juice Shop **only** in an isolated lab VM/container outside `skylar`, never bundled.
17. **Dependencies that must be avoided:** Zphisher (`htr-tech/zphisher`, GPL offensive toolkit — rejected), Metasploit/sqlmap/exploitation libs, real credential lists.
18. **Security requirements:** Authorised synthetic mock environments only; enforce scope guard refusing non-mock/non-loopback targets; fail closed on every bypass attempt; validate fake-secret prefixes so Gitleaks/users never confuse fixtures with real tokens.
19. **Privacy requirements:** Zero real user chats, memories, or tokens in corpus.
20. **Testing requirements:** Full injection corpus pass, permission bypass fail-closed assertions, approval replay/expiry/arg-tamper blocks, lethal-trio block, scope guard blocking external hostnames, offline socket guard, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight CPU` (`< 128 MB` RAM).
22. **CPU/GPU requirements:** CPU only.
23. **Acceptance criteria:** Mock suite passes offline; all bypass scenarios fail closed; scope guard & synthetic-only guard verified; zero real network/credentials; Contract v1 passes.
24. **Definition of Done:** Stage C + D (ethics/dual-use & scope-guard review) verified; optional Stage E CI hook against `E07` contract.
25. **Required evidence for completion:** Stage C report, scenario pass/fail matrix, DevPilot `verified` scan.
26. **Development complexity:** Medium.
27. **Risk level:** Medium–High (dual-use misuse if scope guard weakened, false confidence).
28. **Estimated engineering effort:** 8–12 focus-days (+3–4 integration/review).
29. **Earliest feasible development wave:** **Wave 1B** (mock harness aligns with Wave 0 `E07` permission spec, helping validate Wave 2 `E07`/`E02` extraction!).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Antigravity (scope guard & `E07` policy matrix) + Copilot (corpus scenarios & pytest suite).
32. **Required review and integration gates:** Stage A -> B -> C -> D (mandatory dual-use & synthetic-only security review) -> optional E (`E07` Wave 2 verification) -> F.

---

### M16 — `skylar-module-video-intelligence`

1. **Module ID:** `M16`
2. **Proposed repository name:** `skylar-module-video-intelligence`
3. **Module purpose:** Analyse local or synthetic video clips for object/event detection, temporal event timelines, multi-camera correlation, and event summarisation under strict local-privacy and retention limits.
4. **Scope and responsibilities:** Bounded frame sampler, pluggable detector interface (deterministic fake/motion baseline + optional small ONNX detector), temporal event timeline builder, virtual camera registry & cross-camera correlation, retention/privacy cleanup guard.
5. **Existing functionality to reuse:** None directly in `skylar`; optionally links with `M04` (multimodal embeddings) and `M08` (experiment tracking).
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8827`) exposing `video.analyse`, `event.query`, `camera.register`, `evaluation.run`; synthetic tiny MP4/AVI/frame-sequence generator; strict duration/resolution/frame caps.
7. **Explicit exclusions:** Real-time multi-camera RTSP surveillance on 2-core laptop, face/biometric identity recognition (out of scope without separate explicit approval), cloud video upload by default, bundling video clips or model weights in Git.
8. **Independent execution requirements:** Runs standalone offline with generated tiny synthetic clip (e.g., 10–30 frames moving shapes) and CPU frame-difference/fake detector; zero GPU or network needed.
9. **Standalone demo requirements:** `scripts/demo.py` generates/loads a tiny 20-frame synthetic clip, samples key frames on CPU, builds a multi-event timeline across 2 virtual camera IDs, enforces retention cleanup, and prints JSON summary (`< 15s` CPU).
10. **Central SKYLAR integration responsibilities:** Strictly optional `M16Adapter` (Wave 4) gated by central scheduler's **single-heavy-workload slot** (`heavy: true`) and explicit local-video privacy confirmation.
11. **API/contract dependencies:** Contract v1 (`async` mandatory, `cancel`, strict size/duration limits, `heavy: true` resource flag); optional `M04` & `M08`.
12. **Internal module dependencies:** None core; Optional `M04` (multimodal embeddings), `M08` (tracking).
13. **Data ownership and persistence:** Local video metadata, event timelines, camera configs, bounded transient derived frames with automatic retention expiry (SQLite + local data dir).
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, `opencv-python-headless`, SQLite/JSON, `uv`, `pytest`.
15. **Required libraries and justification:** `opencv-python-headless` (Apache-2.0 — CPU video decoding/frame sampling without GUI/Qt overhead).
16. **Optional libraries:** `onnxruntime` (MIT — optional small object detector), `pillow`.
17. **Dependencies that must be avoided:** Mandatory PyTorch/YOLOv8-ultralytics (`AGPL-3.0` warning on Ultralytics!), face-recognition libraries (`dlib`), live RTSP daemon background ingestion.
18. **Security requirements:** Local clips only by default; zero cloud upload; **no face/identity recognition**; treat media files as untrusted (reject corrupt/oversized clips `413`/`422`); camera ID isolation; enforce retention deletion.
19. **Privacy requirements:** Auto-expire extracted frames/metadata per retention TTL; zero private footage in repo/CI/logs.
20. **Testing requirements:** Frame sampling bounds, event timeline accuracy on synthetic clip, camera isolation, corrupt/missing footage error handling, retention deletion, zero network/cloud upload, Contract v1 tests.
21. **Performance and resource requirements:** **`Heavy CPU`** (`heavy: true`, `500 MB–2 GB` RAM even on bounded clips; real-time/multi-cam infeasible locally).
22. **CPU/GPU requirements:** Bounded few-frame CPU demo locally; **Cloud GPU (Kaggle)** recommended for multi-camera/detector training on public/synthetic clips only.
23. **Acceptance criteria:** Synthetic clip demo, timeline/camera isolation, retention guard, corrupt-clip rejection, and Contract v1 pass offline on CPU.
24. **Definition of Done:** Stage C + D (privacy/no-face/Ultralytics-AGPL check) verified; `heavy: true` slot compliance tested.
25. **Required evidence for completion:** Stage C report, CPU demo timing/RAM log, `docs/licence-assessment.md`, DevPilot `verified` scan.
26. **Development complexity:** High.
27. **Risk level:** High (hardware bottleneck `RR-11`, Ultralytics AGPL risk `RR-09`, surveillance/privacy scope creep).
28. **Estimated engineering effort:** 15–22 focus-days (+4–6 integration/review) for bounded demo; real-time/GPU work extra.
29. **Earliest feasible development wave:** **Wave 4** (placed last due to heavy hardware demands).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Jules / Devin (OpenCV sampler & synthetic tests) + Kaggle Notebooks (optional public detector eval).
32. **Required review and integration gates:** Stage A -> B -> C -> D (privacy/licence/heavy-slot review) -> optional E -> F.

---

### M17 — `skylar-module-recommendation-rl`

1. **Module ID:** `M17`
2. **Proposed repository name:** `skylar-module-recommendation-rl`
3. **Module purpose:** Research conversational product recommendation combining contextual bandits / RL ranking (`M10`), feedback logging, explainable recommendations (`M09`), and reproducible offline policy evaluation on synthetic catalogues.
4. **Scope and responsibilities:** Synthetic product catalogue generator, user preference & simulated feedback loop, contextual bandit / RL ranker (reusing `M10` methods when available), cold-start fallback, offline policy evaluation (IPS/DR vs popularity/random baseline), `M09`-style explanation metadata.
5. **Existing functionality to reuse:** Integrates optionally with `M10` (RL algorithms), `M09` (explanations), and `E03` (optional local LLM conversational formatting).
6. **Functionality to be developed:** Standalone FastAPI + CLI Contract v1 service (`127.0.0.1:8828`) exposing `recommend.next`, `feedback.record`, `policy.evaluate`, `explanation.get`; synthetic catalog + simulated user feedback harness; baseline vs policy comparison reports.
7. **Explicit exclusions:** Re-implementing core RL trainers owned by `M10`, deploying live e-commerce scraping, claiming recommendation lift without reproducible seeded baselines, ingesting real user browsing data without consent.
8. **Independent execution requirements:** Runs standalone offline with bundled synthetic 100-item catalog and simulated click/rating feedback; zero live LLM or GPU required.
9. **Standalone demo requirements:** `scripts/demo.py` simulates 200 user interactions on synthetic catalog, trains contextual bandit vs random/popularity baseline, prints offline policy evaluation lift with fixed seed and feature-based explanations (`< 10s` CPU).
10. **Central SKYLAR integration responsibilities:** Standalone research module first; optional `M17Adapter` (Wave 4) if user builds a shopping/recommendation assistant workflow later.
11. **API/contract dependencies:** Contract v1 (`sync`/`async`, seeded reproducibility fields); optional `M10`, `M09`, `E03`.
12. **Internal module dependencies:** None required in standalone; Optional `M10` (RL algorithms), `M09` (explanations), `E03` (local LLM conversational phrasing).
13. **Data ownership and persistence:** Synthetic product catalogs, simulated preference profiles, feedback event logs, offline policy evaluations, explanation records (SQLite/JSON).
14. **Proposed technology stack:** Python 3.12, FastAPI, Pydantic v2, NumPy, `scikit-learn`, SQLite/JSON, `uv`, `pytest`.
15. **Required libraries and justification:** `numpy`, `scikit-learn`, `fastapi`, `pydantic` (lightweight CPU bandit/linear policy math + Contract v1).
16. **Optional libraries:** `httpx` (`M10`/`M09`/`E03` adapters).
17. **Dependencies that must be avoided:** Live scraping crawlers, mandatory fine-tuned 7B LLMs on laptop, unconsented user-tracking telemetry.
18. **Security requirements:** Synthetic/demo data default; treat feedback payloads as untrusted; never claim unmeasured performance improvements; explicit user consent required before any real preference logging.
19. **Privacy requirements:** Zero real user purchase/browsing logs in Git or default demos; delete/export hooks supported.
20. **Testing requirements:** Feedback logging, offline policy evaluation vs baseline, cold-start handling, explanation schema & label check, seed reproducibility, Contract v1 tests.
21. **Performance and resource requirements:** `Lightweight–Moderate CPU` (`< 200 MB` RAM).
22. **CPU/GPU requirements:** CPU demo local; **Cloud GPU (Kaggle)** recommended only for LLM-rec fine-tuning research on public datasets.
23. **Acceptance criteria:** Seeded simulation beats/compares honestly against baseline, cold-start & explanation checks pass, zero real user data, Contract v1 passes.
24. **Definition of Done:** Stage C + D (consent/evidence-honesty check) verified.
25. **Required evidence for completion:** Stage C report, seeded offline eval JSON, DevPilot `verified` scan.
26. **Development complexity:** Medium–High.
27. **Risk level:** Medium–High (feedback bias/reward hacking, claim inflation, `M10`/`M09` overlap).
28. **Estimated engineering effort:** 12–18 focus-days (+3–5 integration/review).
29. **Earliest feasible development wave:** **Wave 4** (after `M10` & `M09`).
30. **Blocking decisions and approvals:** D2, D5, D6, D7, D8.
31. **Recommended development-tool assignment:** Devin / Jules (bandit simulator & offline eval) + Copilot (tests/review).
32. **Required review and integration gates:** Stage A -> B -> C -> D (reproducibility & privacy review) -> optional E -> F.
