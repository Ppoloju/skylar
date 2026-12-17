# Repository and module structure standard

**Status:** Proposed standard. Normative layout for every independent module repository and clarifications for the central `skylar` repository.
**Source documents:** [`MODULE_REPOSITORY_PLAN.md`](MODULE_REPOSITORY_PLAN.md) (repository count, names, ownership), [`STANDALONE_EXECUTION_STANDARD.md`](STANDALONE_EXECUTION_STANDARD.md) (standalone requirements), [`docs/research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md`](../research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md) (naming research baseline), [`idea/part-05-repository-and-setup.md`](../../idea/part-05-repository-and-setup.md) and [`idea/part-06-implementation-plan.md`](../../idea/part-06-implementation-plan.md) (current monorepo layout).
**Decision dependency:** D2 (28+1 repository count), D10 (canonical names and docs layout) are **pending approval**. This document describes the proposed target; nothing here authorises repository creation.
**Date:** 2026-12-16

---

## 1. Purpose

Define one repeatable repository structure so every module is independently installable, runnable, testable and reviewable, and so reviewers and coding agents can find the same things in the same places across 29 repositories.

## 2. Repository inventory (proposed)

| Repository | Role | Status |
|---|---|---|
| `skylar` | Central platform: FastAPI gateway, React UI, registry, orchestration, policy/audit enforcement, adapters, `idea/` spec copy | Exists (this repository) |
| `skylar-module-<name>` × 28 | Independent modules E01–E11, M01–M17 | Proposed — none created |

Full name mapping: [`MODULE_REPOSITORY_PLAN.md`](MODULE_REPOSITORY_PLAN.md) §3. SentinelMind is a subproject inside `M14` (`skylar-module-security-compliance/sentinelmind/`), not a separate repository (pending D3).

## 3. Standard module repository layout

```text
skylar-module-<name>/
  README.md                  identity statement, purpose, quick start, contract summary, status
  LICENSE                    module licence or licence assessment note
  SECURITY.md                vulnerability reporting and security boundary
  CHANGELOG.md               release history (keep a changelog format)
  VERSION                    semantic version, single source for the release tag
  pyproject.toml             project metadata, dependencies, tool config
  uv.lock                    committed lock file (uv)
  .env.example               every variable name + safe default; NO secrets
  .gitignore                 must ignore .env, data/, logs/, models/, *.db, voices/
  src/<package>/             module implementation (src layout)
    __init__.py
    main.py / app.py         process entrypoint (uv run <command>)
    api/                     HTTP layer: routes, schemas, error envelope
    core/                    domain logic, capability registry
    ports/                   interfaces to external services (llm, fetch, store)
    adapters/                concrete providers incl. fakes for tests
    audit.py                 local audit event emission
  tests/
    unit/                    unit tests, no network
    contract/                common contract test kit instances
    integration/             module-local integration tests (offline by default)
    fixtures/                synthetic data and recorded responses
    security/                auth, egress, redaction, injection tests
  contracts/                 pinned copy of the contract schemas/fixtures used
  docs/
    README.md                docs index
    architecture.md          boundaries, data flow, dependencies, trust zone
    installation.md          clean-clone install steps
    configuration.md         every env var, default, and effect
    api.md                   endpoints/capabilities with examples
    standalone-demo.md       exact commands and expected output (CPU demo)
    testing.md               how to run each test layer
    hardware.md              resource class, demo vs heavy mode needs (if heavy)
    licence-assessment.md    dependency licence review before release
    security.md              threat model and module-specific rules
    limitations.md           known limits, non-goals, unimplemented items
    versioning.md            compatibility commitments and deprecation policy
    integration.md           how central SKYLAR adapts this module (adapter notes)
    status.md                honest implementation status: implemented vs planned
  examples/
    config.example.*         example configuration
    requests/                sample API requests/responses
  scripts/
    demo.*                   standalone demonstration entrypoint
    verify_stage_c.*         Stage C verification helper (optional)
  .github/workflows/
    ci.yml                   lint, format, typecheck, offline tests, contract tests
    security.yml             secret scan + dependency audit (or folded into ci.yml)
```

### 3.1 Mandatory vs conditional items

| Item | Requirement |
|---|---|
| `README.md` + identity statement | Mandatory |
| `LICENSE`, `SECURITY.md`, `CHANGELOG.md`, `VERSION` | Mandatory |
| `pyproject.toml` + committed lock file | Mandatory |
| `.env.example` (names only) | Mandatory |
| `src/` + `tests/` layout | Mandatory |
| `docs/` set in §3 | Mandatory (short is fine for small modules; every listed file must exist) |
| `contracts/` pinned contract fixtures | Mandatory for HTTP-contract modules |
| `.github/workflows/ci.yml` | Mandatory |
| `docs/hardware.md` | Mandatory for modules declaring a non-lightweight resource class |
| `scripts/demo.*` CPU demo | Mandatory — every module has a lightweight CPU demo mode |
| `examples/` | Mandatory at least one config/request example |
| Java/Maven layout | Only for SentinelMind's Java component inside M14 |
| Frontend assets | Only for modules explicitly approved to ship UI (none by default) |

## 4. Central `skylar` repository structure (existing, unchanged)

The central repository keeps its current monorepo layout documented in `idea/part-05-repository-and-setup.md` and `idea/part-06-implementation-plan.md`: `backend/` (uv workspace: `api/`, `packages/`, `tests/`, `scripts/`, `prompts/`, `agents/`, `skills/`), `frontend/`, `idea/`, `setup/`, `modules/` (SentinelMind spec home), `docs/` (this documentation system), `reference/` (read-only, git-ignored).

Central-only additions as integration proceeds (proposed, not yet created):

```text
backend/packages/registry/       module registry records + loader
backend/packages/adapters/       per-module HTTP adapters (thin clients)
backend/config/modules.yaml      module registry configuration
backend/contracts/modules/v1/    canonical contract schemas + fixtures
```

These are **proposed** Wave 0/Stage E items from `docs/roadmap/part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`; none exist yet and none may be created without approval.

## 5. Independence rules (normative)

Restating `STANDALONE_EXECUTION_STANDARD.md` §5–6 as binding rules:

1. No module imports from `skylar`, `skylar_api`, `core`, `llm`, `memory`, `tools`, `voice`, `research`, `skylar_agents`, `presence`, or another module repository.
2. No module reads `SKYLAR_HOME` paths, `backend/.env`, `backend/data/skylar.db`, backups, voices or workspace directly.
3. No module assumes the central backend is running.
4. Cross-module communication is HTTP contract only, with scoped per-module tokens (pending D6).
5. Module source code is canonical in the module repository; the central repo keeps only adapters, registry entries and config.

## 6. Naming rules

- Repositories: `skylar-module-<short-name>`, lowercase ASCII, digits, hyphens (pending D10).
- Python packages inside a module: `<short_name>` with underscores (e.g. `skylar-module-llm-optimisation` → package `llm_optimisation`), avoiding the `skylar_` prefix reserved for central packages (`skylar_agents` convention).
- Branch naming, commit style and PR rules: `docs/roadmap/part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md`.
- Documentation file names: `SCREAMING_SNAKE_CASE.md` for canonical documents, matching the existing `docs/` convention.

## 7. What this standard does not do

- It does not create repositories, move code, or change the monorepo.
- It does not approve D1–D10 or Q1–Q17.
- It does not require every module to use every listed technology — per-module stacks follow `docs/research/MODULE_TECHNOLOGY_DECISION_MATRIX.md` subject to D7.
