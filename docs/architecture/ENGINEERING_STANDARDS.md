# Engineering standards

**Status:** Engineering standard for all SKYLAR module repositories and the central `skylar` repository (updated 2026-12-26).
**Scope:** Language, tooling, coding, configuration and dependency conventions. Normative companion to the architecture in this folder.
**Source documents:** [`idea/`](../01-idea-and-vision/idea/README.md) (authoritative specification), [`MODULE_API_STANDARD.md`](MODULE_API_STANDARD.md), [`MODULE_SECURITY_STANDARD.md`](MODULE_SECURITY_STANDARD.md), [`STANDALONE_EXECUTION_STANDARD.md`](STANDALONE_EXECUTION_STANDARD.md), [`MODULE_REPOSITORY_PLAN.md`](MODULE_REPOSITORY_PLAN.md), [`docs/research/MODULE_TECHNOLOGY_DECISION_MATRIX.md`](../research/MODULE_TECHNOLOGY_DECISION_MATRIX.md), [`setup/environment.md`](../../setup/environment.md).
**Decision dependency:** D2 and D7 (repository count and per-module technology stack) were resolved on 18 December 2026.
**Date:** 2026-12-16, updated 2026-12-26

---

## 1. Purpose and authority

This document defines the engineering baseline every SKYLAR module and the central platform must follow so that 29 repositories (28 modules + central `skylar`; target approved under D2) can be developed by different people and coding agents without guessing.

Rules of authority:

1. `idea/` is the authoritative specification. Where this document and `idea/` disagree, `idea/` wins and the discrepancy is recorded in the documentation discrepancy register (`docs/roadmap/part-05/DOCUMENTATION_CONSOLIDATION_PLAN.md`).
2. Approved architecture decision records (ADR-001 to ADR-026 in `idea/part-10-appendices-g-m.md`, plus any added later) outrank this document.
3. This document outranks individual module convenience choices. A module that needs a deviation must record it in its own `docs/architecture.md` and, if it changes a shared contract, raise it as a contract change (see [API_AND_CONTRACT_ENGINEERING_STANDARD.md](API_AND_CONTRACT_ENGINEERING_STANDARD.md)).
4. D1–D10 and Q1–Q17 were resolved on 17–18 December 2026. This standard does not itself create repositories or approve new modules; see `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md`.

## 2. Language and runtime standards

### 2.1 Default stack (approved under D7; built stack for M12/E03)

| Concern | Standard | Notes |
|---|---|---|
| Language | Python 3.12 | Matches existing `backend/` (`requires-python` in `backend/pyproject.toml`) and Appendix K environment of record |
| Web framework | FastAPI + Pydantic v2 | Existing backend standard; modules implementing the HTTP contract should prefer it unless a documented reason exists |
| Dependency management | `uv` with committed lock file (`uv.lock`) | Matches existing backend; `uv sync --frozen` must reproduce the environment |
| Package layout | `src/` layout with a distributable package | Keeps tests and scripts outside the importable package |
| Frontend (central only) | React + TypeScript + Vite | Central `skylar` only; modules do not ship UIs by default |
| Database | SQLite first | File-based, zero infrastructure; PostgreSQL only where the existing platform already requires parity (see `MODULE_DATA_OWNERSHIP.md`) |
| Async | `asyncio` at the HTTP boundary; sync allowed inside CPU-bound workers behind an executor | One heavy workload at a time (single-heavy-slot rule) |

### 2.2 Permitted deviations

- **Java 21 / Spring Boot** is permitted only inside SentinelMind (`modules/sentinelmind` → future `M14/sentinelmind/`) where its spec requires it. No other module may introduce a JVM dependency without an approved ADR.
- **Node/TypeScript** is permitted only for the central frontend and for modules that must embed a browser-automation or Node-only tool; document the reason.
- **Other languages** require an approved decision record before use.

### 2.3 Mandatory vs optional

