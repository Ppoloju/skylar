# SKYLAR - Part 5 of 10: The repository, its modules and setup

> Part 5 of 10 · Section 15
> Index, status and how to read: [idea/README.md](README.md) · Previous: [Part 4](part-04-apps-agents-security-avatar.md) · Next: [Part 6](part-06-implementation-plan.md)

---

The monorepo layout, how it splits later, the module boundary and how to set the machine up.

## 15. The monorepo: structure, splitting later, the old project, setup

### 15.1 Why one repo now, and how it stays splittable

You asked for a **single monorepo now** that can be **split into a frontend repo and a backend repo later**. One repo means one history, one set of rules for every coding tool, one place to run checks, and contract changes land in a single commit. It splits cleanly later if you obey these **six rules from day one**:

1. **No imports across the two halves.** `frontend/` never imports Python from `backend/`, and `backend/` never imports TypeScript.
2. **The API contract is generated, not hand-copied.** `frontend/openapi.json` is exported from the API and the page generates its types from it; CI fails when the two drift.
3. **Each half is self-contained:** `backend/` has its own `pyproject.toml`, `uv.lock`, tests, linters and `.env.example`; `frontend/` has `package.json`, `package-lock.json` and its own tests.
4. **Shared Python lives in `backend/packages/`.** The backend holds its own code, scripts and state; the repository root holds only what both halves share: `idea/`, `modules/`, the rules files, the `Makefile`, CI and hooks.
5. **Paths are relative to the half or the package**, never to the repository root, so either half can become its own repository unchanged.
6. **One command runs everything:** `cd backend && uv run python scripts/tasks.py check`.

Optional sub-modules (such as SentinelMind) live in `modules/` and follow the same rules plus the module rules in Section 15.10.

### 15.2 The monorepo tree

This is the tree that exists today (`README.md` has the same one):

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
      presence/             the little desktop sprite's mood, blink and drift
      research/ agents/     later phases (8 and 10); agents imports as skylar_agents
    tests/                  tests across packages, plus fixtures/untrusted/
                            (the injection corpus)
    scripts/                task runner, benchmarks, OpenAPI export, retrieval
                            evaluation (scripts/eval/)
    prompts/                the instructions given to the model, as files
    agents/ skills/         agent and skill definitions (Phase 10)
    pyproject.toml uv.lock  the workspace and its lock
    .env.example            the names of every setting (the `.env` beside it is local)
    data/ workspace/ voices/ local state: the database, the file tools' folder,
                            and the Piper voices (all git-ignored)
  frontend/                 React + TypeScript page (Vite), its own npm project
    src/api/                typed client, SSE reader, generated schema
    src/components/         chat, voice, threads, selector, activity, settings,
                            approvals, memory, knowledge, token gate
    e2e/                    Playwright test
    package.json            scripts, dependencies, and the lock beside it
    openapi.json            the API schema the types are generated from
  modules/                  optional isolated sub-modules; sentinelmind is spec only
    sentinelmind/           its spec and the research notes behind Appendix A
  idea/                     this specification, split into ten linked parts
    README.md               index, reading guide and status
    part-01 ... part-10     the ten parts, in build order
    benchmarks/             raw measured results quoted by Appendix L
  setup/                    the machine: profile, free GPUs, agentic limits
    environment.md          what this laptop is and what runs on it
    free-gpu.md             free online GPUs and what they can do
    agentic-ai.md           whether an agent can drive all your apps
  reference/                read-only clones (git-ignored)
  Makefile  .github/  .pre-commit-config.yaml   shared entry points and checks
```

### 15.3 `backend/`

The backend is one FastAPI process in `backend/api`; the reusable parts live in `backend/packages/`
and are each a small, separately tested package (Appendix D lists every component). Alembic
migrations run at start-up, and `backend/api/skylar_api/main.py` also serves the built page from
`frontend/dist`, so the browser has one origin.

Every task runs through `cd backend && uv run python scripts/tasks.py check` (ruff, format check,
mypy, pytest). There is no `make` here: the `Makefile` only forwards to that runner, because Windows
has no `make`. The backend keeps its own `.env`, `data/`, `workspace/` and `voices/`, so it carries
its state with it if it becomes its own repository.

### 15.4 `frontend/`

```
frontend/
  package.json  package-lock.json  vite.config.ts  tsconfig.json  openapi.json
  src/
    api/              typed client, SSE reader, schema generated from OpenAPI
    components/       chat, voice, threads, model selector, activity, settings,
                      approvals (empty state until Phase 9), memory, knowledge,
                      token gate
  e2e/                Playwright test against a fake provider
