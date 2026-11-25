# 05. Status and Decisions

The single place that says what is done, what is pending, and why choices were made. Update it every week.

**Status values:** Not started · In progress · Implemented (code written) · **Tested** (verified by a passing check).
Never mark a feature Tested without a passing test or acceptance check.

## Project decisions (taken once)

| Decision | Value | Where it is enforced |
|---|---|---|
| Monthly cloud budget | 0 USD (free only) | `MONTHLY_CLOUD_BUDGET`; the router never calls the cloud when it is 0 |
| Voice latency target | Under 5 seconds, question to spoken answer | Measured in Phase 6 and recorded in `docs/benchmarks.md` |
| Retrieval accuracy target | Right source in at least 80 percent of test questions | Phase 7.9 evaluation script; measured 100% (12/12) in `docs/benchmarks.md` |
| Where code lives | Native Windows, Git Bash and PowerShell | ADR-009 |

## Where the project stands (25 November 2026)

Phases 1 to 7 are built and tested; Phase 8 (web research) is next.

- **Working, end to end:** local streamed chat with saved threads, Stop, a model selector, the activity log, settings, a token gate, push-to-talk voice with spoken replies, scoped memory with a review queue, and PDF/DOCX upload with cited answers. One React page on one origin, one FastAPI service, one database (SQLite locally, PostgreSQL in Compose).
- **Measured, not assumed:** 2.5 s from question to first spoken word against a 5 s target; 12 of 12 retrieval questions right against an 80% target; 233 Python tests and 27 component tests with no network and no model cost.
- **Deliberately deferred, with a reason:** pgvector (ADR-015, next step named in ADR-016), approvals backed by real endpoints (Phase 9), the avatar (6B), the wake word (6.8).
- **Not started:** web research (8), safe tools and the agent loop (9), small agents and the task board (10), hardening and release (11), other devices (12).
- **Honest gaps:** the Memory and Knowledge tabs and the citation lists are covered by component tests and the Playwright chat run, but were not clicked through by hand in a browser; the Docker image was not rebuilt after `pypdf` and `python-docx` were added; the browser microphone path is covered by component tests, not by a recorded real-browser session.

Future scope, in priority order, is in `01-vision.md`: the P0 remainder of the prototype (research, tools, agents, avatar), then P1 scheduling, vision, browser control, email and calendar, and a coding agent, then P2 calls, messaging, the model laboratory, a 3D interface and an Android companion. Two P1 ideas came from the OpenJarvis study and sit in the backlog: an OpenAI-compatible endpoint in front of the router, and an outbound secret/PII scan with WARN/REDACT/BLOCK modes.

## Feature status

