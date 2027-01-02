# SKYLAR

## 1. Overview

SKYLAR is a private, local-first personal AI assistant that runs on your own computer. It combines chat, voice, memory, document search, web research and optional tools in one web app.

## 2. What is SKYLAR?

SKYLAR is a single-user assistant for one laptop. You open a web page served by a Python service. You can talk to a local model, save notes and facts, search your own documents, research web pages, and ask agents to do bounded tasks. Your conversations and data stay on the machine unless you turn on an optional network service.

SKYLAR also has a modular design. A central application can call separate module services through a frozen HTTP contract. The modular ecosystem is early: three independent modules exist, and most planned modules do not.

## 3. Why does it exist?

Most assistants are cloud services. They need an account and an internet connection, and they process your text, files and memory on someone else's machines.

SKYLAR keeps the default path offline and local. It uses SQLite by default, small local models, local speech tools and explicit switches for outbound network access, cloud model use and tools that change files or run commands. It is built for a small laptop without a GPU.

## 4. What can it do?

Working in the central application:

- **Chat:** streamed answers, saved conversations, stop control and model selection.
- **Local model routing:** a `fake` provider for offline use, optional Ollama, and an optional cloud fallback with a budget guard.
- **Voice:** local speech-to-text with faster-whisper and local text-to-speech with Piper.
- **Memory:** saved facts with scopes, review before shared writes, search, edit, delete and export.
- **Document Q&A:** upload text-layer PDF or DOCX files and get answers with file and page citations where available.
- **Web research:** search with SearXNG (DuckDuckGo fallback), fetch allowed pages and flag claims that sources do not support.
- **Agents and tools:** five built-in agents, a task board, and file, URL and command tools behind approvals.
- **Safety and data tools:** audit log, export, encrypted backups, kill switch, device tokens, TLS settings and workspace confinement.

Three modules work as standalone services:

- **E03 (`skylar-module-llm`):** an optional local model gateway with health, capabilities, streaming, routing, embeddings and token scopes.
- **M12 (`skylar-module-software-engineering`, DevPilot):** read-only repository scans, reports, comparisons and project checks.
- **E11 (`skylar-module-research`):** web research, bounded page fetch and claim verification with an offline fake provider; Stage C passed; no central adapter yet.

The modules are **partly integrated** into the main app. Thin central adapters, health routes, token management, generic module execute/status routes and the optional E03 chat path exist behind flags. E11 is standalone and is not yet wired to the central app. The other 25 planned module repositories are not built. GraphRAG is not implemented. SentinelMind is a specification only, not a working security platform.

## 5. How does it work?

```text
Browser (React page)
        |
        v
FastAPI service (chat, memory, research, voice, agents, tools, audit)
        |
        +--> local Python packages (LLM, memory, tools, research, agents)
        +--> SQLite (default) or PostgreSQL
        +--> optional local services on 127.0.0.1
                Ollama, speech tools, E03 LLM module, M12 DevPilot module
```

The central service checks the user token, policy, rate limits and approvals. Modules are separate HTTP services on loopback addresses. They use their own data folders and bearer tokens. They do not read the central database or vault. Modules are off by default and must be enabled explicitly.

## 6. Main components

| Component | Where it lives | Current state |
|---|---|---|
| Central API and web app | `backend/`, `frontend/` | Working prototype; the main product |
| Core Python packages | `backend/packages/` | Working; imported by the API |
| E03 LLM module | `modules/skylar-module-llm/` (own Git repo) | Standalone module with thin optional central adapter |
| M12 DevPilot module | `modules/skylar-module-software-engineering/` (own Git repo) | Standalone module with thin optional central adapter |
| Shared module contract | `contracts/modules/v1/` | Frozen v1.0.0: schemas, fixtures, test kit |
| Module registry | `config/modules.yaml` | Live records for `llm` and `m12`; `config/modules.yaml.example` is the template |
| SentinelMind | `modules/sentinelmind/` | Specification only (`mode: mock_only`, no runnable code) |
| Other modules E01–E11, M01–M17 | Planned repositories | Not created |

