# Stage 11 — Releases and Current State

This stage owns release history and the current verified state. Current status must reflect verified implementation, not plans.

## Current state (2027-01-02)

| Area | Status |
|---|---|
| Central chat, memory, document Q&A, research, voice, agents, tools, audit, backups, safety controls | **Implemented** and tested; live external services need local setup and opt-in |
| E03 `skylar-module-llm` | **Implemented** standalone repository v0.1.0, contract v1.0.0, with thin optional central adapter |
| M12 `skylar-module-software-engineering` (DevPilot MVP) | **Implemented** standalone repository v0.1.0, contract v1.0.0, with thin optional central adapter |
| E11 `skylar-module-research` | **Implemented** standalone repository v0.1.0, contract v1.0.0, 5 capabilities, Stage C clean-clone passed 2027-01-02; no central adapter yet and not enabled in `config/modules.yaml` |
| Contract v1.0.0, token rotation/revocation, registry loader, process startup, gateway scope checks for enabled registry records | **Implemented** |
| `config/modules.yaml` live records, health poller, on-demand scheduler, generic router, registry API | **Implemented**; `llm` and `m12` records are enabled with token hashes, scopes and checkouts under `${SKYLAR_HOME}/modules/<id>` |
| GraphRAG, SentinelMind code, other 25 module repositories | **Planned** (SentinelMind is specification only) |
| Android companion and Gate 12 real-phone check | **Open** |
| Submodule registration for E03, M12 and E11 | **Registered** in `.gitmodules`; all three pinned in the central index |
| Generic module execute/status routes and E03 chat path | **Implemented**: `POST /api/modules/{module_id}/execute`, `GET /api/modules/{module_id}/status/{task_id}`; chat uses E03 when `USE_MODULE_LLM=1` and `SKYLAR_NETWORK_ALLOWED=1` (2027-01-02) |

2026-12-30 checks: `skylar-module-llm` passed ruff, format, mypy and 113 tests; `skylar-module-software-engineering` passed ruff, format, mypy and 100 tests; central live loopback tests for module health, token rotation and revocation against both real modules passed (4 tests).
2026-12-31 checks: `skylar-module-llm` passed ruff, format, mypy and 115 tests (60 s `llm.complete` timeout, fast model routing); `skylar-module-software-engineering` passed ruff, format, mypy and 100 tests; all three repository CI workflows passed.
2026-12-31 registry check: `config/modules.yaml` enables `llm` and `m12` with token hashes, scopes and checkouts at `${SKYLAR_HOME}/modules/llm` and `${SKYLAR_HOME}/modules/m12`. A live registry-path run started both modules through the scheduler, read 6 capabilities each, completed `llm.complete` (`llama3.2:1b`), `llm.route` (`llama3.2:3b`) and `m12 contract.check`, and denied capabilities outside the record scopes.
2027-01-02 E11 Stage C check: clean clone of `skylar-module-research` at `c0c5aae` passed `uv sync --frozen` (37 packages), ruff, format, mypy (13 files), 21 tests, gitleaks (0 leaks), pip-audit (no known vulnerabilities) and the demo (2.73 s, peak RAM about 3 MB). A live loopback run with the fake provider passed `/health`, `/capabilities` (5 capabilities), sync `research.search`, async `research.run`, status polling and local cache folder creation. Live SearXNG and DuckDuckGo calls were not exercised. E11 is not wired to a central adapter and is not enabled in `config/modules.yaml`; the central `/api/research` route still uses the in-monolith research package.

Authoritative current status: root [`README.md` §15](../../README.md#15-current-development-status), [complete audit 2026-12-26](../reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md), and the [2026-12-27 centralization report](../reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md).

## Release history

| Release / tag | Scope | Date |
|---|---|---|
| `v0.1-prototype` | Central SKYLAR monorepo prototype | Prototype tag |
| `skylar-module-llm` v0.1.0 | E03 module, contract v1.0.0 | Independent repo |
| `skylar-module-software-engineering` v0.1.0 | M12 module with DevPilot MVP, contract v1.0.0 | Independent repo |
| `skylar-module-research` v0.1.0 | E11 web research module, contract v1.0.0, Stage C passed | Independent repo |
| Contract v1.0.0 | Frozen module HTTP contract | 19 December 2026 |

## Recent central commits (baseline)

- `e531a45` Register E11 research module submodule (2027-01-02)
- `d4cf81d` Add generic module calls and E03 chat path (2027-01-02)
- `9db8d86` Rewrite root README for general readers
- `f368f49` Add repository governance checks and policy
- `9459f61` Add gateway scope checks and consistent module settings
- `e627633` Record complete repository audit and refresh project docs
- `1b9c319` Move project rules to CONTRIBUTING.md and remove AI-tool rule files

## Release documentation

- Module versioning and release policy: [`architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md`](../architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md)
- Integration and release standard: [`architecture/INTEGRATION_AND_RELEASE_STANDARD.md`](../architecture/INTEGRATION_AND_RELEASE_STANDARD.md)
- Final repository and submodule governance: [`roadmap/part-10/FINAL_REPOSITORY_AND_SUBMODULE_GOVERNANCE.md`](../roadmap/part-10/FINAL_REPOSITORY_AND_SUBMODULE_GOVERNANCE.md)
- Final commit and no-coauthor governance: [`roadmap/part-10/FINAL_COMMIT_AND_NO_COAUTHOR_GOVERNANCE.md`](../roadmap/part-10/FINAL_COMMIT_AND_NO_COAUTHOR_GOVERNANCE.md)

## Release rules

- A module release is accepted into SKYLAR only after Stage C verification (clean clone, install, start, `/health`, `/capabilities`, one capability, full test suite, local data folder, stop).
- Central pins a tested module version and compatible contract major.
- No release claims unverified functionality; skipped checks are stated as skipped.
- No co-author or AI-attribution trailers in commit messages.

## Links

- **Upstream:** [Testing and Evaluation](../09-testing-and-evaluation/README.md), [Security and Reliability](../10-security-and-reliability/README.md)
- **Downstream:** [Roadmap and Future Evolution](../12-roadmap-and-evolution/README.md)
