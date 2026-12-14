# SKYLAR

**A private helper that runs on your own computer.**

[![Python](https://img.shields.io/badge/python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

> **Prototype.** The backend, the web page, voice, memory, document Q&A,
> web research, tools and five agents work and are tested. The tag is
> `v0.1-prototype`. This README says what works today and what does not.

## What is SKYLAR?

Most helpers are cloud services. They need an account and an internet
connection, and they see everything you type.

SKYLAR tries the opposite way. The model runs on your machine with Ollama.
The chat is saved in a database you own. By default nothing is sent anywhere.

Today there are two parts: a Python service (FastAPI) and a web page (React).
One command starts both.

## What can it do?

- Chat with a local model. Answers stream word by word.
- Stop a running answer. Only the shown part is saved.
- Keep threads. Old turns are summarised so prompts stay small.
- Voice in and out. Hold a button to talk. Turn on "Speak replies" to hear.
- Memory. Say "remember that ..." and it is stored with a scope.
- Document Q&A. Upload a PDF or DOCX. Answers name file and page.
- Web research. Answers carry numbered links.
- Five agents share a task board.
- A token is needed on every data route. No token means no start.

## What you need

- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- Node.js 24 and npm, for the web page
- [Ollama](https://ollama.com/) with one small model, for example
  `ollama pull llama3.2:1b`
- Git

## Install and run (beginner)

1. Clone and install the backend:

   ```bash
   git clone https://github.com/Ppoloju/skylar.git
   cd skylar/backend
   uv sync
   ```

2. Install and build the web page:

   ```bash
   cd ../frontend
   npm ci
   npm run build
   cd ..
   ```

3. Create settings and a token:

   ```bash
   cd backend
   cp .env.example .env
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

   Paste the printed value after `SKYLAR_ACCESS_TOKEN=` in `backend/.env`.

4. Start:

   ```bash
   uv run python scripts/tasks.py run
   ```

5. Open http://127.0.0.1:8000 and paste the same token.

The API creates its SQLite tables first. A fresh checkout works with no
database server. If you skip the web build, a small test page is served
instead.

## Does Ollama let me speak?

Ollama only writes text. It does not hear or speak.

SKYLAR adds speech around it:

- Hearing: faster-whisper (runs on your CPU).
- Speaking: Piper (runs on your CPU).

So you can talk and hear replies, but the model itself only reads and writes
text.

## Security (read this)

SKYLAR is a prototype for one person on one computer. Before you expose it
to a network, read this.

- The token in `backend/.env` is the only lock. It must be at least 24
  characters; the API will not start with a shorter one.
- By default the API binds to 127.0.0.1 (your machine only).
- Every answer carries a content policy: the page loads nothing from another
  site, and no other site may frame it. The interactive docs page is off, so
  there is no unauthenticated page left.
- Backups are encrypted with a passphrase. You need it to make a copy and
  to restore one. Keep a copy of the passphrase somewhere else.
- Cloud mode sends text to a cloud provider. It is off by default.
- Tools can run commands. Only git, python, pytest and uv are allowed by
  default.
- Uploaded files are read as data, not as instructions, but a model can
  still be tricked by text. Treat uploads as untrusted.

## Your data lives outside Git

The database, the uploads, the backups, the voice files and the workspace
folder stay on your computer. Git ignores them all, so a clone never holds
your chats, your memories or your documents.

Before you push, `git status` should show code and docs only. If it ever
shows `data/`, `backups/`, a `.db` file, a `.wav` file or a `.env` file,
stop and add that path to `.gitignore`.

## Common commands

Run from `backend/` unless noted.

| Command | What it does |
|---|---|
| `uv sync` | Install the backend |
| `uv run python scripts/tasks.py check` | Lint, format, types and tests |
| `uv run python scripts/tasks.py test` | Tests only |
| `uv run python scripts/tasks.py run` | Migrate and serve |
| `uv run python scripts/clean_check.py` | Prove a fresh checkout works |
| `uv run python scripts/backup.py backup` | Copy the database, encrypted |
| `uv run python scripts/backup.py restore --from <folder>` | Put a copy back |
| `npm run build` (in `frontend/`) | Build the web page |
| `npm run e2e` (in `frontend/`) | Browser tests |

## Configuration

Copy `backend/.env.example` to `backend/.env`. Blank values use defaults.

| Variable | Default | What it does |
|---|---|---|
| `SKYLAR_ACCESS_TOKEN` | none | Required, at least 24 characters. The token for every data route |
| `SKYLAR_ALLOW_UNAUTHENTICATED` | `0` | Set `1` to run an open API on purpose |
| `SKYLAR_PROVIDER` | `ollama` | `ollama` or `fake` |
| `OLLAMA_MODEL` | `llama3.2:1b` | The answering model |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Where Ollama listens |
| `LLM_MODE` | `local-only` | `cloud` allows the fallback provider |
| `MONTHLY_CLOUD_BUDGET` | `0` | Dollars; zero means cloud is never called |
| `DATABASE_URL` | empty | PostgreSQL URL; empty means SQLite file |
| `WORKSPACE_DIR` | `workspace/` | The only folder file tools may touch |
| `VOICE_ENABLED` | `1` | `0` turns speech off |
| `MEMORY_ENABLED` | `1` | `0` stops memory |
| `KNOWLEDGE_ENABLED` | `1` | `0` stops document search |
| `SKYLAR_BACKUP_PASSPHRASE` | none | Passphrase for encrypted backups |

See `backend/.env.example` for the full list.

## Project layout

```
skylar/
  backend/   Python service
  frontend/  React page
  idea/      Specification in ten parts
  setup/     Machine notes
```

## Legal note

SKYLAR does not bundle Graphify. Graphify is only mentioned in the idea
notes as inspiration. All code here is written for this project and is MIT
licensed. If you add third-party code, check its licence first.

## Licence

MIT. See [LICENSE](LICENSE).