```

Types are generated from the API's OpenAPI schema and checked for drift in CI. The page is served
from the API's own origin when built; Vite proxies `/api`, `/health` and `/version` in development
(ADR-012).

### 15.5 Splitting into two repos later

Do this only when you want it. Both methods keep history.

**Method 1: `git subtree` (nothing extra to install)**

```powershell
git tag pre-split
git subtree split --prefix=backend  -b split-backend
git subtree split --prefix=frontend -b split-frontend
# create two empty private repos, then:
git push <backend-repo-url>  split-backend:main
git push <frontend-repo-url> split-frontend:main
```

**Method 2: `git filter-repo` (free tool, cleaner paths and keeps the contract)**

```powershell
git clone D:\SKYLAR skylar-backend
cd skylar-backend
git filter-repo --path backend --path idea `
                --path-rename backend/:
```

(repeat for the frontend with `--path frontend --path-rename frontend/:`).

After the split:

1. Copy `frontend/openapi.json` into each repo (as `contracts/`) and keep the same `VERSION`.
2. Copy `CONTRIBUTING.md` and the hooks into each repo.
3. Move the CI job for each app into its repo. Keep the no-coauthor check in both.
4. Run each repo's tests from a clean clone.
5. Keep the monorepo as an archive, or turn it into a docs-only repo with `idea/`.

### 15.6 Moving your old `skylar` project into this idea

I have not seen the old project, so audit first. Do not delete anything.

1. **Snapshot:** copy the folder somewhere safe. If it is a Git repo, tag it `legacy-snapshot`.
2. **Secrets check:** run gitleaks over the full history. Rotate any key that was ever committed.
3. **Inventory:** every file with its purpose, quality (works, partly, broken), tests (yes or no) and how far it deviates from this document.
4. **Classify** each part: **keep**, **refactor**, **rewrite** or **archive**.
5. **Port in layers**: core, then voice, then brain, then the rest. Each ported piece must pass the new tests.
6. **Archive the rest** outside the repo (`D:\SKYLAR-legacy`).

Audit prompt for any coding tool:

```
Read-only audit. Do not change any file. Look at the old skylar project folder and write
Write a table here, in Part 5, with: path, purpose, quality (works / partly / broken), tests (yes/no),
deviation from this specification, and a decision (keep / refactor / rewrite / archive). Also list: any hard-coded
secrets or personal data (paths only, never print values), any cloud AI services or API keys, any
telemetry, and any network calls. End with a proposed migration order. Do not commit anything.
```

### 15.7 Progress ledger

Status on 29 November 2026; rows 8 to 12 refreshed on 17 December 2026. `Tested` means a
passing check covers it; the evidence for each phase is in Section 16, and Appendix J carries
the per-feature detail.

| Phase | Name | Status |
|---|---|---|
| 0 | Environment setup | In progress. Native Windows (ADR-009); the WSL tasks (0.1 to 0.3, 0.7) and the container task (0.4) are retired, not done. One gap: VS Code lacks the Python, Pylance and Ruff extensions |
| 1 | Repository foundation | Tested |
| 2 | Reference study (Paperclip, then OpenJarvis) | Tested |
| 2B | Walking skeleton | Tested |
| 3 | Core kernel | Tested. Gate 3 closed: 121 tests, 95.91 percent coverage of `core`, `llm` and `tools` |
| 4 | Backend and chat | Tested |
| 5 | Web interface | Tested. 5.3 (approvals) waits for the Phase 9 endpoints |
| 6 | Voice | Tested. 6.8 (wake word) stays optional and unbuilt |
| 6B | Avatar | In progress. Sky is drawn in code with six poses; Gate 6B closed by a real microphone exchange on 18 December 2026. The Figma artwork (6B.1 to 6B.7) is not started |
| 7 | Shared memory and knowledge base | Tested. 7.1's pgvector stays deferred (ADR-015, ADR-027: reopen at 1,000 rows or 100 ms p95) |
| 8 | Web research | Tested as a package (pipeline, SearXNG provider, page fetcher, 28+ tests) and wired to the API (`POST /api/research`) and the page's Research mode; sources are saved as citations with links and the egress test covers the route (Q13 closed) |
| 9 | Safe tools and agent loop | Tested |
| 10 | Small agents, task board and coordinator | Tested |
| 11 | Hardening and acceptance | Tested, with recorded gaps: backups are encrypted (task 7) and HSTS is sent only when TLS is configured (Q14); PostgreSQL parity and restore were proven on 18 December 2026 against PostgreSQL 16.2 through `DATABASE_URL` |
| 12 | Other devices | In progress. 12.1 to 12.6 done; 12.8 (threat list) done on 18 December 2026; 12.5 added the installable PWA, manifest, icons, shell-only service worker and offline page; 12.6 added the smaller phone avatar and compact scrollable top bar and voice row, tested at 360 px; 12.7 and Gate 12 stay open |

