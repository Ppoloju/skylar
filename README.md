# SKYLAR

**A private, local-first personal AI assistant that runs on your own computer.**

[![Python](https://img.shields.io/badge/python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

> **Prototype (`v0.1-prototype`).** The central web app and service run today: chat, local model routing, voice, memory, document Q&A, web research, agents, approval-gated tools, encrypted backups, audit events and a partial module system. Two of the planned 28 module repositories exist (E03 LLM and M12 DevPilot). This README states what exists, what is partial and what is planned. Verified status and test results are in the [complete audit](docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md).

## 1. What SKYLAR is

SKYLAR is a single-user personal assistant designed for one laptop. It combines a Python service (FastAPI) and a React web page with local speech tools, a local or optional cloud model provider, persistent memory, document search, web research and agent workflows. Its design goal is private, free, local-first operation. Ollama is optional; the default `fake` provider and network switch let the app run offline.

A larger goal is a modular ecosystem: a central `skylar` platform plus independent module repositories behind a frozen HTTP contract. That modular target is approved but only partly built. See [Major components and modules](#5-major-components-and-modules).

## 2. The problem it addresses

Most assistants are cloud services. They need an account and a network connection, and they process your text, files and memory on someone else's machines.

SKYLAR takes the opposite approach: keep conversations, memories, documents and audit data in a store you own; run speech and retrieval on your computer; and make outbound network access, cloud model use and side-effecting tools explicit opt-in actions. This matters most on a small machine with limited memory and no GPU. The project therefore uses small local models, SQLite by default, and light local components.

## 3. Core capabilities

Implemented in the central application:

- **Chat and conversation history.** Streamed answers, saved threads, stop handling, saved partial answers, sliding context with older-turn summaries and model selection.
- **Local-first model routing.** `fake` provider by default; Ollama and an optional cloud fallback with timeout, retry, monthly budget and `local-only` guard.
- **Voice input and output.** faster-whisper speech-to-text and Piper text-to-speech, exposed through `/api/voice` routes and the web controls.
- **Memory.** User and shared scopes, proposed-memory review, semantic recall with hybrid dense and lexical retrieval, edit/delete, export and review endpoints.
- **Document Q&A.** PDF and DOCX upload, page/chunk extraction, hybrid retrieval and citations that name file and page where available.
- **Web research.** SearXNG default search with fallback, bounded page fetch, claim verification, source list, cache, `/api/research` route and Research mode in Chat.
- **Tools and approvals.** Workspace-confined file tools, URL fetch and an allow-listed command runner; side effects pass through a permission gate and a person's approval. A taint rule blocks outbound tools after private data and untrusted content combine.
- **Agents.** Five agents defined in `backend/agents/*/AGENTS.md` (document, memory-keeper, notes, research, verifier), with skills, task board, coordinator routing, run records, budgets and stop support.
- **Audit and safety controls.** Activity view, audit export, request IDs, structured logs, kill switch, rate limits, body limits, security headers, device tokens and TLS settings.
- **Data ownership tools.** Export all data, delete all data with confirmation, encrypted backup/verify/restore, clean-check, doctor and airgap bundle scripts.
- **Offline-capable web app.** React single-page app with a manifest, service worker for the app shell and an offline page.
- **Module foundation.** Frozen contract v1.0.0, hash-only registry loader, startup process helper, module token rotation/revocation/audit, thin M12 and E03 adapters, and standalone M12/E03 repositories.

Implemented as independent modules:

- **M12 `skylar-module-software-engineering` (DevPilot).** Read-only repository scans (Python AST; token-based JavaScript/TypeScript; basic symbols for several other languages), Git facts, dependency/config/shell/container/secret checks, JSON/Markdown/SARIF reports, scan comparison, `repo.next`, `session.analyse`, static `contract.check`, baseline/rule suppressions and optional tool adapters.
- **E03 `skylar-module-llm`.** Local model gateway with `llm.complete` (sync and stream), `llm.route`, `llm.catalog`, `llm.embed`, `llm.batch` and `llm.reset`; default-deny egress, optional budget, prompt fence/guard warnings and persisted task state.

Planned or not built:

- GraphRAG (planned under M03), SentinelMind runnable code (spec-only inside M14), the other 26 module repositories, a generic module scheduler/router/poller, and Android companion / real-phone verification.

## 4. Architecture at a high level

```text
Browser (React + TypeScript, served from the API origin)
        |
        | same-origin HTTP + SSE, access token or paired device token
        v
FastAPI service (backend/api/skylar_api)
  - chat, research, memory, documents, voice, agents, tasks, runs
  - approvals, audit, kill switch, settings, devices, module tokens
  - middleware: body limits, rate limits, security headers, request IDs
        |
        +--> uv workspace packages:
        |      core, llm, memory, tools, voice, research,
        |      skylar_agents, presence
        |
        +--> local persistence:
        |      SQLite by default, or PostgreSQL via DATABASE_URL
        |      Alembic migrations; data/ and backups/ stay outside Git
        |
        +--> optional module repositories (loopback HTTP, frozen contract):
               M12 DevPilot (read-only scans) and E03 LLM gateway
```

The central platform keeps user authentication, policy, approvals, audit and platform data. Modules use their own data folders and bearer tokens. Modules never need the central database or vault to run. The target architecture and pending work are described in [SKYLAR_MASTER_ARCHITECTURE.md](docs/architecture/SKYLAR_MASTER_ARCHITECTURE.md).

## 5. Major components and modules

| Component | Location | State at audit (2026-12-26–27) |
|---|---|---|
| Central API and web app | `backend/`, `frontend/` | Implemented and tested; still the main product |
| Core packages | `backend/packages/{core,llm,memory,tools,voice,research,agents,presence}` | Implemented; imported by the central API |
| Module test contract | `contracts/modules/v1/` | Frozen v1.0.0: 9 schemas, 24 fixtures, shared test kit and reference app |
| Module templates | `templates/` | Repository and Stage C report templates |
| Module registry configuration | `config/modules.yaml.example` | Example only; no live `config/modules.yaml` exists |
| E03 LLM module | `modules/skylar-module-llm/` (independent repo) | Implemented v0.1.0; central health/stream adapter uses `USE_MODULE_LLM` |
| M12 DevPilot module | `modules/skylar-module-software-engineering/` (independent repo) | Implemented v0.1.0; central scan/report/compare/stream routes and DevPilot view |
| SentinelMind | `modules/sentinelmind/` | Specification only (`mode: mock_only`, no runnable code); planned inside M14 |
| Other E01–E11 and M01–M17 modules | planned repositories | Proposed; not created |

The module inventory, ownership and integration gaps are in [§5 of the complete audit](docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md).

## 6. Technology stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy, Alembic, `uv` workspace with separate packages.
- **Storage:** SQLite by default; PostgreSQL through `DATABASE_URL` (CI has a PostgreSQL 16 parity job).
- **Frontend:** React 19, TypeScript, Vite, same-origin fetch/SSE; Vitest and Playwright for tests.
- **Local AI and speech:** Ollama-compatible local models; faster-whisper for speech-to-text; Piper for text-to-speech; pluggable embedding providers with a hashing fallback.
- **Documents and research:** PDF/DOCX extraction, SQLite research cache and SearXNG-compatible search.
- **Quality tools:** pytest, ruff, mypy, pip-audit, npm audit, gitleaks and GitHub Actions workflows.
- **Module contract:** frozen HTTP/JSON contract v1.0.0 with SSE and async task rules; modules use Python 3.12, FastAPI and uv today.

## 7. Repository structure

```text
skylar/
  README.md            project entry point (this file)
  CONTRIBUTING.md      shared project rules and commit checks
  LICENSE              MIT
  backend/             FastAPI service, packages, tests, scripts, prompts, agents, skills
  frontend/            React + TypeScript page, tests and browser tests
  idea/                authoritative ten-part specification and raw benchmark data
  setup/               machine profile and environment notes
  docs/                architecture, research, roadmap, reports and dated audit
  modules/             optional isolated modules (see notes below)
    sentinelmind/                            specification only
    skylar-module-llm/                       independent Git repo (E03)
    skylar-module-software-engineering/      independent Git repo (M12)
  contracts/           frozen module contract v1 schemas, fixtures and test kit
  templates/           module-repository and Stage C report templates
  config/              registry example and configuration notes
  scripts/             hook installation helper
  .github/workflows/   CI, real-module integration and commit-message checks
```

`modules/skylar-module-llm/` and `modules/skylar-module-software-engineering/` are independent Git repositories with their own remotes, tests and lock files. In this checkout they are untracked nested repositories, **not** registered Git submodules: the central repository has no `.gitmodules`. The central app does not require either module to run. `idea/` is read-only specification material; do not treat it as generated documentation.

## 8. Installation and setup

Prerequisites: Python 3.12, `uv`, Node.js 24 with npm, Git, and (optional) Ollama with a small model such as `llama3.2:1b`. On the development laptop the machine profile is in [setup/environment.md](setup/environment.md).

1. Clone and install the backend:

   ```bash
   git clone https://github.com/Ppoloju/skylar.git
   cd skylar/backend
   uv sync
   ```

2. Build the web page:

   ```bash
   cd ../frontend
   npm ci
   npm run build
   cd ../backend
   ```

3. Create local settings and an access token:

   ```bash
   cp .env.example .env
   uv run python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

   Put the printed value after `SKYLAR_ACCESS_TOKEN=` in `backend/.env`. The token must be at least 24 characters. `.env` is git-ignored; never commit it.

4. Start the service from `backend/`:

   ```bash
   uv run python scripts/tasks.py run
   ```

   Open `http://127.0.0.1:8000` and enter the same token. The first run migrates a local SQLite database. To use Ollama, set `SKYLAR_PROVIDER=ollama`, `SKYLAR_NETWORK_ALLOWED=1` and pull a model such as `ollama pull llama3.2:1b`. Without that, the default `fake` provider works offline.

5. Optional: use the M12 or E03 module. Clone its repository separately into `modules/`, install it with `uv sync`, set its bootstrap token hash (see its README), and enable `USE_MODULE_M12=1` or `USE_MODULE_LLM=1` with `SKYLAR_NETWORK_ALLOWED=1`. The central service does not download or start these modules automatically from the central repo. See [M12 README](modules/skylar-module-software-engineering/README.md) and [E03 README](modules/skylar-module-llm/README.md).

## 9. Configuration and environment variables

Copy `backend/.env.example` to `backend/.env`. Blank values use defaults. The file has full comments and is the authoritative list of names. Important settings:

| Variable | Default | Purpose |
|---|---|---|
| `SKYLAR_ACCESS_TOKEN` | none | Required master token for data routes; at least 24 characters |
| `SKYLAR_ALLOW_UNAUTHENTICATED` | `0` | Set `1` only for a deliberate open local API |
| `SKYLAR_NETWORK_ALLOWED` | `0` | Global outbound network switch; blocks Ollama, module calls and audits when off |
| `SKYLAR_PROVIDER` | `fake` | `fake` offline provider or `ollama` |
| `OLLAMA_MODEL` / `OLLAMA_BASE_URL` | `llama3.2:1b` / `http://127.0.0.1:11434` | Local model name and endpoint |
| `LLM_MODE` | `local-only` | Set `cloud` to allow the optional cloud fallback |
| `MONTHLY_CLOUD_BUDGET` | `0` | Cloud spending cap in dollars; zero disables cloud calls |
| `DATABASE_URL` | empty | PostgreSQL URL; empty uses SQLite under `backend/data/` |
| `WORKSPACE_DIR` | `workspace/` | Only folder file tools may touch |
| `VOICE_ENABLED` | `1` | `0` disables speech |
| `MEMORY_ENABLED` / `KNOWLEDGE_ENABLED` | `1` | Enable or disable memory and document search |
| `SKYLAR_BACKUP_PASSPHRASE` | empty | Passphrase for encrypted backup/restore |
| `SKYLAR_BIND_HOST` | `127.0.0.1` | Bind address; non-loopback requires `SKYLAR_ALLOW_REMOTE=1` and an allow-list entry |
| `SKYLAR_REMOTE_ALLOWLIST` | empty | Allowed remote addresses or CIDRs |
| `SKYLAR_TLS_CERT` / `SKYLAR_TLS_KEY` | empty | Serve HTTPS; also enables HSTS |
| `USE_MODULE_M12` | `0` | Enable the M12 DevPilot adapter (also needs the network switch) |
| `USE_MODULE_LLM` | `0` | Enable the E03 LLM adapter; read from the process environment and **not listed** in `.env.example` |
| `SKYLAR_MODULE_TOKEN_DIR` | protected local runtime folder | Holds active plain module tokens (never the database) |
| `SKYLAR_MODULE_M12_URL` / `SKYLAR_MODULE_LLM_URL` | loopback module ports | Module base URLs |
| `SKYLAR_MODULE_M12_TOKEN` / `SKYLAR_MODULE_LLM_TOKEN` | empty | Legacy bootstrap tokens; prefer central rotation |

Additional operational notes:

- `SEARXNG_URL` points to a SearXNG instance for web research; without it the research search provider has its documented fallback behavior.
- `config/modules.yaml` is optional and absent today. `config/modules.yaml.example` shows the registry shape. The loader accepts only SHA-256 token hashes and rejects unsafe URLs, paths and secrets.
- `docs` and OpenAPI interactive pages are disabled in the app; the React page and API routes are the public surface.
- The full variable list, including tools, voice, context, retrieval and limits, is in [backend/.env.example](backend/.env.example). Registry details are in [config/README.md](config/README.md).

## 10. How to run the application

From `backend/`:

```bash
uv run python scripts/tasks.py run
```

This runs migrations and then starts the API (FastAPI via uvicorn) on the configured host and port, serving the built page at `/`. If the frontend has not been built, a small static test page is served instead. `uv run python scripts/doctor.py` checks the database, token and configured checks; `uv run python scripts/tasks.py migrate` applies migrations only. Optional modules run as separate processes on loopback ports, for example from `modules/skylar-module-software-engineering/`:

```bash
uv sync --frozen
uv run skylar-module-software-engineering
```

## 11. How to run tests

Backend (from `backend/`):

```bash
uv run python scripts/tasks.py check   # ruff check, format check, mypy and pytest
uv run python scripts/tasks.py test    # pytest only
uv run python scripts/tasks.py coverage
uv run python scripts/tasks.py security  # needs SKYLAR_NETWORK_ALLOWED=1
```

Frontend (from `frontend/`):

```bash
npm test          # Vitest component tests
npm run build     # TypeScript check and Vite build
npm run e2e       # Playwright browser tests (after npx playwright install chromium)
```

Each independent module runs its own checks from its folder:

```bash
uv run ruff format --check . && uv run ruff check . && uv run mypy && uv run pytest -q
```

Observed in this audit on 2026-12-27 (IST): backend `tasks.py check` passed (ruff and format clean on 215 files, mypy clean on 75 source files, 826 passed and 4 skipped); both module check commands passed (E03: 113 passed; M12: 100 passed); frontend Vitest passed (62 tests); frontend build passed; Playwright passed 24 tests and skipped 2 (the real-module stream test needs `SKYLAR_E2E_REAL_M12=1` and `SKYLAR_E2E_REAL_LLM=1`). The exact commands and limitations are recorded in [§10 of the complete audit](docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md). Real Ollama/cloud calls, real microphone/speaker checks and a real phone are not covered by this audit run.

## 12. Example workflows and demonstrations

- **Chat:** open Chat, ask a question, watch the answer stream, then press Stop to cancel and keep only the shown text.
- **Remember something:** send `Remember that ...`; SKYLAR stores a user-scope memory. Review and edit memories in Memory.
- **Document Q&A:** open Knowledge, upload a text-layer PDF or DOCX, then ask about it in Chat; the answer lists file and page citations when found.
- **Web research:** choose Research in the Chat composer; SKYLAR searches, fetches permitted pages, lists source links and flags claims that sources do not support. Live search needs configured search access and the network switch on.
- **Voice:** hold the microphone control to transcribe; enable "Speak replies" to hear answers through Piper. This needs local voice dependencies and audio hardware.
- **Tools with approval:** switch Chat to Assist mode and ask for a file or command action; the Approval panel asks before a side-effecting tool runs. Tools stay inside the workspace allow-list.
- **Agents:** open Agents to see the shared task board, coordinator routing and run records. The M12 DevPilot view (when the module is enabled) runs read-only repository scans and opens saved reports; the Model view streams an E03 reply when the LLM module is enabled.
- **Backup and restore:** from `backend/`, set `SKYLAR_BACKUP_PASSPHRASE`, run `uv run python scripts/backup.py backup`, then verify or restore with `--from <folder>`. Run `uv run python scripts/backup.py --help` for all options; backup and module-data tests are in `backend/tests/test_backup.py`.

No benchmark or performance claim in this README comes from a new live run. Raw measurements are in `idea/benchmarks/`, indexed by [docs/research/BENCHMARK_INVENTORY.md](docs/research/BENCHMARK_INVENTORY.md), and are limited to the documented single machine.

## 13. Security and privacy considerations

- **Token gate:** every data route requires a bearer token (master token or a paired device token). A master token shorter than 24 characters stops startup. The API binds to `127.0.0.1` by default.
- **Local-first defaults:** `SKYLAR_NETWORK_ALLOWED=0`, `LLM_MODE=local-only`, zero cloud budget and the `fake` provider keep outbound calls off unless you opt in.
- **Response and browser controls:** CSP restricts resources to the app origin; framing is denied; `nosniff`, `no-referrer`, permissions policy and COOP are set. HSTS is sent only when TLS is configured. Interactive API docs are off.
- **Tools and approvals:** workspace confinement, sensitive-path refusal, argument-bound single-use approvals with a TTL, an allow-list of command names, no shell for `run_command`, timeouts and output caps. The lethal-trio taint rule refuses outbound tools after private data plus untrusted content.
- **Untrusted content:** web pages, uploads, tool output and model text are treated as data, fenced and redaction-aware. Prompt-level fences are not a complete injection classifier.
- **Backups:** backups use AES-256-GCM with a scrypt-derived key from a passphrase. The live SQLite/PostgreSQL database file itself is not encrypted; use disk encryption and keep backups and passphrases separate.
- **Module tokens:** central storage holds only SHA-256 hashes; active plain tokens stay in an ignored runtime file with mode 0600. Rotation, revocation and audit are available. Gap: central registry `scopes` values are not yet enforced by the gateway, though modules can enforce scopes on their own tokens. Module scope is not an OS sandbox.
- **Read-only module default:** M12 DevPilot makes no edits, commits, pushes or deploys by default and does not use the central vault. Optional tool adapters and the pytest adapter are opt-in.
- **Single-user prototype limits:** this is not multi-user isolation or a hardened internet-facing service. Do not expose it beyond loopback without reviewing the remote/TLS settings, tokens and network rules.

## 14. Current implementation status

Verified on 2026-12-27 (IST; details and evidence in the [complete audit](docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md)):

| Area | Status |
|---|---|
| Central FastAPI backend, React page and SSE chat | **IMPLEMENTED** |
| Memory, document Q&A, hybrid retrieval, citations and research | **IMPLEMENTED** (external search/Ollama need local services and network switch; default tests use fakes) |
| Voice STT/TTS, agents, tool approvals, audit, exports, backups, kill switch, device tokens, TLS config | **IMPLEMENTED**; live microphone/speaker, cloud and real-phone checks not re-verified by the offline suite |
| Local-first model routing and configuration | **IMPLEMENTED**; Ollama/cloud live calls require opt-in |
| E03 LLM module and M12 DevPilot module | **IMPLEMENTED** as independent repositories; thin central adapters are optional/behind flags |
| Contract v1.0.0, contract kit, module token rotation/revocation, registry loader and startup process wiring | **IMPLEMENTED**; no live `config/modules.yaml` |
| Generic module scheduler, health poller, capability router, central scope enforcement, cross-module export/delete | **PARTIALLY_IMPLEMENTED / NOT BUILT** |
| GraphRAG, SentinelMind code, other 26 module repositories | **PLANNED / SCAFFOLDED** (SentinelMind is spec-only) |
| Android companion, real-phone Gate 12 check | **OPEN** (Phase 12.7); remote/TLS support exists but this audit did not run a phone test |
| Automated deployment/containers | **NOT IMPLEMENTED** by design for this prototype (no Docker/Kubernetes plan) |

Checks executed in this audit: see §11 and audit §10. Backend check: **826 passed, 4 skipped**; E03: **113 passed**; M12: **100 passed**; frontend Vitest: **62 passed**; frontend build: passed; Playwright: **24 passed, 2 skipped**. The 4 skipped backend tests are environment-gated: PostgreSQL tests need `SKYLAR_TEST_DATABASE_URL` or `DATABASE_URL`, and a symlink test skips where Windows refuses symlinks. The 2 skipped browser tests are the real-module stream test, which needs explicit module flags and checkouts.

## 15. Known limitations

- **Single-user prototype.** No multi-tenant isolation or hardened public deployment; the database file is not encrypted at rest.
- **Module system incomplete.** Two of 28 module repositories exist; no generic scheduler/router/poller; central `config/modules.yaml` is absent; central registry scopes are not enforced by the gateway; E03's `USE_MODULE_LLM` switch is not in `.env.example`; the two module repos are not registered Git submodules.
- **Planned features absent.** GraphRAG, SentinelMind runnable code, the other E/M modules and Android companion are not built. Gmail/Google app linking is not present.
- **Live checks limited.** Default tests use fake providers and local mocks. Real Ollama, cloud provider calls, live microphone/speaker output, a real phone and multi-machine backup restore are outside this audit run. PostgreSQL parity is configured in CI but this audit did not run it against a live server.
- **Performance evidence is limited.** Benchmarks are from one laptop with small samples; they are not general claims.
- **UI polish.** The avatar is code-drawn (Q15 accepts it for the prototype); Figma artwork stays optional. The PWA service worker caches only the app shell and still needs the backend.
- **Dated documents.** Part 1–10 reports and roadmap packages record their original dates and contain old statements (for example before the modules and research route existed). Active status lives in this README, updated architecture docs and the 2026-12-26 audit.

## 16. Roadmap and future development

Planning records are in [docs/roadmap/](docs/roadmap/part-10/README.md) and the [Master Blueprint](docs/SKYLAR_MASTER_BLUEPRINT.md). The approved direction is staged Waves 0–4 behind the frozen contract:

- **Wave 0 (done 19 December 2026):** contract v1.0.0, fixtures, test kit, templates, registry/token design.
- **Wave 1A (partly done):** M12 DevPilot MVP and E03 exist; E08 evaluation extraction, E11 research extraction and remaining central adapter work wait for go-ahead.
- **Later waves (planned):** E06/E04/E05/E01/E07/E02 extraction; M01–M17 specialised modules; registry scheduler/health/routing; M14 base and SentinelMind (mock-only, after gates); GraphRAG under M03; Phase 12.7 Android companion and Gate 12 real-phone check.

Order and estimates are planning records, not commitments. No new module repository or product feature was added by this audit.

## 17. Links to detailed technical documentation

- [Complete repository audit — 2026-12-26](docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md) — verified implementation inventory, module audit, cleanup and recommendations
- [Documentation index](docs/README.md)
- [Architecture overview and standards](docs/architecture/README.md) · [Master architecture](docs/architecture/SKYLAR_MASTER_ARCHITECTURE.md) · [Module registry architecture](docs/architecture/MODULE_REGISTRY_ARCHITECTURE.md) · [Module token design](docs/architecture/MODULE_TOKEN_DESIGN.md)
- [Module contract v1.0.0](contracts/modules/v1/CONTRACT.md) · [Module templates](templates/README.md) · [Registry configuration notes](config/README.md)
- [Research and benchmark index](docs/research/README.md) · [Reference repositories](docs/research/reference-repositories/README.md)
- [Reports index](docs/reports/README.md) · [Master Blueprint](docs/SKYLAR_MASTER_BLUEPRINT.md)
- [Authoritative specification](idea/README.md) · [Implementation ledger](idea/part-06-implementation-plan.md) (read-only record) · [Environment notes](setup/environment.md)
- [Contributing and project rules](CONTRIBUTING.md) · [Backend environment example](backend/.env.example)

## Licence and legal note

MIT. See [LICENSE](LICENSE). SKYLAR does not bundle Graphify; Graphify is mentioned only as inspiration in the idea notes. Check third-party licences before adding code or dependencies.