The two module folders are Git submodules registered in `.gitmodules` and pinned to commits of `Ppoloju/skylar-module-llm` and `Ppoloju/skylar-module-software-engineering`. A fresh clone with `git clone --recurse-submodules` includes them; without the submodules the central app still runs, and only module calls are unavailable. Exact paths, remotes and pinned commits are in [MODULE_REPOSITORY_PLAN.md](docs/architecture/MODULE_REPOSITORY_PLAN.md) §11. See the [audit report](docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md) for the full inventory.

## 7. Technology used

- **Backend:** Python 3.12, FastAPI, Pydantic, SQLAlchemy, Alembic and `uv`.
- **Frontend:** React, TypeScript and Vite, served from the API origin.
- **Storage:** SQLite by default, PostgreSQL through `DATABASE_URL`.
- **Local AI and speech:** Ollama-compatible models, faster-whisper for speech-to-text and Piper for text-to-speech.
- **Documents and research:** PDF/DOCX extraction, SQLite research cache and SearXNG-compatible search.
- **Checks and modules:** pytest, ruff, mypy, Vitest, Playwright, GitHub Actions and a frozen HTTP/JSON module contract.

## 8. Project structure

| Path | Purpose |
|---|---|
| `backend/` | FastAPI service, Python packages, tests, scripts, prompts, runtime agents and skills |
| `frontend/` | React web page, component tests and browser tests |
| `contracts/` | Frozen module contract v1 schemas, fixtures and contract test kit |
| `modules/` | Optional modules and the SentinelMind specification |
| `config/` | Module registry example and notes |
| `docs/` | Architecture, research, roadmap and dated reports |
| `docs/01-idea-and-vision/idea/` | Authoritative specification and raw benchmark data (read-only, moved from `idea/`) |
| `setup/` | Laptop environment notes |
| `templates/`, `scripts/` | Module templates and a small hook installer |

Shared rules, including the repository naming and tool-independence policy, are in [CONTRIBUTING.md](CONTRIBUTING.md).

## 9. Getting started

Prerequisites: Python 3.12, `uv`, Node.js with npm, and Git. Ollama is optional and needs a model such as `llama3.2:1b` or `llama3.2:3b`.