Measured, not assumed: 2.5 s from question to first spoken word against a 5 s target; 12 of 12
retrieval questions right against an 80 percent target. As of 17 December 2026 the backend suite
is 726 tests plus 1 skip, with ruff, format and mypy clean; the frontend adds Vitest and
Playwright suites. On 18 December 2026 the backend suite also passed against a real
PostgreSQL 16.2 server through `DATABASE_URL`, including the Alembic migrations and an
encrypted backup and restore (`tests/test_postgres.py`; set `SKYLAR_TEST_DATABASE_URL` to repeat).
On 18 December 2026 a headed Chromium window on this laptop ran one real microphone exchange: Piper
spoke the question through the Realtek speakers, the page recorded it through the Realtek microphone,
Whisper transcribed it, `llama3.2:1b` answered, Piper spoke the reply and Sky moved through idle,
listening, thinking and speaking (Gate 6B closed).

Honest gaps: the Memory and Knowledge tabs and the citation lists are covered by component tests and
the Playwright chat run, but were not clicked through by hand in a browser. No real phone has been
tried over HTTPS and the overlay network (Gate 12).

Phase check prompt:

```
Read-only. For each phase in Section 16, inspect the code and tests and report which tasks are
actually done and proven by a passing test, which are partly done, and which are missing. Run the
existing tests if there are any and show the output. Do not tick any box, edit any file or commit.
```

### 15.8 Setting up from an empty folder (Windows, PowerShell, D: drive)

1. **Install** from the official pages: Git for Windows, VS Code, Node.js 20 or newer, `uv` (then `uv python install 3.12`), Ollama. Install Cursor, Antigravity and Devin as you wish (Section 19).
2. **Create folders and settings:**

```powershell
mkdir D:\SKYLAR, D:\SKYLAR\reference, D:\SkylarData, D:\Datasets
[Environment]::SetEnvironmentVariable("SKYLAR_HOME","D:\SkylarData","User")
[Environment]::SetEnvironmentVariable("OLLAMA_MODELS","D:\SkylarData\ollama","User")
[Environment]::SetEnvironmentVariable("OLLAMA_MAX_LOADED_MODELS","1","User")
[Environment]::SetEnvironmentVariable("OLLAMA_NUM_PARALLEL","1","User")
[Environment]::SetEnvironmentVariable("OLLAMA_KEEP_ALIVE","2m","User")
```

3. **Create the layout.** The starter pack was absorbed into this document and deleted on 29 Nov 2026. Build the folders from Section 15.2 (or clone this repository) and create the rules files from Section 19.2, the hooks from Section 19.3 and the task runner described in Section 15.3.
4. **Start Git and set your identity** (this is the only author name your commits will carry):

```powershell
cd D:\SKYLAR
git init -b main
git config user.name  "Your Name"
git config user.email "you@example.com"
powershell -File scripts\install_hooks.ps1
git add .
git commit -m "chore: start skylar monorepo"
```

5. **Reference clones** (outside Git because `reference/` is ignored):

```powershell
cd D:\SKYLAR\reference
git clone --depth 1 https://github.com/paperclipai/paperclip
git clone --depth 1 https://github.com/open-jarvis/OpenJarvis
git clone --depth 1 https://github.com/safishamsi/graphify
```

6. **GitHub:** create one **private** empty repository named `skylar` (no README, no licence). Then `git remote add origin <url>` and `git push -u origin main`. Sign in with the free GitHub CLI (`gh auth login`), a token or SSH.
7. **Open the folder** in your editor; if you use an external coding tool, configure it outside version control to read `CONTRIBUTING.md`.

