# SKYLAR

**A private personal assistant that runs on your own computer.**

[![Python](https://img.shields.io/badge/python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

[Report a Bug](https://github.com/Ppoloju/skylar/issues)

> **Prototype.** The backend, the React web interface, voice, scoped memory,
> document Q&A, web research, approval-gated tools and five agents work and are
> tested. The tag is `v0.1-prototype`. This README says exactly what works today
> and what does not.

## About the Project

Most assistants are cloud services: they need an account, an API key and an
internet connection, and they see everything you type. SKYLAR explores the
opposite approach. The model runs on your machine through Ollama, the
conversation is stored in a database you own, and the default monthly cloud
budget is zero. Nothing is sent anywhere unless you turn cloud mode on yourself.

What exists today is the backend and the web interface: a FastAPI service that
streams a local model's answer token by token, saves every message, keeps the
prompt small by summarising old turns, and refuses to answer anyone without the
access token, plus a React app that shows the streamed reply, the saved threads,
the model selector, the audit log, settings and an agent board. Voice runs in the
same page: push-to-talk through Whisper and spoken replies through Piper. Memory
is scoped and reviewable, and an uploaded PDF or DOCX is searched locally and
cited by file and page. Research answers cite numbered pages, and five small
agents share a task board behind a coordinator. Both halves are served from one
origin, by one process, started with one command on Windows.

Building it also meant solving practical problems: a workspace where the root
package installs nothing, a SQLite file that resets a spending cap on every
restart, a stream that keeps generating after the browser tab closes, and one
error shape for a page that should never have to read a traceback.

## Built With

| Layer | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic v2, Uvicorn (one worker) |
| Frontend | React 19, TypeScript, Vite 8; Vitest and Playwright for tests |
| Data | SQLAlchemy 2 (async), Alembic migrations, SQLite by default, PostgreSQL 16 when you run one |
| Models | Ollama locally (`llama3.2:1b` by default); an OpenAI-compatible cloud provider exists but is off unless you ask for it |
| Retrieval | Ollama `nomic-embed-text` embeddings (768), BM25 and cosine fused with Reciprocal Rank Fusion, pypdf and python-docx for uploads, a hard token budget |
| Voice | faster-whisper `tiny.en` in, Piper `en_US-lessac-medium` out through a resident worker |
| Security | Single-user bearer token, deny-by-default tool gate from Phase 3, secret redaction in logs |
| Tooling | uv workspace, ruff, mypy (strict), pytest, pre-commit, gitleaks, GitHub Actions |
| Running it | One command, one API process: `uv run python scripts/tasks.py run` |

## Key Features

- **Local streaming chat.** A question goes to Ollama and the answer appears as it
  is written, as server-sent events, in the web page.
- **Stop, threads and a model selector.** A running answer can be stopped (only what
  was shown is saved), past threads are listed and reloaded, and the selector offers
  the models that can answer right now.
- **Saved history.** Messages live in PostgreSQL (SQLite in tests) and are still
  there after the API restarts.
- **Voice, in and out.** Hold the button to talk (the words land in the composer to
  edit before sending), and turn on "Speak replies" to hear the answer start from
  its first finished sentence. Measured at 2.5 s from question to first spoken word.
- **Scoped memory.** Say "remember that …" and the fact is stored with a scope;
  chat recalls what is allowed, and the Memory tab lists, searches, edits, deletes,
  exports and reviews it. A write to `shared` waits as a proposal.
- **Document Q&A with citations.** Upload a PDF or DOCX, ask about it, and the answer
  names the file and page. Document text enters the prompt only inside the untrusted
  fence, so an instruction hidden in a file stays quoted data.
- **Web research with sources.** A question becomes queries, the pages are
  fetched and read, and the answer carries numbered links. A lexical pass flags
  claims the cited text does not support. Page text enters the prompt only inside
  the untrusted fence.
- **Five agents and a task board.** Research, Document, Notes, a Memory Keeper and
  a Verifier each have their own file, tools, scopes and budgets. A coordinator
  routes one request to one agent, opens a run under the machine's limits and
  returns the pages and files it actually opened; the Agents tab shows cost per
  run and can stop one.
- **Small prompts.** The newest 20 turns are sent as they are; older ones are
  folded into a summary stored on the conversation, so answers stay fast on a
  CPU-only model.
- **Token on every data route.** The API will not even start without
  `SKYLAR_ACCESS_TOKEN`, and a request without it gets 401.
- **Guarded API.** A CORS allowlist, a 1 MB body cap, 120 requests a minute
  (12 for chat), and one JSON error shape with a request id on every response.
- **Free by default.** `LLM_MODE=local-only` and `MONTHLY_CLOUD_BUDGET=0` mean the
  cloud is never called; if you do enable it, the month's spend is stored so a
  restart cannot reset the cap.
- **Cheap to leave running.** One worker, one API process, per-client rate limits,
  and migrations applied at start.
- **Honest tests.** 614 Python tests (12 Dec 2026, one skipped), no network and
  no model cost, including a socket guard that fails if a chat makes an outbound
  connection; 44 Vitest component tests and 4 Playwright end-to-end tests for the
  page. The suite also passes inside a fresh export of the committed tree.

## Getting Started

### Prerequisites

- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- Node.js 24 and npm, for the web interface
- [Ollama](https://ollama.com/) with one small model pulled, for example
  `ollama pull llama3.2:1b`
- Git

### Installation

The repository has two halves: `backend/` is the Python service and `frontend/`
is the React page. Each one is self-contained, so either can become its own
repository later.

Clone, then install the backend:

```bash
git clone https://github.com/Ppoloju/skylar.git
cd skylar/backend
uv sync
```

Install and build the web interface once:

```bash
cd ../frontend
npm ci
npm run build
cd ..
```

Create your settings file and put an access token in it:

```bash
cd backend
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Paste that value after `SKYLAR_ACCESS_TOKEN=` in `backend/.env`, then start the API:

```bash
uv run python scripts/tasks.py run
```

Open <http://127.0.0.1:8000> and paste the same token into the page. The API
creates its SQLite tables first through Alembic, so a fresh checkout works with
no database server. Without a built page it serves the small Phase 2B test page
instead, so skipping the web build never breaks the API.

To prove those steps on your own machine, run the clean-checkout check. It
exports the committed tree to a temporary folder, installs the backend, builds
the page, points `DATABASE_URL` at a fresh database, starts the API and asks the
health route, the token-protected routes and one chat for an answer:

```bash
cd backend
uv run python scripts/clean_check.py
```

For hot reload while working on the page, leave `tasks.py run` going and start
`npm run dev` in `frontend/`; open <http://127.0.0.1:5173>. Vite proxies `/api`,
`/health` and `/version` to the API, so there is still one origin.

### Backup and restore

One database holds every conversation, memory, audit event and uploaded document,
so one copy of it is the whole of SKYLAR's data. A backup is a folder with the copy
and a manifest carrying its size and sha256.

```bash
cd backend
uv run python scripts/backup.py backup                 # writes backups/skylar-<time>/
uv run python scripts/backup.py verify --from backups/skylar-<time>
uv run python scripts/backup.py restore --from backups/skylar-<time>
```

SQLite is copied through its own backup API, so a running API is safe; PostgreSQL
uses `pg_dump` and `pg_restore`. A restore checks the hash first, and it will not
replace an existing database unless you add `--force`. Point `--database-url` at
another file to restore a copy somewhere else.

## Scripts

Every Python command runs from `backend/`; every npm command runs from `frontend/`.

| Command | What it does |
|---|---|
| `uv sync` (in `backend`) | Install the workspace and its tools |
| `uv run python scripts/tasks.py check` (in `backend`) | ruff, format check, mypy and pytest, all four |
| `uv run python scripts/tasks.py test` (in `backend`) | The test suite only |
| `uv run python scripts/tasks.py lint` (in `backend`) | ruff check and format check |
| `uv run python scripts/tasks.py typecheck` (in `backend`) | mypy in strict mode |
| `uv run python scripts/tasks.py coverage` (in `backend`) | Tests with the Gate 3 coverage floor |
| `uv run python scripts/tasks.py migrate` (in `backend`) | Apply the database migrations |
| `uv run python scripts/tasks.py run` (in `backend`) | Migrate, then serve on `127.0.0.1:8000` |
| `uv run python scripts/clean_check.py` (in `backend`) | Prove a fresh export of HEAD installs, migrates with `DATABASE_URL` set, and serves end to end |
| `uv run python scripts/backup.py backup` (in `backend`) | Copy the database and write a manifest with its sha256 |
| `uv run python scripts/backup.py verify --from DIR` (in `backend`) | Check a backup against its manifest |
| `uv run python scripts/backup.py restore --from DIR` (in `backend`) | Restore a backup; `--force` replaces an existing database |
| `uv run python scripts/tasks.py bench` (in `backend`) | Measure the local models again |
| `uv run python scripts/tasks.py security` (in `backend`) | `pip-audit` on the backend and `npm audit --omit=dev` on the page |
| `uv run python scripts/tasks.py clean` (in `backend`) | Remove tool caches |
| `uv run python scripts/tasks.py companion` (in `backend`) | Open the small floating Sky sprite on the desktop |
| `npm run e2e` (in `frontend`) | Playwright test against a fake-provider API |
| `npm run build` (in `frontend`) | Type-check and build the page into `frontend/dist` |
| `npm run api:types` (in `frontend`) | Regenerate the types from the exported OpenAPI schema |
| `npm run api:export` (in `frontend`) | Write the API's schema to `frontend/openapi.json` |

The same commands work in cmd, PowerShell, Git Bash and WSL. `make` only forwards
to the runner, from `backend/`.

## Desktop companion

`uv run python scripts/tasks.py companion` opens a little borderless sprite that
floats over the desktop instead of sitting in a browser tab. No title bar, no
taskbar button, a transparent background — you drag it anywhere with the mouse,
its mouth moves with the speech and its status words stay in sync with the chat
page. It is drawn in code tonight; Phase 6B will replace the drawing with the
Figma art, and the words underneath it come from the same mood names the page
uses. It is optional, off by default, and it only works on a desktop that can
open a window (not a headless server).

## Configuration

Copy `backend/.env.example` to `backend/.env`; blank values fall back to the defaults.

| Variable | Default | Purpose |
|---|---|---|
| `SKYLAR_ACCESS_TOKEN` | none | Required. The bearer token for every data route |
| `SKYLAR_ALLOW_UNAUTHENTICATED` | `0` | Set to `1` to run an open API on purpose |
| `SKYLAR_PROVIDER` | `ollama` | `ollama`, or `fake` for tests and offline demos |
| `OLLAMA_MODEL` | `llama3.2:1b` | The model that answers |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Where Ollama listens |
| `LLM_FIRST_TOKEN_TIMEOUT_S` | `300` | Seconds allowed for the first token, including a cold model load; later token gaps are cut off after 60 s |
| `LLM_MODE` | `local-only` | `cloud` allows the fallback provider |
| `MONTHLY_CLOUD_BUDGET` | `0` | Dollars; zero means the cloud is never called |
| `OPENAI_API_KEY` | empty | Only used in cloud mode |
| `DATABASE_URL` | empty | PostgreSQL URL; empty means the SQLite file |
| `SKYLAR_DATABASE` | `data/skylar.db` | The SQLite file used when `DATABASE_URL` is empty |
| `WORKSPACE_DIR` | `workspace/` | The only folder file tools may touch (Phase 9) |
| `CORS_ORIGINS` | local Vite and API origins | Comma-separated browser origins allowed to call the API |
| `MAX_REQUEST_BYTES` | `1000000` | Bodies larger than this get 413 |
| `RATE_LIMIT_PER_MINUTE` | `120` | Requests per client per minute |
| `CHAT_RATE_LIMIT_PER_MINUTE` | `12` | Chat turns per client per minute |
| `CONTEXT_WINDOW` | `20` | Messages kept word for word |
| `CONTEXT_MAX_CHARS` | `24000` | A second cap, so one huge message cannot fill the prompt |
| `VOICE_ENABLED` | `1` | `0` turns both speech engines off; the page disables the microphone and says why |
| `WHISPER_MODEL` | `tiny.en` | Speech-to-text model; `base` is more tolerant of accents but about twice as slow |
| `WHISPER_CPU_THREADS` | `2` | Whisper threads; two measured faster than four on this CPU |
| `WHISPER_LANGUAGE` | empty | Empty means detect the language |
| `PIPER_VOICE` | `en_US-lessac-medium` | Piper voice; its `.onnx` and `.json` live in `VOICE_DIR` |
| `VOICE_DIR` | `voices/` | Where Piper voice files are downloaded (git-ignored) |
| `SPEECH_SPEED` | `1.0` | Default speaking speed, 0.5 to 2.0 |
| `PIPER_BINARY` | `piper` | The Piper program the resident worker and the fallback CLI call |
| `MEMORY_ENABLED` | `1` | `0` stops memory from being saved or recalled in chat |
| `EMBEDDING_PROVIDER` | `ollama` | `hashing` is the offline stand-in used by the tests |
| `EMBEDDING_MODEL` | `nomic-embed-text` | The local embedding model; 768 dimensions |
| `MEMORY_TOKEN_BUDGET` | `600` | Hard cap on the memory block in a prompt |
| `MEMORY_MAX_ITEMS` | `6` | Most memories recalled for one question |
| `MEMORY_MIN_SCORE` | `0.15` | Cosine score below which a memory is treated as unrelated |
| `KNOWLEDGE_ENABLED` | `1` | `0` stops document passages from being searched or cited |
| `KNOWLEDGE_TOKEN_BUDGET` | `900` | Hard cap on the document block in a prompt |
| `KNOWLEDGE_MAX_ITEMS` | `4` | Most passages cited for one question |
| `KNOWLEDGE_MIN_SCORE` | `0.2` | Cosine score below which a passage is not cited |
| `MAX_DOCUMENT_BYTES` | `20971520` | Upload cap for `/api/documents`, separate from the JSON body cap |

## Project Structure

```text
skylar/
  backend/                  the Python service, its own uv workspace
    api/                    FastAPI service
      skylar_api/
        main.py             app factory, routes, streaming chat
        runs.py             the live runs the Stop contract needs
        db.py               async SQLAlchemy engine and queries
        models.py           conversations, messages, memories, documents,
                            chunks, settings, audit_events
        context.py          sliding window and summary
        limits.py           body cap and rate limiter
        errors.py           the one JSON error shape
        static/             the small test page
      migrations/           Alembic environment and versions
    packages/               small pieces with one job each
      core/                 settings, logging, errors, types, prompts, untrusted text
      llm/                  providers, router, retries, fallback, budget
      tools/                tool registry, permission gate, audit log
      memory/               scopes, embeddings, ranking, chunking, document storage
      voice/                Whisper in, Piper out behind two interfaces
      research/ agents/     later phases (8 and 10); agents imports as skylar_agents
    tests/                  tests across packages, plus fixtures/untrusted/
    scripts/                task runner, benchmarks, OpenAPI export, evaluation
    prompts/                the instructions given to the model, as files
    agents/ skills/         agent and skill definitions (Phase 10)
    pyproject.toml uv.lock  the workspace and its lock
    data/ workspace/ voices/ local state: the database, the file tools' folder,
                            and the Piper voices (all git-ignored)
  frontend/                 React + TypeScript page (Vite), its own npm project
    src/api/                typed client, SSE reader, generated schema
    src/components/         chat, voice, threads, selector, activity, settings,
                            approvals, memory, knowledge, token gate
    e2e/                    Playwright test
    openapi.json            the API schema the types are generated from
  modules/                  optional isolated sub-modules; sentinelmind is spec only
    sentinelmind/           the SentinelMind spec and its research notes
  idea/                     the specification, split into ten linked parts
    README.md               index, reading guide and status
    part-01 ... part-10     vision, machine, voice, apps, plan, costs, appendices
    benchmarks/             raw measured results quoted by Appendix L
  setup/                    the machine, not the product
    environment.md          this laptop measured, and what it can run
    free-gpu.md             free online GPUs, their limits and the workflow
    agentic-ai.md           whether an agent can drive all your apps
```

## Documentation

The specification is one document in ten parts. Start at
[`idea/README.md`](idea/README.md) for the index and the honest status; the part
you will use most while coding is
[`idea/part-06-implementation-plan.md`](idea/part-06-implementation-plan.md),
which holds the phases, the gates and the only ledger of what is done.

The machine has its own folder: [`setup/`](setup/README.md) explains what this
laptop can actually run, which free GPUs are worth using, and how far an
app-linking agent can go.

## API

Every data route needs `Authorization: Bearer <token>`. The page `/` is public so
the token field can appear.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | The web page (or the Phase 2B page before `npm run build`) |
| GET | `/health` | Status, provider and model |
| GET | `/version` | API version, build commit, Python version |
| GET | `/api/messages?conversation_id=` | Saved turns, oldest first |
| GET | `/api/conversations` | Threads, newest activity first |
| GET | `/api/models` | Models that may answer now, one marked `selected` |
| GET | `/api/audit?limit=` | Stored audit events, newest first |
| GET | `/api/settings` | Answering model, provider, routing mode and default |
| PUT | `/api/settings` | Select a model (`{"model": null}` resets) |
| POST | `/api/chat` | Stream an answer (also available as `/chat`) |
| POST | `/api/runs/{run_id}/stop` | Ask one run to stop |
| GET | `/api/memories?scope=&status=&q=` | Memories, newest first, narrowed by substring |
| GET | `/api/memories/export` | Every memory as JSON, without the vectors |
| GET | `/api/export` | Every conversation, message, memory, document, task, run and audit row as JSON, without the vectors |
| DELETE | `/api/data?confirm=delete-everything` | Delete every stored row; the query string is the confirmation |
| POST | `/api/memories` | Save a memory; a `shared` write becomes a proposal |
| PUT | `/api/memories/{id}` | Edit a memory's text and re-embed it |
| DELETE | `/api/memories/{id}` | Delete a memory; retrieval cannot find it afterwards |
| POST | `/api/memories/{id}/approve` · `/reject` | Review a proposed shared memory |
| GET | `/api/documents` | Uploaded documents, newest first |
| POST | `/api/documents?name=` | Upload a PDF or DOCX as the raw body |
| DELETE | `/api/documents/{id}` | Delete a document and every chunk |
| GET | `/api/voice` | Whether the speech engines are available |
| POST | `/api/voice/transcribe` | Raw audio in, text out |
| POST | `/api/voice/speak` | Text in, WAV out |

Chat returns server-sent events: `{"run_id": "…"}` first (so the page can stop
it), `{"delta": "…"}` while text arrives, then
`{"done": true, "message_id": …, "model": …}`, `{"stopped": true}` or
`{"error": "…"}`. A closed tab stops the model and saves the partial answer.

Errors always look like this, with a real status code:

```json
{"error": {"code": "unauthorized", "message": "invalid or missing token", "request_id": "6f2a…"}}
```

400 invalid input · 401 missing or wrong token · 404 unknown route · 413 body too
large · 429 rate limited (with `Retry-After`) · 500 unexpected · 503 model down.

## Limitations

- **The Figma avatar (6B) is not drawn.** The page's Sky is a code-drawn cloud
  sprite with idle, listening, thinking and speaking poses, so the Figma artwork
  would replace its shapes, not its behaviour. The approval-waiting and error
  poses are not drawn. Backups are not encrypted, and the PostgreSQL restore path
  is written but untested. The unsupported-claim check is lexical, not entailment.
- **The listening pose was tested with a fake recorder.** Playwright drives a
  streamed reply and reduced motion, but a real voice exchange was not run. The
  mouth follows the audio analyser, and no test plays real audio. A small desktop
  companion (the floating sprite) is a separate script — drawn in code, off by
  default, and not the Figma avatar. The wake word is optional and also unbuilt.
- **Retrieval is a hybrid scan.** BM25 over the words and cosine over the vectors are
  fused with Reciprocal Rank Fusion in Python, over every scoped row (ADR-015, ADR-016).
  That is honest at a few hundred memories and chunks; an FTS5 index is the next step
  when the corpus outgrows one query, and pgvector stays deferred. A query made only of
  stopwords ("what is it") has no words to rank on, so the vectors alone decide it.
- **SQLite is the default store, not a production one.** Point `DATABASE_URL` at a
  PostgreSQL you run to use the real backend; anything PostgreSQL-specific has to
  be checked against that database.
- **The egress audit covers chat.** A passing test wraps every socket and allows
  only loopback during a streamed chat. The research-run half waits for Phase 8.
- **The Memory and Knowledge tabs are tested, not toured.** They are covered by
  component tests, and Playwright drives chat at desktop and phone width; the two new
  tabs were not clicked through by hand in a browser, and the microphone path is
  covered by component tests rather than a recorded real-browser session.

## Lessons Learned and Challenges

- **A virtual root installs nothing.** `uv sync` leaves the root package empty
  because it is a virtual project; the workspace members are what get installed,
  and `--all-packages` is what keeps a fresh install from coming up bare.
- **SQLite on a Windows drive is slow.** Keeping the file small, and moving to
  PostgreSQL when it grows, avoids a filesystem path that makes every write feel
  sticky.
- **A closed tab kept costing CPU.** The first stream had no cancellation handle,
  so Ollama kept generating into a stream nobody read. Closing the provider
  generator and saving the partial answer fixed it.
- **Summarising is not free.** Folding old turns into a summary is itself a model
  call, so it happens once per window, is stored, and is allowed to fail without
  breaking the chat.
- **Failing closed is a feature.** Making the token optional was convenient and
  wrong for a program with local file access; the API now refuses to start
  without one.
- **One error shape beats five.** Controllers used to invent their own replies.
  A single handler now keeps internal paths in the log and a stable code in the
  response.

## Roadmap

- [x] Repository foundation, quality checks and secret scanning
- [x] Core kernel: settings, logging, errors, models, providers, router
- [x] Tool registry, permission gate and audit log
- [x] Backend and chat: streaming, saved history, PostgreSQL, token auth, limits
- [x] React web interface: chat, threads, model selector, activity, settings, Stop
- [x] Voice in and out (the friendly avatar is still open)
- [x] Shared memory and document Q&A with citations
- [x] Web research with injection defences
- [x] Safe tools and one agent loop
- [x] Small agents, task board and coordinator
- [x] Hardening, backups and a one-command start

## Licence

MIT, so you can use, change and share the code. See [LICENSE](LICENSE).