```bash
git clone https://github.com/Ppoloju/skylar.git
cd skylar/backend
uv sync
cd ../frontend
npm ci
npm run build
cd ../backend
cp .env.example .env
uv run python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Put the printed value after `SKYLAR_ACCESS_TOKEN=` in `backend/.env`. The token must be at least 24 characters. `.env` is ignored by Git; never commit it.

For more details about this laptop's measured limits, see [setup/environment.md](setup/environment.md).

## 10. Configuration

`backend/.env.example` is the authoritative list of names with safe defaults and no real secrets. Blank values use defaults. Main settings:

| Variable | Default | Meaning |
|---|---|---|
| `SKYLAR_ACCESS_TOKEN` | none | Master API token; at least 24 characters |
| `SKYLAR_NETWORK_ALLOWED` | `0` | Global outbound network switch; off keeps SKYLAR offline |
| `SKYLAR_PROVIDER` | `fake` | `fake` offline provider or `ollama` |
| `LLM_MODE` | `local-only` | Set `cloud` to allow the optional cloud fallback |
| `MONTHLY_CLOUD_BUDGET` | `0` | Cloud spending limit in dollars; zero disables cloud |
| `DATABASE_URL` | empty | PostgreSQL URL; empty uses SQLite under `backend/data/` |
| `SKYLAR_BIND_HOST` | `127.0.0.1` | Bind address; remote addresses need an allow-list |
| `SKYLAR_TLS_CERT`, `SKYLAR_TLS_KEY` | empty | Serve HTTPS when both are set |
| `USE_MODULE_M12`, `SKYLAR_MODULE_M12_URL`, `SKYLAR_MODULE_M12_TOKEN` | `0`, loopback URL, empty | Optional M12 DevPilot adapter |
| `USE_MODULE_LLM`, `SKYLAR_MODULE_LLM_URL`, `SKYLAR_MODULE_LLM_TOKEN` | `0`, loopback URL, empty | Optional E03 LLM adapter |
| `SKYLAR_MODULE_TOKEN_DIR` | ignored runtime folder | Protected folder for active module tokens |
| `SKYLAR_HOME` | repository root | Root for module checkouts (`modules/<repo>`) and central data; one value for all processes |
| `SKYLAR_MODULE_LLM_TOKEN_HASH`, `SKYLAR_MODULE_M12_TOKEN_HASH` | empty | SHA-256 hashes read by `config/modules.yaml`; set locally after a rotation |

Module bootstrap tokens are empty in the example. Prefer rotating tokens with `uv run python scripts/module_tokens.py rotate --module m12 --label <label>` (or `--module llm`) instead of placing tokens in `.env`. Both module launches also need `SKYLAR_NETWORK_ALLOWED=1`. `rotate` prints the new token hash; put it in `backend/.env` as `SKYLAR_MODULE_M12_TOKEN_HASH` or `SKYLAR_MODULE_LLM_TOKEN_HASH`.

`config/modules.yaml` is the live registry and `config/modules.yaml.example` is the template. It has enabled `llm` and `m12` records whose `auth.scopes` list the gateway checks before a module call. Each `auth.token_hash` is an environment placeholder (`${SKYLAR_MODULE_LLM_TOKEN_HASH}`, `${SKYLAR_MODULE_M12_TOKEN_HASH}`) that the loader resolves from the shell or `backend/.env`, so no token hash is stored in Git; an unset variable leaves the hash empty and the module process will not start until it is set. Without a registry record, the adapter uses its feature flag and has no central scope list. See [config/README.md](config/README.md).

## 11. Running SKYLAR

From `backend/`:

```bash
uv run python scripts/tasks.py run
```

This applies database migrations and starts the API on the configured host and port, serving the page at `http://127.0.0.1:8000`. If the frontend was not built, a small static test page is served instead. `uv run python scripts/doctor.py` checks common setup issues, and `uv run python scripts/tasks.py migrate` applies migrations only.

To use Ollama locally, set `SKYLAR_PROVIDER=ollama` and `SKYLAR_NETWORK_ALLOWED=1` in `.env`, then pull a model:

```bash
ollama pull llama3.2:1b
```

Optional modules run as separate processes. For example, from `modules/skylar-module-software-engineering/`:

```bash
uv sync --frozen
uv run skylar-module-software-engineering
```

Set its bootstrap token hash (see the module README) or rotate a token from the central service first.

## 12. Testing

Backend checks from `backend/`:

```bash
uv run python scripts/tasks.py check     # governance, ruff, format, mypy and pytest
uv run python scripts/tasks.py governance
uv run python scripts/tasks.py test
```

Frontend checks from `frontend/`:

```bash
npm test
npm run build
npm run e2e
```

Each independent module has its own tests. From a module folder:

```bash
uv run ruff format --check . && uv run ruff check . && uv run mypy && uv run pytest -q
```

The backend check uses fake providers and local mocks by default. PostgreSQL tests need `SKYLAR_TEST_DATABASE_URL` or `DATABASE_URL`. The real-module browser stream test needs `SKYLAR_E2E_REAL_M12=1` and `SKYLAR_E2E_REAL_LLM=1`.