Mandatory for every module repository: Python 3.12 or an approved alternative, a lock file, `pyproject.toml` (or the stack's equivalent manifest), and the test tooling in Section 5.

Optional and must be off by default: GPU runtimes, cloud SDKs, vector databases (Neo4j, FalkorDB, Qdrant), message brokers, observability stacks, MCP servers (D9 resolved 18 December 2026 — MCP stays optional/off by default).

## 3. Coding standards

### 3.1 Naming and structure

- Package and module names: `snake_case`; public classes `PascalCase`; functions and variables `snake_case`; constants `UPPER_SNAKE_CASE`.
- Capability names in the HTTP contract use `namespace.verb` (lowercase, digits, dots) per `MODULE_API_STANDARD.md` §6.
- Configuration environment variables use the module prefix `MODULE_<NAME>_` (e.g. `MODULE_EXAMPLE_PORT`), matching `STANDALONE_EXECUTION_STANDARD.md` §3. Never reuse central secret names.
- One capability per module boundary where practical; deep module internals stay private — cross-module access is only through the HTTP contract.

### 3.2 Type annotations and validation

- All public functions and API boundary models are fully type-annotated. `mypy` must pass in strict-enough mode to catch `Any` leakage at boundaries (match the existing backend `mypy` configuration).
- Request/response payloads are Pydantic models with `extra="forbid"` where the contract requires unknown-field rejection (`MODULE_API_STANDARD.md` §7).
- No `Any` in contract schemas; use explicit `Json`-typed fields only where the schema genuinely allows arbitrary JSON.

### 3.3 Formatting, linting, typing

The existing central gate is `ruff check`, `ruff format --check`, `mypy`, `pytest` via `backend/scripts/tasks.py check` (see `CONTRIBUTING.md`). Module repositories adopt the equivalent:

- `ruff` for lint and format (line length and rules consistent with the central `pyproject.toml`).
- `mypy` on the package source and public API surface.
- `pytest` for tests.
- These four must pass before a PR is mergeable. CI must run the same commands.

### 3.4 Error handling and logging

- HTTP errors use the common error envelope (`MODULE_API_STANDARD.md` §10). Never leak stack traces, absolute paths, file contents or secrets in responses.
- Expected failures return structured errors; unexpected failures are logged with `request_id`/`task_id` and return `internal_error`.
- Logging uses the standard `logging` module (or the module's documented equivalent), structured fields where available, and never logs tokens, keys, or private payloads (`MODULE_SECURITY_STANDARD.md` §13).
- Cancellation is cooperative: long work checks a cancellation flag at safe boundaries and never leaves a half-written persistent record (`MODULE_API_STANDARD.md` §9).

### 3.5 Configuration and secrets

- All configuration comes from environment variables or a module-local config file; never from committed files.
- `.env.example` lists every variable with a safe default and no real value.
- `.env`, `data/`, `workspace/`, `voices/`, backups, databases, model files and logs are git-ignored in every module repository.
- Secrets never appear in code, Git, logs, fixtures, prompts or API responses (`idea/` Appendix F; `MODULE_SECURITY_STANDARD.md` §6).

### 3.6 Dependency injection and boundaries

- External services (LLM providers, fetchers, databases) are accessed through small interfaces/protocols so tests can substitute fakes.
- Default test and demo paths must work with fake providers and synthetic fixtures — no paid API and no network required.
- Module internals are not modified to accommodate central SKYLAR integration; integration happens through the central adapter (see `STANDALONE_EXECUTION_STANDARD.md` §5 and `INTEGRATION_AND_RELEASE_STANDARD.md`).

## 4. Repository standards

The normative repository layout is defined in [REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md](REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md). Summary of the non-negotiables:

- Each module is its own repository named `skylar-module-<short-name>` (D10 resolved 18 December 2026).
- Mandatory contents: `README.md` with the identity statement, `LICENSE`, `SECURITY.md`, `CHANGELOG.md`, `VERSION`, `docs/`, source, tests, `.env.example`, lock file, CI workflow.
- `docs/` inside each module covers: purpose, scope, non-goals, architecture, dependencies, installation, configuration, standalone execution, API, examples, testing, security, limitations, versioning, integration notes, and honest implementation status.
- A module must be independently installable, runnable, testable and understandable from a clean clone.

## 5. Testing standards

The full testing model is defined in `docs/roadmap/part-05/TESTING_AND_VERIFICATION_STRATEGY.md`. Engineering-level requirements:

- Default test execution requires no network, no paid API, no private data, no GPU and no large model download.
- Contract tests from the common kit (`MODULE_API_STANDARD.md` §15) are mandatory for every HTTP module.
- A skipped or unexecuted test is never reported as passed. Evidence labels (`verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`) apply to all verification claims.
- Heavy modes (live providers, GPU, large models) are opt-in jobs clearly labelled in CI and excluded from the default offline pass.

## 6. Documentation standards

- Every repository has the documentation set listed in Section 4 and distinguishes **implemented** from **planned** functionality explicitly.
- Module docs link back to `idea/` source sections and to the canonical `docs/` documents they depend on.
- The repository-wide documentation system (`docs/`) is governed by `docs/roadmap/part-05/DOCUMENTATION_GOVERNANCE.md`.

## 7. Change control

- No module may weaken the central security gateway, the permission gate, the audit log or the kill switch through its own code (`MODULE_SECURITY_STANDARD.md` §1, §12).
- Contract changes require a new contract minor/major version and updated contract fixtures; they are never made silently inside `/v1` (`MODULE_VERSIONING_AND_RELEASE_POLICY.md`).
- Commits follow the repository rules: short messages, one logical change, no AI/attribution trailers (`CONTRIBUTING.md`).
