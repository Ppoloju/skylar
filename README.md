# SKYLAR

**A private personal assistant that runs on your own computer.**

[![Python](https://img.shields.io/badge/python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

[Report a Bug](https://github.com/Ppoloju/skylar/issues)

> **Building in progress.** The backend, the chat API and the React web interface
> work and are tested, with voice in and out, scoped memory and document Q&A.
> Web research, tools and agents are still to come. This README says exactly what
> works today and what does not.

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
the model selector, the audit log and settings. Voice runs in the same page:
push-to-talk through Whisper and spoken replies through Piper. Memory is scoped
and reviewable, and an uploaded PDF or DOCX is searched locally and cited by file
and page. Both halves are served from one origin. It runs either directly on
Windows or as two small containers (API plus PostgreSQL) with CPU and memory
caps, so the rest of the laptop stays usable.

Building it also meant solving practical problems: a workspace where the root
package installs nothing, a SQLite file that resets a spending cap on every
restart, a stream that keeps generating after the browser tab closes, and one
error shape for a page that should never have to read a traceback.

## Built With

| Layer | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic v2, Uvicorn (one worker) |
| Frontend | React 19, TypeScript, Vite 8; Vitest and Playwright for tests |
| Data | SQLAlchemy 2 (async), Alembic migrations, PostgreSQL 16 in Docker, SQLite for tests |
| Models | Ollama locally (`llama3.2:1b` by default); an OpenAI-compatible cloud provider exists but is off unless you ask for it |
| Retrieval | Ollama `nomic-embed-text` embeddings (768), cosine ranking in Python, pypdf and python-docx for uploads, a hard token budget |
| Voice | faster-whisper `tiny.en` in, Piper `en_US-lessac-medium` out through a resident worker |
| Security | Single-user bearer token, deny-by-default tool gate from Phase 3, secret redaction in logs |
| Tooling | uv workspace, ruff, mypy (strict), pytest, pre-commit, gitleaks, GitHub Actions |
| Deployment | Docker Compose: the API plus PostgreSQL, each with its own caps |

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
- **Cheap containers.** One worker, one API process, explicit CPU and memory
  limits, a capped log file, a non-root user, and migrations applied on start.
- **Honest tests.** 233 Python tests, no network and no model cost, including a
  socket guard that fails if a chat makes an outbound connection; 27 Vitest
  component tests and 2 Playwright end-to-end tests for the page.

## Getting Started

### Prerequisites

- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- Node.js 24 and npm, for the web interface
- [Ollama](https://ollama.com/) with one small model pulled, for example
  `ollama pull llama3.2:1b`
- Docker Desktop, only if you want the container setup
- Git

### Installation

Clone the repository and install the Python workspace:

```bash
git clone https://github.com/Ppoloju/skylar.git
cd skylar
uv sync
```

Install and build the web interface once:

```bash
cd apps/web
npm ci
npm run build
cd ../..
```

Create your settings file and put an access token in it:

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Paste that value after `SKYLAR_ACCESS_TOKEN=` in `.env`, then start the API:

```bash
uv run python scripts/tasks.py run
```

Open <http://127.0.0.1:8000> and paste the same token into the page. The API
creates its SQLite tables first through Alembic, so a fresh checkout works
without Docker. Without a built page it serves the small Phase 2B test page
instead, so skipping the web build never breaks the API.

For hot reload while working on the page, leave `tasks.py run` going and start
`npm run dev` in `apps/web`; open <http://127.0.0.1:5173>. Vite proxies `/api`,
`/health` and `/version` to the API, so there is still one origin.

## Scripts

| Command | What it does |
|---|---|
| `uv sync` | Install the workspace and its tools |
| `uv run python scripts/tasks.py check` | ruff, format check, mypy and pytest, all four |
| `uv run python scripts/tasks.py test` | The test suite only |
| `uv run python scripts/tasks.py lint` | ruff check and format check |
| `uv run python scripts/tasks.py typecheck` | mypy in strict mode |
| `uv run python scripts/tasks.py coverage` | Tests with the Gate 3 coverage floor |
| `uv run python scripts/tasks.py migrate` | Apply the database migrations |
| `uv run python scripts/tasks.py run` | Migrate, then serve on `127.0.0.1:8000` |
| `uv run python scripts/tasks.py bench` | Measure the local models again |
| `uv run python scripts/tasks.py clean` | Remove tool caches |
| `npm test` (in `apps/web`) | Vitest component tests |
| `npm run e2e` (in `apps/web`) | Playwright test against a fake-provider API |
| `npm run build` (in `apps/web`) | Type-check and build the page into `apps/web/dist` |
| `npm run api:types` (in `apps/web`) | Regenerate the types from the exported OpenAPI schema |

The same commands work in cmd, PowerShell, Git Bash and WSL. `make` only forwards
to this runner.

## Configuration

Copy `.env.example` to `.env`; blank values fall back to the defaults.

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
| `DATABASE_URL` | empty | PostgreSQL in Docker; empty means the SQLite file |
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
| `POSTGRES_PASSWORD` | local-only value | Password for the database container |

## Project Structure

```text
skylar/
  apps/api/                 FastAPI service
    skylar_api/
      main.py               app factory, routes, streaming chat
      db.py                 async SQLAlchemy engine and queries
      models.py             conversations, messages, settings, audit_events
      context.py            sliding window and summary
      limits.py             body cap and rate limiter
      errors.py             the one JSON error shape
      static/               the small test page
    migrations/             Alembic environment and versions
    entrypoint.sh           migrate, then start uvicorn
  apps/web/                 React + TypeScript page (Vite)
    src/api/                typed client, SSE reader, generated schema
    src/components/         chat, threads, selector, activity, settings, approvals
    e2e/                    Playwright test
  packages/                 small pieces with one job each
    core/                   settings, logging, errors, types, prompts, untrusted text
    llm/                    providers, router, retries, fallback, budget
    tools/                  tool registry, permission gate, audit log
    memory/                 scopes, embeddings, ranking, chunking, document storage
    voice/                  Whisper in, Piper out behind two interfaces
    research/ agents/       later phases (8 and 10)
  prompts/                  the instructions given to the model, as files
  tests/                    tests across packages
  docs/                     Docker notes, benchmarks, environment, reference notes
  idea/                     the design documents and the plan
```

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

## Docker

The container setup runs PostgreSQL and the API with no development servers.

```bash
docker compose up -d --build   # build and start
docker compose ps              # status
docker compose logs -f api     # follow the API log
docker compose stop            # free the resources when idle
docker compose down            # remove containers, keep the data
docker compose down -v         # remove containers and the stored data
```

App: <http://127.0.0.1:8000> · API: <http://127.0.0.1:8000>. Both the API port and
the database are loopback/private: the API is published only on `127.0.0.1`, and
PostgreSQL is not published at all.

The API is capped at 0.50 CPU / 512 MB and PostgreSQL at 0.25 CPU / 256 MB. The
image runs `alembic upgrade head` before uvicorn, so a fresh volume is ready on
the first request. Data lives in the named volumes `skylar-db` and the
bind-mounted `workspace/` folder.

Ollama stays outside the containers. The API reaches the copy on your machine at
`host.docker.internal:11434`, so models are not downloaded or loaded twice.
[docs/docker.md](docs/docker.md) explains every choice in the table of limits.

## Limitations

- **Web research, tools and agents do not exist yet.** Phase 8 adds search and page
  reading; Phase 9 adds the permission-gated tools and one agent loop; Phase 10 adds
  the small agents and the task board. Nothing here claims otherwise.
- **The avatar is not built.** Phase 6B designs it in Figma; the page has a text
  status instead. The wake word is optional and also unbuilt.
- **Retrieval is an exact scan.** Cosine similarity is computed in Python over every
  stored vector (ADR-015), which is honest at a few hundred memories and chunks. The
  named next step is hybrid lexical-plus-dense retrieval before pgvector (ADR-016).
- **SQLite is a test database.** PostgreSQL is the real store; anything
  PostgreSQL-specific has to be checked in the container. The Docker image was not
  rebuilt after `pypdf` and `python-docx` joined the dependencies.
- **The egress audit covers chat.** A passing test wraps every socket and allows
  only loopback during a streamed chat. The research-run half waits for Phase 8.
- **The Memory and Knowledge tabs are tested, not toured.** They are covered by
  component tests, and Playwright drives chat at desktop and phone width; the two new
  tabs were not clicked through by hand in a browser, and the microphone path is
  covered by component tests rather than a recorded real-browser session.
- **Docker Desktop is needed for the container path**, not for the tests.

## Lessons Learned and Challenges

- **A virtual root installs nothing.** `uv sync --no-dev` produced an empty
  virtualenv for the image, because the root project is virtual and `--no-dev`
  drops the workspace members. `--all-packages` fixed it, and the container
  stopped failing with `exec uvicorn: No such file or directory`.
- **SQLite on a Windows bind mount is slow.** A named volume, and later
  PostgreSQL, avoided a filesystem path that makes every write feel sticky.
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
- [ ] Web research with injection defences
- [ ] Safe tools and one agent loop
- [ ] Small agents, task board and coordinator
- [ ] Hardening, backups and a one-command start

## Licence

MIT, so you can use, change and share the code. See [LICENSE](LICENSE).