Latest verification results are in section 15. The detailed evidence and commands are in [audit §10](docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md#10-testing-and-verification).

## 13. Example workflows

- **Chat:** open Chat, ask a question, watch the answer stream and press Stop to cancel while keeping shown text.
- **Remember a fact:** send `Remember that my project uses PostgreSQL 16.` Review saved memories in Memory.
- **Ask about a document:** open Knowledge, upload a PDF or DOCX with selectable text, then ask about it in Chat to see citations.
- **Research a question:** choose Research in Chat. SKYLAR searches, fetches allowed pages, lists sources and flags unsupported claims. This needs the network switch and a search service.
- **Use a tool:** switch Chat to Assist mode and ask for a file or command action. The Approval panel asks before a side-effecting tool runs, and tools stay inside the workspace.
- **Use agents:** open Agents to see the task board, coordinator routing and run records.
- **Back up data:** set `SKYLAR_BACKUP_PASSPHRASE`, run `uv run python scripts/backup.py backup`, then restore or verify with the script's options.

## 14. Security and privacy

- **Access control:** data routes need a bearer token. Pairing and module-token management need the master token. The default bind address is `127.0.0.1`.
- **Local-first defaults:** network access is off, the provider is `fake`, routing is `local-only` and the cloud budget is zero unless you change them.
- **Tools:** file tools stay inside the workspace. Approvals are bound to arguments and expire. `run_command` uses an allow-list and no shell. A taint rule blocks outbound tools after private data and untrusted content combine.
- **Untrusted content:** web text, uploads and tool output are treated as data, not instructions. Prompt fences reduce risk but are not a complete injection classifier.
- **Backups:** backups use AES-256-GCM with a passphrase-derived key. The live database file is not encrypted at rest; use disk encryption and keep backups and passphrases separate.
- **Modules:** central storage holds only token hashes, runtime token files use mode `0600`, and gateway scope checks apply when a module has an enabled registry record. Modules are not an OS sandbox.
- **Limits:** this is a single-user prototype. It is not hardened for public internet exposure, multi-user isolation or high-risk secrets. Review remote, TLS and network settings before exposing it beyond loopback.

## 15. Current development status

Status on 2027-01-02:

| Area | Status |
|---|---|
| Central chat, memory, document Q&A, research, voice, agents, tools, audit, backups and safety controls | **Implemented** and covered by tests; live external services need local setup and opt-in |
| E03 and M12 modules | **Implemented** as standalone repositories with thin optional central adapters |
| E11 `skylar-module-research` | **Implemented** standalone repository v0.1.0, contract v1.0.0, Stage C clean-clone passed 2027-01-02; not yet wired to a central adapter or enabled in `config/modules.yaml` |
| Module contract v1.0.0, token rotation/revocation, registry loader, process startup and gateway scope checks for registry records | **Implemented** |
| Live `config/modules.yaml`, health poller, on-demand scheduler, generic router and registry API | **Implemented** in `backend/api/skylar_api/modules/` and wired in `main.py`; generic `POST /api/modules/{module_id}/execute` and `GET /api/modules/{module_id}/status/{task_id}` routes call any enabled module |
| GraphRAG, SentinelMind code, other 25 module repositories | **Planned** (SentinelMind is specification only) |
| Android companion and Gate 12 real-phone check | **Open** |
| Submodule registration for the three module repositories | **Registered** in `.gitmodules`; all three clones pinned as Gitlinks |

Verification results from this improvement pass:

- Backend `tasks.py check`: **892 passed, 4 skipped**; ruff and format clean on **235 files**; mypy clean on **84 source files**.
- E03 module: **116 passed**; M12 module: **101 passed**.
- E11 module: Stage C clean clone passed on 2027-01-02 — **21 passed**, ruff/format/mypy clean, demo 2.73 s / 3 MB, gitleaks no leaks, pip-audit no known vulnerabilities, and live loopback fake-provider endpoints passed.
- Frontend Vitest: **62 passed**; frontend build: passed; Playwright: **24 passed, 2 skipped**.
- Live checks that ran: local Ollama chat and `nomic-embed-text` embeddings; Piper speech synthesis and Whisper transcription through the voice API; real M12 scan and E03 LLM browser streams at desktop and phone widths (**2 passed**); local self-signed TLS certificate with HTTPS (TLSv1.3).
- Live checks not run: PostgreSQL and backup restore (no PostgreSQL server; Docker daemon unavailable), cloud provider (no `OPENAI_API_KEY`), physical phone, and real microphone or speaker hardware.

The 4 backend skips are 3 PostgreSQL tests and 1 Windows symlink test. The 2 Playwright skips are the real-module stream tests gated by environment flags; both passed when run separately with the module flags enabled.

## 16. Known limitations

- **Single-user prototype.** No multi-tenant isolation or hardened public deployment; the database file is not encrypted at rest.
- **Module system still growing.** Three of 28 module repositories exist. `config/modules.yaml` enables `llm` and `m12` with token hashes, scopes and checkouts at `${SKYLAR_HOME}/modules/skylar-module-llm` and `${SKYLAR_HOME}/modules/skylar-module-software-engineering`; the scheduler, health poller and generic router exist. E11 (`skylar-module-research`) is a standalone repository but has no central adapter and no enabled record in `config/modules.yaml`; the central `/api/research` route still uses the in-monolith research package. Central chat uses E03 through its HTTP adapter when `USE_MODULE_LLM=1` and `SKYLAR_NETWORK_ALLOWED=1`; without that flag it uses the legacy central `packages/llm`. All three module repositories are Git submodules pinned to commits, and token hashes come from local environment variables, not from tracked files.
- **Live checks are limited.** PostgreSQL, cloud providers, real microphone/speaker hardware, a physical phone and multi-machine backup restore are outside the default offline suite. On 2026-12-27, local Ollama, voice engines, real module browser streams and local HTTPS/TLS were verified. PostgreSQL, cloud providers, a physical phone and real audio hardware were not available for live checks.
- **Planned features are absent.** GraphRAG, runnable SentinelMind code, the other E/M modules, Gmail/Google linking and the Android companion are not built.
- **Performance evidence is limited.** Benchmarks come from one laptop with small samples and are not general claims.
- **UI and PWA limits.** The avatar is code-drawn. The service worker caches the app shell only and still needs the backend.
- **Dated records.** Older reports and roadmap files keep their original dates and some old statements. Active status lives in this README, updated architecture docs and the dated audit.

## 17. Documentation and roadmap

All project knowledge is connected through one documentation system:

- **[Project Knowledge Map](docs/PROJECT_KNOWLEDGE.md)** — the central narrative from original idea to current state and roadmap.
- **[Documentation Index](docs/README.md)** — the lifecycle stages (01–12), ownership table and how to find any subject.
- **[Module specifications](docs/08-modules-and-integration/README.md)** — one file per planned repository for E01–E11, M01–M17 and central `skylar`.
- **[Complete repository audit](docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md)** and **[knowledge centralization report](docs/reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md)**.
- **[Documentation standard](docs/DOCUMENTATION_STANDARD.md)** and **[migration register](docs/MIGRATION_REGISTER.md)**.
- [Authoritative specification](docs/01-idea-and-vision/idea/README.md) and [implementation ledger](docs/01-idea-and-vision/idea/part-06-implementation-plan.md) (read-only).
- [Module contract v1.0.0](contracts/modules/v1/CONTRACT.md), [module repository plan](docs/architecture/MODULE_REPOSITORY_PLAN.md) and [module README](modules/README.md).
- [Master Blueprint](docs/SKYLAR_MASTER_BLUEPRINT.md), [reports index](docs/reports/README.md) and [roadmap and planning records](docs/roadmap/part-10/README.md).
- [Contributing and repository rules](CONTRIBUTING.md) and [backend environment example](backend/.env.example).

## Licence

MIT. See [LICENSE](LICENSE). SKYLAR does not bundle Graphify; it is mentioned only as inspiration in the project notes. Check third-party licences before adding code or dependencies.