| Feature | Phase | Status | Notes |
|---|---|---|---|
| Development environment | 0 | In progress | Native Windows per ADR-009. All tools and versions are recorded in `docs/environment.md`; the WSL tasks (0.1 to 0.3, 0.7) are retired rather than done. The Docker daemon was verified with `hello-world` on 22 Nov 2026. One gap stays open: VS Code lacks the Python, Pylance and Ruff extensions |
| Repository and quality checks | 1 | Tested | Phase 1 complete: MIT licence, uv workspace, ruff/mypy/pytest pass, fake secret blocked by the hook. Phase 2B added a cross-shell runner, `.gitattributes` and pinned gitleaks checksums |
| Walking skeleton | 2B | Tested | `apps/api`: page to FastAPI to Ollama streaming, one SQLite table. A real `gemma3n` answer streamed and survived an API restart |
| Reference notes | 2 | Tested | `docs/reference-notes.md` covers Paperclip's nine orchestration concepts against commit `414abc2` (part 1) and OpenJarvis's local-first stack against the archive obtained 25 Nov 2026 (part 2, ADR-016). The duplicate `paperclip-master` archive was deleted; the clone is the copy to cite |
| Core kernel (config, logging, models, tools, audit) | 3 | Tested | 3.1 to 3.12 done: validated settings, JSON logs with redaction, errors and `Result`, domain models, providers and the router, the tool registry, the permission gate (single-use approvals, five-minute expiry), the audit log, versioned prompts and the untrusted-text renderer. Gate 3 is closed: 121 tests, 95.91 percent coverage of `core`, `llm` and `tools`, mypy clean. The Stop contract is in `02-architecture.md`. Phase 4 stores audit events and Phase 8 extends the injection corpus |
| Backend and chat API | 4 | Tested | 4.1 to 4.8 done: `/version` and one error shape, PostgreSQL in Compose with Alembic, the four tables, streaming chat with the disconnect/`stopped` contract, mandatory token auth, CORS allowlist plus body and rate limits, the sliding window with a stored summary, and 139 tests using `FakeProvider`. Gate 4 verified in the running container, including a real `llama3.2:1b` answer streamed through the host's Ollama; a tokened request streamed, an untokened one returned 401, and history survived `docker compose restart api`. A cancelled stream saves its partial answer through a shielded write (`tests/test_stop.py`). The egress audit covers chat only until Phase 8 adds research |
| Web interface | 5 | Tested | 5.1, 5.2 and 5.4 to 5.8 are built in `apps/web` (Vite, React, TypeScript): streamed chat with saved threads, a provider-aware model selector, the audit view, settings, and Stop. Types are generated from OpenAPI and checked for drift in CI. Gate 5 closed on 23 Nov 2026: the `web` CI job passes (both jobs green in run 45122686096 at `7088efb`), Stop was proven end to end against a slow model, and the image was rebuilt with its Node stage. 5.3 (approvals) waits for the Phase 9 endpoints, so the panel shows an honest empty state |
| Voice (speech in and out) | 6 | Tested | 6.1 to 6.7 done; 6.8 (wake word) stays optional and unbuilt. `packages/voice` holds the two interfaces and the engines behind them: faster-whisper `tiny.en` at int8 on two threads in, and Piper `en_US-lessac-medium` out through a resident worker process. The API serves `/api/voice`, `/api/voice/transcribe` and `/api/voice/speak`; the page has push-to-talk with a microphone indicator, and a `Speak replies` toggle that starts speaking from the first finished sentence and can be interrupted. Gate 6 measured at 2500 and 2773 ms to the first spoken word, inside the 5 s target. Numbers in `docs/benchmarks.md` |
| Friendly avatar (Figma) | 6B | Not started | |
| Shared memory and knowledge base | 7 | Tested | Scoped `memories` with `proposed`/`active`/`archived` and a review queue for shared writes, an Ollama embedding interface with an offline stand-in, cosine recall inside a hard token budget, and chat recall with `memories_used` stored per answer. PDF and DOCX uploads are extracted, cut into overlapping chunks and cited by file and page; document text reaches the prompt only through `UntrustedText`, so an injected instruction stays quoted. The Memory and Knowledge tabs cover list, search, edit, delete, export, review and upload. Gate 7 is closed: 100% (12/12) on the evaluation set against the 80% target, and the deletion tests pass. 7.1's pgvector stays deferred by ADR-015 |
| Web research | 8 | Not started | |
| Safe tools and agent loop | 9 | Not started | |
| Small agents, task board and coordinator | 10 | Not started | |
| Hardening and release | 11 | Not started | |

## Phase 5: the web interface

