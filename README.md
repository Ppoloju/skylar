# SKYLAR

**A private personal assistant that runs on your own computer.**

[![Python](https://img.shields.io/badge/python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

[Report a Bug](https://github.com/Ppoloju/skylar/issues)

> **Building in progress.** The backend and its chat API work and are tested. The
> real web interface, voice, memory, research and agents are still to come. This
> README says exactly what works today and what does not.

## About the Project

Most assistants are cloud services: they need an account, an API key and an
internet connection, and they see everything you type. SKYLAR explores the
opposite approach. The model runs on your machine through Ollama, the
conversation is stored in a database you own, and the default monthly cloud
budget is zero. Nothing is sent anywhere unless you turn cloud mode on yourself.

What exists today is the backend: a FastAPI service that streams a local model's
answer token by token, saves every message, keeps the prompt small by summarising
old turns, and refuses to answer anyone without the access token. It runs either
directly on Windows or as two small containers (API plus PostgreSQL) with CPU and
memory caps, so the rest of the laptop stays usable.

Building it also meant solving practical problems: a workspace where the root
package installs nothing, a SQLite file that resets a spending cap on every
restart, a stream that keeps generating after the browser tab closes, and one
error shape for a page that should never have to read a traceback.

## Built With

| Layer | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic v2, Uvicorn (one worker) |
| Data | SQLAlchemy 2 (async), Alembic migrations, PostgreSQL 16 in Docker, SQLite for tests |
| Models | Ollama locally (`llama3.2:1b` by default); an OpenAI-compatible cloud provider exists but is off unless you ask for it |
| Security | Single-user bearer token, deny-by-default tool gate from Phase 3, secret redaction in logs |
| Tooling | uv workspace, ruff, mypy (strict), pytest, pre-commit, gitleaks, GitHub Actions |
| Deployment | Docker Compose: the API plus PostgreSQL, each with its own caps |

## Key Features

- **Local streaming chat.** A question goes to Ollama and the answer appears as it
  is written, as server-sent events.
- **Saved history.** Messages live in PostgreSQL (SQLite in tests) and are still
  there after the API restarts.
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
- **Honest tests.** 139 tests, no network and no model cost, including a socket
  guard that fails if a chat makes an outbound connection.

## Getting Started

### Prerequisites

- Python 3.12 and [uv](https://docs.astral.sh/uv/)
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
without Docker.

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
  packages/                 small pieces with one job each
    core/                   settings, logging, errors, types, prompts, untrusted text
    llm/                    providers, router, retries, fallback, budget
    tools/                  tool registry, permission gate, audit log
    memory/ voice/ research/ agents/   later phases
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
| GET | `/` | The small test page |
| GET | `/health` | Status, provider and model |
| GET | `/version` | API version, build commit, Python version |
| GET | `/api/messages?conversation_id=` | Saved turns, oldest first |
| GET | `/api/conversations` | Threads, newest activity first |
| POST | `/api/chat` | Stream an answer (also available as `/chat`) |

Chat returns server-sent events: `{"delta": "…"}` while text arrives, then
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

- **No real interface yet.** There is one plain test page and a JSON API; the
  React dashboard is Phase 5.
- **Chat only.** Voice, memory, document Q&A, web research, tools and agents do
  not exist yet. Nothing here claims otherwise.
- **Stop means "close the tab".** A disconnect halts the stream and saves the
  partial answer. The explicit Stop button and endpoint arrive in Phase 5.
- **SQLite is a test database.** PostgreSQL is the real store; anything
  PostgreSQL-specific has to be checked in the container.
- **The egress audit covers chat.** A passing test wraps every socket and allows
  only loopback during a streamed chat. The research-run half waits for Phase 8.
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
- [ ] React web interface: chat, approvals, activity, settings, Stop button
- [ ] Voice in and out, and the friendly avatar
- [ ] Shared memory and document Q&A with citations
- [ ] Web research with injection defences
- [ ] Safe tools and one agent loop
- [ ] Small agents, task board and coordinator
- [ ] Hardening, backups and a one-command start

## Licence

MIT, so you can use, change and share the code. See [LICENSE](LICENSE).