`.gitignore` must include: `.env*` (except `.env.example`), `.venv/`, `node_modules/`, `__pycache__/`, `dist/`, `*.log`, `reference/`, `*.gguf`, `*.onnx` (unless small and intended), `data/`, `audio/`, `vault/`, `backups/`, and any `SKYLAR_HOME` path.

### 15.9 Git habits

One branch per phase or task (`phase-3-voice`), **small commits** (rules in Section 19.3), merge only after the gate passes, tag finished phases (`v0.3-voice`), and never commit data, models, tokens or recordings.

---

### 15.10 Sub-modules: one master, many modules

SKYLAR is the **master**. Bigger optional capabilities live as **sub-modules** under `modules/`. **SentinelMind is the first one.** Later candidates: vision, smart home, phone calls. This keeps one project and one set of rules, while each module stays separate enough to protect your private data and to be split out later.

**Module rules**

1. A module is a folder `modules/<name>/` with its own `README`, tests, dependency files and a manifest `module.yaml`.
2. **No imports** between a module and the core apps, or between modules. They talk through a contract (`packages/contracts/modules/<name>.yaml`) over localhost.
3. **The core never needs a module to run.** Deleting the folder must not break SKYLAR (a test proves it).
4. Each module has its own data folder `SKYLAR_HOME\modules\<name>` and, for public data, `D:\Datasets\<name>`. A module **never** gets the vault or the core database.
5. A module declares its permissions and resources in `module.yaml` and SKYLAR enforces them: allowed hosts (default none), the tools it exposes with risk levels, ports, and whether it is a heavy workload.
6. Modules start **on demand** and stop when idle. Only **one heavy workload** (a large model, a JVM service, a training run) runs at a time on this laptop.
7. Anything that changes something is **mock-only** unless a human approves each action and the module's own policy engine allows it.
8. A module can be split into its own repository later with the same `git subtree` method (Section 15.5).

**Manifest example (`modules/sentinelmind/module.yaml`)**

```yaml
name: sentinelmind
version: 0.0.0
description: AI cyber-defence research framework (detection, response simulation, recovery checks)
mode: mock_only
data_dir: ${SKYLAR_HOME}/modules/sentinelmind
datasets_dir: D:/Datasets/sentinelmind
network:
  allowed_hosts: []
entrypoints:
  ai_api:   { command: "uv run poe serve",    port: 8710, heavy: true }
  platform: { command: "mvn spring-boot:run", port: 8711, heavy: true }
exposes:
  tools:
    - { name: security_summary, risk: read }
    - { name: list_incidents,   risk: read }
    - { name: explain_incident, risk: read }
    - { name: risk_trend,       risk: read }
    - { name: propose_response, risk: read }   # proposals only
```

**SentinelMind inside the master**

```
modules/
  README.md
  sentinelmind/
    module.yaml  README.md
    ai/          Python research code: configs/, src/sentinelmind/ (ingestion, normalization, detection,
                 anomaly, temporal, graph, nlp, intelligence, risk, response, recovery, adaptation,
                 evaluation), api/, experiments/, notebooks/, tests/
    platform/    Java Spring Boot application: controllers, services, security, integration, audit
    docs/        literature matrix, search log, proposal, paper drafts
```

Datasets and trained model files stay **outside Git** (`D:\Datasets\sentinelmind` and `SKYLAR_HOME\modules\sentinelmind`).

**Build order (no deadline)**

1. Build SKYLAR through Phase 12 first. Its permission gate, audit log and approvals are what make the module safe to connect.
2. **S1 (reading and planning) can start as a small weekly slice from Phase 5.** It needs no compute and no RAM.
3. **S2 to S6** (data, models, integration, Java platform, experiments) run after Phase 12.
4. The module ships as ordinary packages in the same native process; there is no container phase (ADR-017).
5. The adapter (after Phase 12) connects the module to SKYLAR's Security Advisor agent.

Free tools for the Java side: OpenJDK 17 or 21, Maven or Gradle, IntelliJ IDEA Community, Spring Boot. The Java platform is a **heavy workload** on this laptop.

### 15.11 The absorbed starter pack

The `idea/skylar-starter/` folder was a scaffold, not an implementation. Its useful content is now part of this document and the folder was deleted on 29 Nov 2026. This table is the trace, so nothing from it is lost and nothing in it is mistaken for built code.

