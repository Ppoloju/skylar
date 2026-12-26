# SKYLAR

**A private helper that runs on your own computer.**

[![Python](https://img.shields.io/badge/python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

> **Prototype.** The backend, the web page, voice, memory, document Q&A,
> tools, five agents and web research work and are tested. The tag is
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
- Web research. Pick Research in the composer. Answers list their source
  links and flag claims the sources do not support.
- Five agents share a task board.
- DevPilot (M12) scans a repository read-only. You can open and download saved
  JSON, Markdown or SARIF reports, review baseline findings and compare two scans
  by rule and severity. It supports Git-changed-only scans, a chosen commit range,
  baselines for known findings, dependency advisories, shell/container checks,
  dependency, config and Python security checks, high-entropy secret redaction,
  and `.devpilotignore`. Scan tasks and idempotency records survive a restart,
  `repo.next` accepts a limit and covers every scanner rule, and `contract.check`
  is a static readiness checklist. The DevPilot page watches
  `POST /api/modules/m12/scan/stream` for scan progress, and its Stop button
  aborts the stream; the route records scan history and audit, sends keepalive
  comments on quiet streams and cancels the module task when the client
  disconnects. A small Model page streams `llm.complete` through
  `POST /api/modules/llm/complete/stream` and shows the provider, model and
  guard warnings. The page keeps a short scan history
  and hides report and compare controls the module does not offer. The Modules
  page shows M12 and E03 LLM health, version and capabilities. One
  browser test (`frontend/e2e/streams.spec.ts`) watches both streams through
  these routes with the real M12 and LLM modules running in standalone loopback
  mode. It runs when both module folders are present and you set
  `SKYLAR_E2E_REAL_M12=1 SKYLAR_E2E_REAL_LLM=1`; in CI it runs on desktop and
  phone sizes when both `M12_CHECKOUT_TOKEN` and `LLM_CHECKOUT_TOKEN` secrets
  are set, and the same job runs `tests/test_module_token_live.py` against both
  live modules. A backend test compares the live OpenAPI schema to
  `frontend/openapi.json` and checks the generated `schema.d.ts` has both stream
  routes. The E03 LLM
  module is the local model gateway: it offers `llm.complete`, `llm.route`,
  `llm.catalog` (configured and installed Ollama models), `llm.embed`
  (configurable Ollama embedding model), `llm.batch` and `llm.reset`. It has
  default-deny egress, an optional monthly cloud budget, untrusted provenance on
  model text, persistent async task state and a live loopback Ollama check. The real M12
  browser workflow runs on every push and pull request; set `M12_CHECKOUT_TOKEN`
  if the module repository is private. Without the secret, the job logs a skip
  notice and stays green without trying a private checkout. The M12 token commands support rotation,
  revocation and a local audit trail.
- Doctor and network checks: `scripts/doctor.py` checks the database, token,
  Ollama and the M12 module (including its contract version) when the network
  switch is on.
- Rotate central module tokens without editing `.env`: `uv run python
  scripts/module_tokens.py rotate --module m12 --label <label>` (or `--module
  llm`) writes the active plain token to the ignored `SKYLAR_MODULE_TOKEN_DIR`
  file, stores only its SHA-256 hash in `module_tokens`, and syncs the same
  hash into the module's hash-only `tokens.json`. The module accepts the new
  token without a restart; `revoke` makes that token return 401 in the module,
  writes `bootstrap_revoked: true` into the module's `tokens.json` so the
  environment bootstrap hash also returns 401, and clears the runtime token
  when it was active. A later rotation keeps the bootstrap revoked and adds a
  new active token. `list` and `audit` show state and central audit events; the
  plain token is never printed or logged.
- Manage module tokens from the page's Modules view or the master-token API:
  `GET /api/modules/tokens`, `POST /api/modules/tokens/rotate`,
  `POST /api/modules/tokens/revoke` and `GET /api/modules/tokens/audit`.
  The page lists status and a short fingerprint, rotates with a label, revokes
  labels and shows token audit events. The database stores only SHA-256 hashes;
  plain tokens stay in the protected runtime file and are never returned.
- Load the module registry from `config/modules.yaml`: `load_registry` accepts
  only SHA-256 `auth.token_hash` values and refuses plain token fields without
  echoing values. It also rejects credentials or a query or fragment in a URL,
  plain HTTP off loopback, paths outside `SKYLAR_HOME/modules/<id>`, non-finite
  limits and a non-integer version. `start_module` reads the protected runtime
  token and injects it into the child environment as `SKYLAR_MODULE_<ID>_TOKEN`;
  it is never put on the process command line. All central `SKYLAR_*` settings,
  provider keys, `DATABASE_URL` and inherited module token variables are removed
  from the child environment; a disabled module or a record without a token
  hash is refused. At central app startup, `create_app` loads the registry,
  starts every enabled module with a `start` block and stops those child
  processes on shutdown. A failed start is logged and isolated; an invalid
  registry stops startup. `on_demand` scheduling and health polling are not
  built yet, so every enabled `start` block starts at startup.
- Install as an app. The built page has a web app manifest, icons and a plain
  offline page. The service worker caches only the app shell, never chat
  data. It needs a secure origin (HTTPS or localhost) and the backend must
  run to answer.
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
- The database file itself is not encrypted. Anyone who can read
  `backend/data/skylar.db` reads every chat and memory, so keep disk
  encryption on. On Windows, check it with `manage-bde -status` in an
  administrator terminal; the status line should say `Protection On`.
- A run that has read a private file and a web page may not call a tool that
  can send data out. The tool is refused and the audit log says
  `lethal-trio`.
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

## Restore a backup

A backup you never restored is only a hope. Run these from `backend/`.

Set the passphrase first. It is the one the backup was made with.

```bash
# Git Bash and macOS
export SKYLAR_BACKUP_PASSPHRASE='the passphrase'
```

```powershell
# PowerShell
$env:SKYLAR_BACKUP_PASSPHRASE = 'the passphrase'
```

Backups also copy module data folders (`modules/*/data`) when they exist.
`verify` checks their hashes, and `restore` puts them back (use `--modules-root`
to choose another folder; it refuses to overwrite unless `--force` is given).

Then check the copy and put it back:

```bash
uv run python scripts/backup.py verify --from backups/skylar-20261214-025545
uv run python scripts/backup.py restore --from backups/skylar-20261214-025545 \
  --database-url sqlite+aiosqlite:///D:/skylar/backend/data/restored.db
```

Point the app at the restored file and start it:

```bash
set DATABASE_URL=sqlite+aiosqlite:///D:/skylar/backend/data/restored.db
uv run python scripts/tasks.py run
```

Open the page and check one chat and one memory. When the copy looks right,
stop the app, set `DATABASE_URL` back, and rename `restored.db` over
`skylar.db` if you want to keep it.

Proven on 14 December 2026: a copy was made, moved to a different folder,
verified and restored into a new file there. The restored file held the same
1 conversation and 4 messages as the source, and the API served that file with
`/api/conversations` and `/api/memories` both answering 200.

Limits, said plainly: the copy stayed on this machine, so a restore on a second
computer is untested. The PostgreSQL branch was proven on 18 December 2026
against PostgreSQL 16.2: an encrypted backup and restore passed through
`DATABASE_URL` (the backup script needs `pg_dump` and `pg_restore` on PATH). A
wrong passphrase fails with "wrong passphrase, or the file has changed" and
changes nothing. The module token migration, rotation and revocation also passed
on PostgreSQL 16.2, and the CI `postgres` job runs those checks on `postgres:16`
with `SKYLAR_TEST_DATABASE_URL`.

## If something goes wrong (incident runbook)

Use this when the token, a file or the machine may be in the wrong hands. Do
what you can. Each step works on its own.

1. **Stop all work.** Open Settings and click **Stop everything**. The kill
   switch stops every open run, and chat, agents and voice answer 503 until you
   release it. Click **Release kill switch** when it is safe to start again.
   From a terminal, with your token:

   ```bash
   curl -X POST http://127.0.0.1:8000/api/kill-switch -H "Authorization: Bearer <token>"
   curl -X DELETE http://127.0.0.1:8000/api/kill-switch -H "Authorization: Bearer <token>"
   ```

   To cut the microphone and all network use too, stop the app (Ctrl+C in the
   terminal that runs it). A stopped app opens no port.

2. **Revoke Google tokens.** SKYLAR does not connect to Google today, so there
   is nothing to revoke. If you add Google access later, remove SKYLAR at
   https://myaccount.google.com/permissions and delete the stored token from
   `backend/.env`.

3. **Rotate the keys.** Make a new access token (Install step 3 prints one),
   put it in `backend/.env` and restart the app. The old token answers 401 at
   once. The backup passphrase is a key too: to change it, set the new one in
   `SKYLAR_BACKUP_PASSPHRASE` and take a new backup. Old copies still need the
   old passphrase. Keep the new passphrase somewhere else.

4. **Restore the vault from a backup.** The vault is the database file:
   `backend/data/skylar.db` holds chats, memories, documents, tasks, runs and
   audit rows. Follow [Restore a backup](#restore-a-backup). Then open the page
   and check one chat and one memory.

5. **Review the audit log.** Open the **Activity** view in the page. It lists
   the last 100 events (suggested, approved, denied, attempted, completed,
   failed) with names and no secret values. For more, use the token:

   ```bash
   curl "http://127.0.0.1:8000/api/audit?limit=500" -H "Authorization: Bearer <token>"
   ```

   Look for actions you did not do.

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
| `uv run python scripts/doctor.py` | Offline readiness check (database, token, network checks when enabled) |
| `uv run python scripts/airgap_bundle.py --verify --target <folder>` | Check an offline bundle's files and hashes (the bundle includes module source folders) |
| `uv run python scripts/tasks.py module-updates` | Check module repositories for updates (needs network) |
| `npm run build` (in `frontend/`) | Build the web page |
| `npm run e2e` (in `frontend/`) | Browser tests |

## Configuration

Copy `backend/.env.example` to `backend/.env`. Blank values use defaults.

SKYLAR is offline by default. `SKYLAR_NETWORK_ALLOWED=0` stops Ollama calls,
module health and scan calls, security audits, module update checks and
frontend `npm ci` checks. Set it to `1` only when you want those calls.

| Variable | Default | What it does |
|---|---|---|
| `SKYLAR_ACCESS_TOKEN` | none | Required, at least 24 characters. The token for every data route |
| `SKYLAR_ALLOW_UNAUTHENTICATED` | `0` | Set `1` to run an open API on purpose |
| `SKYLAR_NETWORK_ALLOWED` | `0` | Set `1` to allow all outbound calls (Ollama, modules, audits, frontend builds) |
| `SKYLAR_PROVIDER` | `fake` | `ollama` or `fake`; `ollama` needs network |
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
  modules/   Optional isolated sub-modules (SentinelMind: specified, not built)
  docs/      Architecture, research, roadmap and audit documentation
```

## Legal note

SKYLAR does not bundle Graphify. Graphify is only mentioned in the idea
notes as inspiration. All code here is written for this project and is MIT
licensed. If you add third-party code, check its licence first.

## Licence

MIT. See [LICENSE](LICENSE).