The React app in `apps/web` is served from the same origin as the API when it is built (`apps/api/skylar_api/main.py` returns `apps/web/dist/index.html` at `/` and the build's files below it). Vite proxies `/api`, `/health` and `/version` to port 8000 during development, so the page never needs CORS in either mode. ADR-012 records the choice.

The API surface the page reads:

What Phase 5 consumes:
- `POST /api/chat` streams server-sent events: `{"run_id": …}` first, `{"delta": …}` per token, then `{"done": true, "message_id": …, "model": …}`, `{"stopped": true, "message_id": …}` or `{"error": …}`.
- `POST /api/runs/{run_id}/stop` asks that run to stop. It returns `{"run_id": …, "stopped": true}`; `stopped: false` means the reply had already finished, which is a normal race rather than an error. The stream then closes with `{"stopped": true}`, and only the text already shown is saved.
- `GET /api/messages?conversation_id=…` returns saved turns oldest first, with `stopped` on an answer that was cut short.
- `GET /api/conversations` lists threads, newest activity first.
- `GET /api/models` lists the models that may answer right now, each with a `selected` flag: for Ollama it reads `/api/tags`, so every pulled model is offered, and a stopped Ollama falls back to the configured model. A local-only router hides the cloud route.
- `GET /api/audit?limit=…` returns stored audit events newest first (`limit` 1–500, default 100), for the activity view.
- `GET /api/settings` returns the selected model and provider, `llm_mode`, and the environment `default`. `PUT /api/settings {"provider": …, "model": …}` selects a model from `GET /api/models` (cloud included when allowed), stores it so it survives a restart, and rejects a model the router cannot answer with; `{"model": null}` restores the configured default.
- `GET /health` and `GET /version` are the two safe places for a status bar.
- Every failure is `{"error": {"code", "message", "request_id"}}`; 401 means the token is wrong or missing, 429 carries `Retry-After`.
- The page has to send `Authorization: Bearer <token>`; the CORS allowlist currently covers `http://localhost:5173` and `http://127.0.0.1:5173` for Vite.

The routes above are implemented and covered by `tests/test_api_phase5_ready.py`; `tests/test_web_page.py` covers the public page and the JSON 404 for an unknown API path. What the page does today:

- Chat: sends a message, renders the streamed answer, reloads the saved thread, switches between threads and starts a new one. Stop takes the `run_id` from the first event and shows the partial answer as stopped when it returns.
- Model selector: offers only `/api/models`, writes through `PUT /api/settings`, and the header reflects `/health` after a change.
- Activity: reads `/api/audit?limit=100` with a refresh button and an empty state.
- Settings: reporting model, routing mode and environment default; the permission policy is stated read-only; voice is disabled until Phase 6.
- Approvals: an empty panel that says so, because the endpoints are Phase 9 work.
- Tokens: kept in `sessionStorage` for one browser session, never in `localStorage`, the URL or a log. `SKYLAR_ALLOW_UNAUTHENTICATED=1` has an explicit "continue without a token" path.

The Playwright test runs against a fake provider and a temporary SQLite file (`scripts/e2e_server.py`), so it needs no Ollama and no Docker.

Gate 5 evidence, 23 Nov 2026:

- **The `web` CI job passes.** Run 45122686096 on `7088efb`: `quality` and `web` both succeeded, including `npm ci`, the OpenAPI drift check, the component tests, the build, the browser install and the Playwright run. The previous run failed because `apps/web/package-lock.json` was generated on Windows and omitted the `@emnapi` optional dependencies that Linux `npm ci` requires; regenerating the lock on Linux fixed it, and the whole job was replayed in a clean `node:24-bookworm` container beforehand.
- **Stop halts a slow model.** `gemma3n:latest` (4.3 tokens per second, `docs/benchmarks.md`) streamed 12 tokens through `POST /api/chat`; `POST /api/runs/{run_id}/stop` returned `stopped: true`, the stream closed with `{"stopped": true}` 0.35 s later, no token followed the request, and `/api/messages` returned the 47 characters produced so far with `stopped` set. The first attempt failed with `ollama did not answer within 60s`, because a cold 7.5 GB load takes about 48 s on this machine and the router applied its 60 s per-chunk timeout to the first token as well. That is now fixed (0.21): the first chunk gets `LLM_FIRST_TOKEN_TIMEOUT_S` (300 s by default) and the 60 s timeout applies only to the gaps between tokens after it.
- **The image rebuilds with the Node stage.** `docker compose build api` produced `skylar-api:local`, which carries `apps/web/dist` and, run read-only on a tmpfs, serves the built page at `/` (200, `<title>SKYLAR</title>`, hashed JS and CSS from `/assets`), `/health` 200 with the token and 401 without one.

Prerequisites checked on 22 Nov 2026:
- Docker Desktop was started for the Phase 4 check and then stopped again; start it before `docker compose up`.
- PostgreSQL is not published on the host; use `docker compose exec db psql -U skylar -d skylar` to look inside.

Left for later phases: the research half of the egress audit in Phase 8. Approval endpoints are still Phase 9 work, so Phase 5.3 has no backend yet.

## Decision log (ADRs)

One short entry per important choice. Add new ones at the bottom.

### ADR-001: Modular monolith first
- **Date:** 20 Nov 2026
- **Decision:** Build one backend with clear package boundaries. Add services only when a proven need appears.
- **Why:** Easier for a solo author to build, test and understand. Modules can be split out later.

### ADR-002: Paperclip is a reference, not a dependency
- **Date:** 20 Nov 2026
- **Decision:** Keep Paperclip in a git-ignored `reference/` folder. Build SKYLAR's own small agents in Python.
- **Why:** Paperclip is Node.js and TypeScript, aimed at running teams of agents as a company. SKYLAR is a personal assistant on a Python stack. The ideas fit; the code does not.
- **Consequence:** Respect its MIT licence if any code or text is ever copied.

### ADR-003: Prototype is a vertical slice
- **Date:** 20 Nov 2026
- **Decision:** The prototype covers chat, voice, memory, document Q&A, research, approval-gated tools and three agents. Vision, calls, scheduler and mobile come later.
- **Why:** Proves the architecture once without building 20 modules at the same time.

### ADR-004: Own simple agent loop before LangGraph
- **Date:** 20 Nov 2026
- **Decision:** Write the agent loop by hand first. Adopt LangGraph only if the loop becomes hard to follow.
- **Why:** Fewer moving parts and easier debugging at the start.

### ADR-005: Free-first tools
- **Date:** 20 Nov 2026
- **Decision:** Every prototype tool must have a free option. Cloud models and paid search are optional upgrades, and the default monthly cloud budget is 0.
- **Why:** Keeps the project affordable and avoids surprise bills. Details in `06-tools-and-costs.md`.
- **Consequence:** Local models (Ollama), SearXNG search and local speech tools are the defaults.

### ADR-006: Agents use Paperclip's markdown-first format
- **Date:** 20 Nov 2026
- **Decision:** Define each agent with an `AGENTS.md` file and reusable `SKILL.md` packs, adapted from Paperclip. Re-implement the logic in Python. Drop the company, CEO and org-chart ideas.
- **Why:** Readable text files are easy to review in Git, and the format is proven. A personal assistant does not need a company hierarchy.
- **Consequence:** Refines ADR-002. Paperclip is still not a dependency. Confirmed against the repository in Phase 2.
- **Phase 2 correction (20 Nov 2026):** Paperclip does *not* define agents with `AGENTS.md` files — those are its contributor instructions, and agent instructions are append-only database revisions. The per-agent `AGENTS.md` format is therefore SKYLAR's own, not a port. It still wins on readability and Git history, so the decision stands. The `SKILL.md` half of this ADR is accurate.

### ADR-007: Small independent agents with scoped shared memory
- **Date:** 20 Nov 2026
- **Decision:** Agents work individually and cooperate only through a task board and shared memory with scopes (`user`, `shared`, `agent`, `task`). Writes to `shared` are proposals. Writes to `user` need approval.
- **Why:** Small agents are easier to test and trace than one large agent. Review of shared writes limits memory poisoning.
- **Consequence:** Extra work on the memory service and review UI in Phases 7 and 10.

### ADR-008: Avatar designed in Figma, animated as inline SVG
- **Date:** 20 Nov 2026
- **Decision:** Design the avatar in Figma (or Penpot), export SVG, and animate it in React with CSS. The mouth follows audio loudness.
- **Why:** Free, simple, and fully under your control. No animation tool is required.
- **Consequence:** Lottie, Rive or a 3D avatar can be added later.

### ADR-009: Native Windows with Git Bash, no WSL in the daily loop
- **Date:** 20 Nov 2026
- **Decision:** Develop on native Windows. Python runs through `uv` (3.12.13), shells are Git Bash and PowerShell, and every task is a subcommand of `uv run python scripts/tasks.py`. `make` stays as a thin wrapper for WSL and macOS. Docker Desktop is used only for PostgreSQL from Phase 4, not for the app itself.
- **Why:** This is the machine SKYLAR actually runs on: Ollama is already installed natively with three models, and the GPU is reachable without passing it into WSL. Phase 0 planned WSL 2, but nothing in Phases 1 and 2 needed it, and adding it now would mean two environments to keep in sync. Python-level tools (ruff, mypy, pytest, uv) behave the same on both, so the only real loss is that `make` and bash-only scripts need the cross-shell runner.
- **Consequence:** Scripts must be POSIX bash and run under Git Bash, and Python entry points must not assume a Unix shell. File tools and `run_command` in Phase 9 use Windows paths. WSL remains a documented, untested option, so CI on Ubuntu is the proof that the same commands work on Linux.
- **Replaces:** Phase 0 tasks 0.1 to 0.7 (WSL install) as a prerequisite. Ollama and Docker were installed natively instead.

### ADR-010: SQLite for local work, PostgreSQL in Docker
- **Date:** 22 Nov 2026
- **Decision:** One SQLAlchemy model set and one `DATABASE_URL`. When it is set (Docker Compose points it at PostgreSQL) the API uses asyncpg; when it is empty the API uses a SQLite file through aiosqlite. Alembic is the only way tables are created outside tests.
- **Why:** Tests and quick local runs must not need Docker Desktop, and the plan already requires PostgreSQL for the real backend. Keeping one model set means the two cannot drift, and `tests/test_migrations.py` fails if a model column is missing from a migration.
- **Consequence:** SQLite is a development and test database, not a second supported production path. Anything PostgreSQL-only (later `pgvector` in Phase 7) has to be tested in the container.
- **Renumbers:** the LAN/overlay decision in Phase 12.2 is now ADR-011.

### ADR-012: One origin, FastAPI serves the built React app
- **Date:** 23 Nov 2026
- **Decision:** The Vite build in `apps/web/dist` is served by the API at `/`, with the build's files served from the same router. Development and preview use Vite's proxy to `127.0.0.1:8000` instead. There is no separate frontend container and no client-side routing yet.
- **Why:** One origin removes CORS from the security boundary, keeps the bearer token same-origin in production, and makes `docker compose up` one address. A second container would add a proxy and a second place for the origin to drift.
- **Consequence:** A checkout without `npm run build` falls back to the small Phase 2B page rather than breaking; the Docker image builds the web app in a Node stage and copies only `dist` into the runtime. Deep links other than `/` stay JSON 404s until the app actually has routes, so a typo in a fetch cannot look like a successful HTML response.

### ADR-013: Piper for speech out, called as a separate program
- **Date:** 24 Nov 2026
- **Decision:** Piper is the text-to-speech engine for Phase 6, starting with the `en_US-lessac-medium` voice and a per-request speed multiplier. The engine is run as a separate program (text in, WAV out) rather than imported into the API process. Kokoro-82M stays the documented alternative and drops in behind `TextToSpeech`.
- **Why:** Speed is the deciding factor for the under-5-second target. Published CPU measurements put Piper medium at a real-time factor of 0.032 on four threads with 0.14 s to first audio, against 0.267 and 1.45 s for Kokoro v1.0, on a 63 MB voice file against a 326 MB model. The licence comparison is less one-sided than it looks. `rhasspy/piper` was MIT, but development moved to `OHF-Voice/piper1-gpl` and `piper-tts` is now GPL-3.0-or-later because it embeds espeak-ng; Kokoro's weights are Apache-2.0 and `kokoro-onnx` is MIT, but its English grapheme-to-phoneme path also reaches espeak-ng through phonemizer. Neither choice keeps GPL out of the dependency tree, so the licence has to be handled by how the engine is used.
- **Consequence:** SKYLAR's own code stays MIT: a program invoked as a subprocess is a separate work, not a derivative of the caller. What does carry the GPL is a bundle that ships Piper — the Docker image does — so any distribution of that image must offer Piper's source under GPL-3.0-or-later. Voice files carry their own per-voice licences, so the chosen voice's terms are checked before the image is published. If a fully permissive bundle is ever needed, Kokoro goes in behind the same interface and the cost is about 1.3 s more to first audio.

### ADR-014: `tiny.en` and a resident Piper worker, chosen by measurement
- **Date:** 24 Nov 2026
- **Decision:** Speech to text defaults to faster-whisper `tiny.en` at `int8` on two CPU threads. Speech out uses the same Piper decision as ADR-013, but the voice model is loaded once in a resident `voice.piper_worker` process that answers over a pipe, rather than a fresh `piper` process per reply. Both stay configurable (`WHISPER_MODEL`, `PIPER_VOICE`, `SPEECH_SPEED`).
- **Why:** The 5 s latency target is the constraint. Measured on this 4-core machine, `base` took 4.3 to 5.0 s to transcribe a two-second clip and `tiny.en` took 1.2 s while getting the same sample phrases right; two threads beat four. A per-reply Piper process cost 2.4 to 4.0 s because it reloaded the 63 MB voice each time, against 0.3 to 0.5 s warm. Together those changes took the question-to-spoken-answer path from 7 s or more to 2.5 to 2.8 s.
- **Consequence:** The worker is another program, not a module of the API, so ADR-013's GPL boundary still holds; the app stops it on shutdown and falls back to the one-shot CLI if it dies. `tiny.en` hears English only, so a non-English voice needs `WHISPER_MODEL` plus `WHISPER_LANGUAGE`. Accuracy is not free: one run heard "Why is on my calendar today?", which is why the transcript lands in the composer for editing instead of being sent straight away.

### ADR-015: Embeddings as JSON text, pgvector deferred
- **Date:** 25 Nov 2026
- **Decision:** A memory's embedding is a JSON array of floats in the `memories.embedding` text column, and ranking is cosine similarity computed in Python over the scoped rows. Plan task 7.1's `pgvector` waits until documents (7.6) make the corpus large enough to need an index. `EMBEDDING_DIM` follows `nomic-embed-text` at 768, and a deterministic `HashingEmbedder` lets tests run with no network.
- **Why:** SQLite is the development and test database (ADR-011), and a vector column would give PostgreSQL and SQLite two different code paths for the same feature on a corpus that today is a handful of facts. Doing the arithmetic in Python keeps one repository method (`memory_vectors`) and one behaviour under test everywhere. The cost is linear scanning, which is irrelevant at this size and honest about when it stops being enough.
- **Consequence:** Search is exact but `O(n)` per query across memories and document chunks alike. That measured acceptably on the evaluation set (12 questions, 6 documents, 100% against the 80% target), but it is the first thing to revisit when a real library of PDFs arrives: either a pgvector column with an HNSW index on PostgreSQL or an in-memory index per query becomes necessary. Changing stores means re-embedding existing rows, so the memories export includes every field except the vector.

### ADR-016: OpenJarvis is a second reference, and hybrid retrieval comes before pgvector
- **Date:** 25 Nov 2026
- **Decision:** Keep OpenJarvis (Apache-2.0) beside Paperclip in the git-ignored `reference/` folder as a second read-only reference. Paperclip answers how to coordinate many agents; OpenJarvis answers how a local-first assistant is layered — engines, retrieval, tools, security scanners, traces. Three ideas are adopted: a sensitive-file deny list ahead of the permission gate (9.2), ttft and turns on the `runs` table (10.6), and **hybrid retrieval** (SQLite FTS5 lexical plus dense cosine, fused with Reciprocal Rank Fusion) as the named successor to ADR-015's linear scan. Two more go to the backlog: an OpenAI-compatible endpoint and an outbound secret/PII scan.
- **Why:** Phase 7 closed with an exact but `O(n)` search, and ADR-015 left the next step unnamed. OpenJarvis runs five retrieval backends on the same problem and its hybrid is the cheapest real improvement: it needs no new database, works on the SQLite path SKYLAR already tests, and fixes the one weakness pure cosine has — exact names, codes and rare terms. The security and telemetry ideas are two columns and one small function each, which is the right size for this project.
- **Consequence:** The study is notes only; no code is copied, and `reference/` stays excluded from lint, types, tests, secret scanning, CI and editor search. The licence rule is now explicit for two licences (MIT for Paperclip, Apache-2.0 for OpenJarvis). What is **not** taken: registries for every component, the agent zoo, container sandboxing, energy telemetry, learned routing and skill marketplaces. One divergence is deliberate and stays: OpenJarvis injects retrieved text raw, while SKYLAR renders it through `UntrustedText` — on that point SKYLAR is stronger and should not be simplified towards the reference.

### ADR template

```
### ADR-00X: Title
- Date:
- Decision:
- Why:
- Consequence:
```

## Backlog (ideas not yet in scope)

Add new ideas here instead of building them.

- Wake word "Hey SKYLAR"
- Hybrid retrieval: SQLite FTS5 lexical plus dense cosine, fused with Reciprocal Rank Fusion — the next step for 7.1 before pgvector (ADR-016)
- An OpenAI-compatible `/v1/chat/completions` endpoint in front of the router, so other clients can use the local model, memory and knowledge base (idea from OpenJarvis, P1)
- An outbound secret/PII scan with WARN, REDACT and BLOCK modes; incremental on a stream, because post-hoc scanning only reports (idea from OpenJarvis, P1)
- Agent performance reviews and saved test runs (idea from Paperclip)
- Reusable agent templates
- Memory Keeper and Verifier agents (after the prototype gate)
- Knowledge graph (Neo4j)
- 3D avatar

## Weekly review template

Copy this block for each week.

```
### Week of YYYY-MM-DD
- Planned tasks:
- Finished and verified:
- Blocked or slipped:
- Decisions made (link to ADRs):
- Cost this week (API):
- Next week's focus:
```

## Changelog

| Version | Date | Change |
|---|---|---|
| 0.26 | 25 Nov 2026 | Reference and truth pass after Phase 7. OpenJarvis joins Paperclip as a second read-only reference (ADR-016) and `docs/reference-notes.md` grows a part 2 mapping its engines, retrieval, agents, sandboxing, security, traces, skills and server surface onto SKYLAR's phases; the duplicate `paperclip-master` archive is deleted. Three ideas are adopted into later tasks (sensitive-file deny list in 9.2, ttft and turns in 10.6, hybrid retrieval as ADR-015's successor) and two enter the backlog. The CI `web` job's phone-width test is fixed: five nav tabs overflowed 360 px and widened the page, so the nav wraps now. Stale placeholder files are removed and the README, `idea/README.md` and the plan now describe what is actually built. 233 Python tests, 27 Vitest, 2 Playwright |
| 0.25 | 25 Nov 2026 | Phase 7 complete and Gate 7 closed. PDF and DOCX uploads become overlapping chunks with page numbers; chat retrieves passages, cites them by file and page, and stores the citation snapshot on the answer. Document text enters the prompt only through the untrusted fence. `scripts/eval_retrieval.py` scores 12 known-answer questions at 100% against the 80% target, with both the hashing embedder and Ollama. The page gained a Knowledge tab and source lists. 7.1's pgvector stays deferred (ADR-015) with all three tables in place. 233 Python tests, 27 Vitest |
| 0.24 | 25 Nov 2026 | Phase 7 started on its own branch. `packages/memory` holds the scope rules, an Ollama embedding interface (`nomic-embed-text`, 768 dimensions) with an offline hashing stand-in for tests, cosine ranking, and a hard prompt budget. The API gained the `memories` table plus `messages.memories_used`, `/api/memories` with edit/delete/export and approve/reject for shared proposals, and chat now saves "remember that …" and recalls allowed scopes (ADR-015 keeps vectors as JSON text for now). The page gained a Memory explorer. Documents, citations and the evaluation script (7.6 to 7.9) are still open, so Gate 7 stays shut. 213 Python tests, 23 Vitest |
| 0.23 | 24 Nov 2026 | Phase 6 complete and Gate 6 closed. Speech in is faster-whisper `tiny.en` at int8 on two threads (1.2 s a clip); speech out is Piper through a resident worker process (0.4 s warm, against 2.4 s per process), with ADR-014 recording both choices and their measurements. The API gained `/api/voice`, `/api/voice/transcribe` and `/api/voice/speak`, and the page a push-to-talk button with a live microphone indicator plus an interruptible "Speak replies" toggle that starts on the first finished sentence. Measured over HTTP: 2500 and 2773 ms from question to first spoken word, inside the 5 s target. 6.8 (wake word) stays optional and unbuilt. 187 Python tests, 19 Vitest |
| 0.22 | 24 Nov 2026 | Phase 6 started. ADR-013 chooses Piper for speech out, run as a separate program so the GPL does not combine with SKYLAR's MIT code, and keeps Kokoro as the swap. `packages/voice` now defines the `SpeechToText` and `TextToSpeech` interfaces with the `Transcript` and `AudioClip` types they exchange, covered by 5 tests with fake engines. 163 Python tests |
| 0.21 | 23 Nov 2026 | A cold model no longer times out the first message. The router applied its 60 s per-chunk timeout to the first token too, so the first turn on `gemma3n:latest` failed while the 7.5 GB model loaded (48 s observed). The first chunk now gets `LLM_FIRST_TOKEN_TIMEOUT_S` (300 s), the gap between later tokens keeps the strict 60 s, the error names the allowance that actually expired, and the Ollama transport read timeout was raised to outlast it. 158 Python tests |
| 0.20 | 23 Nov 2026 | Gate 5 closed. The CI `web` job passes after the lockfile recorded the Linux-only optional dependencies (run 45122686096, both jobs green). Stop was proven end to end against `gemma3n:latest`: 12 tokens streamed, the stop accepted, the stream closed with `stopped` in 0.35 s with no later token and the partial 47 characters saved as stopped. The image was rebuilt with its Node stage and serves the built page from the API's origin. 5.3 (approvals) stays open for Phase 9. 155 Python tests, 10 Vitest, 2 Playwright |
| 0.19 | 23 Nov 2026 | Phase 5 web interface built: a Vite + React + TypeScript app in `apps/web` with streamed chat, saved threads, a provider-aware model selector, Stop, the audit activity view and settings, served from the API's own origin (ADR-012). Types come from the OpenAPI schema with a CI drift check; 10 Vitest tests and a Playwright E2E against a fake-provider backend pass locally, and the Docker image builds the page in a Node stage. Approvals stay open until Phase 9, and Gate 5 waits for the CI run. 155 Python tests |
| 0.18 | 22 Nov 2026 | Review pass over the model selection: the startup reader no longer tries to parse a plain model name no version ever wrote, the reset helper returns nothing instead of a flag nobody read, and the duplicate `app.state.model` is gone — `/health`, `/api/settings`, the selector and each saved reply now all take their model from the route that would answer. 153 tests |
| 0.17 | 22 Nov 2026 | `/health`, `/api/settings` and the selector's `selected` flag name the model that would actually answer, not the one last chosen: when the monthly cloud budget is spent or the mode is local-only, the router drops the cloud route, so the reported pair follows that fallback (the stored choice is unchanged and returns when the budget does). 153 tests |
| 0.16 | 22 Nov 2026 | The model selector is now provider-aware: `PUT /api/settings` picks a `(provider, model)` pair from `/api/models`, moves that route to the front of the router, and rejects a model that is not on offer; `{"model": null}` resets to the configured default. A cloud selection therefore actually calls the cloud, and `/api/settings` exposes the environment default |
| 0.15 | 22 Nov 2026 | `GET /api/models` now asks the local provider what it can answer with: Ollama's `/api/tags` is read so the model selector lists every pulled model, and an unreachable Ollama degrades to the configured model instead of failing the route |
| 0.14 | 22 Nov 2026 | Added the API surface Phase 5 assumes: `GET /api/models` (only routes that may answer now), `GET /api/audit`, `GET`/`PUT /api/settings` with a runtime model switch that survives a restart, and `POST /api/runs/{run_id}/stop` implementing the Phase 3 Stop contract (the stream starts with its `run_id`, ends with `stopped`, and saves only the text already shown). 148 tests, ruff and mypy clean |
| 0.13 | 22 Nov 2026 | Phase 4 finished and Gate 4 verified in the container. History moved from SQLite to SQLAlchemy tables (PostgreSQL in Compose, SQLite for tests) with Alembic migrations run at start-up; added `/version`, one JSON error shape, mandatory token auth, the CORS allowlist, a 1 MB body cap, per-route rate limits, the sliding window with a stored summary, saved month spend, and API tests with `FakeProvider`. ADR-010 records the database choice; the egress audit covers chat only until Phase 8 |
| 0.12 | 21 Nov 2026 | Phase 3 finished and Gate 3 closed. Added the tool registry (typed input schemas and risk levels), the deny-by-default permission gate with single-use five-minute approvals and expiry, the append-only audit log, versioned prompt files with a path-safe loader, and `UntrustedText` with a four-sample injection corpus. The Stop and approval-expiry contract is in `02-architecture.md`. Added the coverage gate (95.91 percent of `core`, `llm` and `tools`), `docs/environment.md`, and the three project targets (0 USD cloud budget, under 5 s voice, 80 percent retrieval) |
| 0.11 | 21 Nov 2026 | Phase 3.6 and 3.7: the cloud provider (OpenAI-style API, price table required, tokens and cost reported for `complete` and `stream`) and the router (local first, cloud only in `cloud` mode with budget left, per-attempt timeout, retry with backoff, fallback, and no restart once a stream has produced text). Spend is tracked in memory and resets on restart until Phase 4 stores it. Cloud model name and base URL are settings (`OPENAI_MODEL`, `OPENAI_BASE_URL`) |
| 0.10 | 21 Nov 2026 | Phase 3.1 to 3.5: typed validated settings, JSON logs with request ids and secret redaction, the shared error hierarchy and `Result`, the domain models, and the `LLMProvider` interface with `complete()` and `stream()`. The API now uses all of them; the provider code moved out of `apps/api` into `packages/llm`. Gates 3.6 to 3.12 (cloud provider, router, tools, prompts) are still open |
| 0.9 | 20 Nov 2026 | Token flow checked in a real browser: the chat page had to be reachable without the token for its prompt to exist, the token is now entered in an inline field instead of `window.prompt()` (which some browsers refuse), and history loads above messages already on screen |
| 0.8 | 20 Nov 2026 | Review pass before Phase 3: the API now reads `.env`, blank settings fall back to defaults, chat history is filtered per conversation in SQL, the page can supply the access token, provider calls have timeouts and tokens are compared in constant time, and the docs no longer send you to WSL (ADR-009) |
| 0.7 | 20 Nov 2026 | Phase 2B complete: ADR-009 (native Windows, no WSL), cross-shell task runner, `.gitattributes`, pinned gitleaks checksums and CI actions, walking skeleton in `apps/api`, and `docs/benchmarks.md` with measured model speed |
| 0.6 | 20 Nov 2026 | Added eleven follow-up improvements to the plan (walking skeleton, toolchain decision, Stop contract, untrusted type, egress audit, benchmark, line endings, checksums, module rename, TTS licence ADR, placeholder avatar) and rewrote the project README in plain language |
| 0.5 | 20 Nov 2026 | Phase 2 complete: reference notes written, ADR-006 corrected, `AGENTS.md` added with commit rules |
| 0.4 | 20 Nov 2026 | Fixed contradictions (2D avatar is included, local-only stays the default, `reference/paperclip-master` path, agent budgets default to 0). Phase 1 scaffold built and its gates verified |
| 0.3 | 20 Nov 2026 | Added tools and costs audit, agents and shared memory design, avatar brief. Plan gained Phase 6B and a rewritten Phase 10 |
| 0.2 | 20 Nov 2026 | Docs restructured into the `idea/` folder. Added Paperclip reference phase and small agents phase |
| 0.1 | 20 Nov 2026 | First implementation plan |