| Starter file | What it held | Where it lives now | State |
|---|---|---|---|
| `AGENTS.md` | The canonical rules text for coding tools | Section 19.5 (verbatim, with the no-container rule) | Moved to the repository's `CONTRIBUTING.md` |
| `knowledge.md` | A copy of `AGENTS.md` for Freebuff | Section 19.2 | Retired; external tools read `CONTRIBUTING.md` |
| `GEMINI.md` | A three-line pointer to `AGENTS.md` | Section 19.2 | Retired; external tools read `CONTRIBUTING.md` |
| `SECURITY.md` | The short private-data note | Section 13.1 and Appendix F | Not created in the repository yet |
| `README.md`, `apps/backend/README.md`, `apps/frontend/README.md` | One folder per half | Superseded twice: the apps became `apps/api` and `apps/web`, then `backend/` and `frontend/` (Sections 15.2 to 15.4) | The real halves exist |
| `packages/contracts/` (`VERSION`, `openapi.yaml`) | A stub API contract shared by both apps | Section 15.1 rule 2 and Section 15.5: the contract is generated to `frontend/openapi.json` | Implemented, in the generated form |
| `modules/README.md`, `modules/sentinelmind/` (`module.yaml`, `README.md`) | Module isolation rules and the SentinelMind manifest | Section 15.10 (verbatim) and Appendix A | Specified; not built |
| `infra/README.md` | "Empty until containers (Docker, Compose, Kubernetes)" | Retired with every container file (ADR-017) | Not used |
| `scripts/sync_agent_rules.py` | Generates the five rules files from `AGENTS.md` | Section 19.2 | Retired; tool-specific copies are not kept in the repository |
| `scripts/install_hooks.ps1` | Sets `core.hooksPath` and checks the Git identity | Section 19.3 | Specified; not in the repository |
| `scripts/secrets_scan.ps1` | `gitleaks detect` over the full history | Section 13.3 and 19.3 | `scripts/gitleaks.sh` is the implemented form |
| `scripts/split_repos.ps1` | `git subtree split` for backend and frontend | Section 15.5, plus `git filter-repo` | Specified; not needed until a split |
| `idea.md` (v1.2) | The planning document that claimed nothing was built | Superseded by this file (v1.4) | This file is the only copy |

Nothing in the pack was running code, and nothing in it was needed to run the repository. Anything specified there but not yet built is a task in Section 16 or a backlog item in Appendix J.

---

### Modules division and repository governance (17 December 2026)

##### Modules division

SKYLAR uses a central platform plus independent modules.

##### Existing functionality (E01-E11)

- E01: Central web application.
- E02: Agent orchestration and run control.
- E03: Runtime model and provider routing.
- E04: Memory records.
- E05: Document chunks and citations.
- E06: Voice, TTS, and STT.
- E07: Application integration and external services.
- E08: Evaluation and quality checks.
- E09: Security controls.
- E10: Data, storage, and backup.
- E11: Core platform infrastructure.

##### Proposed modules (M01-M17)

- M01: LLM optimisation experiments.
- M02: Evaluation and benchmarking extensions.
- M03: Adaptive memory and graph indexes.
- M04: Multimodal content.
- M05: Multilingual support.
- M06: Browser automation.
- M07: Federated and reinforcement learning.
- M08: MLOps and data pipelines.
- M09: RAG and retrieval extensions.
- M10: Video and anomaly detection.
- M11: LLM benchmarking.
- M12: DevPilot.
- M13: Coding and developer agents.
- M14: SentinelMind, specified but not built and defensive-only.
- M15: Security and governance layer.
- M16: Agentic voice and multimodal interaction.
- M17: Advanced voice interaction.

##### Repository governance

- Module repositories use the name format `skylar-module-<module-name>`.
- The central repository uses `skylar/modules/skylar-module-<module-name>/`.
- Git submodules are the documented preferred approach.
- Repositories are created only through approval gates.
- No uncreated repository or submodule is claimed to exist.

##### Module rules

- The central platform remains the orchestration authority.
- Modules own their internal implementation.
- Modules do not share private databases.
- Modules communicate through versioned contracts and explicit adapters.
- Dependencies and ownership are documented in `docs/architecture/MODULE_DEPENDENCY_MAP.md`.
