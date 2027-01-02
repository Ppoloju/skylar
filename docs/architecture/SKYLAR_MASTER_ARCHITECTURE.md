# SKYLAR master architecture

Status: **partly implemented** (updated 2026-12-27). The modular target stays as designed; the central monolith still runs the core product, and M12 and E03 exist as independent module repositories with thin central adapters. This document builds on the Part 1 audit. It does not replace the existing specification or the Phase ledger.

## 1. Goal

SKYLAR becomes a local-first central platform that coordinates independently developed modules.

- The existing FastAPI service, React page, agents, memory, document Q&A, voice, tools, evaluation, database and security controls stay as the foundation.
- Existing capabilities move into independent repositories only after their boundaries, contracts and tests are ready.
- Each of the 17 new specialised modules gets its own repository.
- The central SKYLAR repository keeps orchestration, user interfaces, registry, policy enforcement and integration adapters. It does not become a copy of every module.

## 2. Architecture at a glance

```text
                         +-----------------------------+
                         |   Central SKYLAR platform   |
                         |  repo: skylar               |
                         |                             |
                         |  React UI + FastAPI gateway |
                         |  Registry / discovery       |
                         |  Auth / policy / approvals  |
                         |  Scheduler / audit / health |
                         +--------------+--------------+
                                        |
                     versioned HTTP module contract (localhost)
                                        |
        +-------------------------------+-------------------------------+
        |                               |                               |
  Existing modules E01-E11       Specialised modules M01-M17       SentinelMind
  (own repositories)             (own repositories)                (inside M14 repo)
        |                               |                               |
  own tests, docs, version        own tests, docs, version        mock-only research
  own local data/config           own local data/config           own data folder
```

The central platform is the only component that holds the user token, the central vault and the platform audit log. A module never reads the vault or the core database directly.

## 3. Existing foundation that stays unchanged

These elements stay in the central platform:

- FastAPI gateway and React/TypeScript page, served on one origin.
- Authentication: access token, device tokens, loopback binding, remote allow-list and TLS settings.
- Security headers, body limits, rate limits, kill switch and approval UI.
- Central user-facing views: chat, agents, memory, knowledge, activity, settings.
- Module registry, module tokens, orchestration and platform audit.
- The specification in `idea/`, the ADRs and the official Phase ledger.

The existing module code is migrated behind contracts over time. Existing security controls are never removed or bypassed during extraction.

## 4. Responsibilities

| Responsibility | Owner |
|---|---|
| User interface and user session | Central platform |
| Central access token, device tokens and permissions | Central platform |
| Module discovery, health, routing and process lifecycle | Central platform |
| Cross-module task orchestration and resource limits | Central platform |
| Policy enforcement and platform audit sink | Central platform + E09 |
| Conversation logic and history | E01 |
| Agent loop, task board, skills and delegation | E02 |
| Model providers, routing and budget checks | E03 |
| Long-term memory and recall | E04 |
| Document ingestion, chunking, retrieval and citations | E05 |
| Speech in and speech out | E06 |
| Tool registry, permission gate and approval workflow | E07 |
| Existing evaluation suites and benchmark runner | E08 |
| Platform security policies, privacy controls, audit and backup/restore | E09 |
| Managed persistence, migrations and export/delete adapters | E10 |
| Web search, page fetch, research pipeline and claim verification | E11 |
| Specialised capabilities | M01–M17 |
| SentinelMind research subproject | Subproject inside M14 |

## 5. Existing module boundaries

The ten candidates in the brief were checked against the source.

- E01 to E10 are all kept.
- **E11 Web Research and Verification** is an approved boundary (D1, 18 December 2026). The separate `research` package holds search, fetch, pipeline, verification and cache. On 18 December 2026 the central `/api/research` route and the page's Research mode were wired to it. The independent `skylar-module-research` repository now exists (v0.1.0, contract v1.0.0, Stage C passed 2027-01-02) and is registered as a Git submodule. It is standalone: no central adapter is wired and it is not enabled in `config/modules.yaml` yet.
- The avatar/presence code stays in the central UI layer. It is small and has no independent backend service need.

Proposed count: **11 existing modules + 17 new modules = 28 module repositories**, plus the central `skylar` repository. This is a change from the brief's initial 27-module target and needs approval (see ADR-022).

## 6. Technology choice

No single technology is forced on every repository.

- Default for existing backend modules and ML modules: Python 3.12, FastAPI, Pydantic and `uv`.
- Browser UI stays in the central React/TypeScript project. A module can include a small standalone demo page if it helps verification.
- Heavy ML modules may add PyTorch, ONNX Runtime, scikit-learn or similar only when needed.
- SentinelMind keeps its own documented Python + Java Spring Boot design inside M14.
- OpenAPI is the contract source for HTTP modules. MCP is optional where it adds value, not mandatory.

## 7. Development stages

| Stage | Outcome | Gate |
|---|---|---|
| A — Architecture | This document set, module boundaries, contract and repository plan | User approval of Part 2 |
| B — Independent development | Each module exists in its own repository with tests, docs and a standalone demo | Clean clone starts and passes its own checks |
| C — Independent verification | Clean-environment install, contract, security, resource and coverage checks | Module verification report |
| D — Central integration | Registry entries, adapters, configuration and permission wiring in SKYLAR | Integration tests through the central platform |
| E — Ecosystem | Modules are discovered, scheduled and upgraded independently; one failure is isolated | Platform acceptance gate |

Part 2 stops at Stage A. It does not create repositories or modify runtime code.

## 8. Non-negotiable boundaries

1. A module must not import code from the central SKYLAR repository.
2. A module must run without the central repository, its database or its vault.
3. The central platform must not copy module logic into its own source tree.
4. A module must not read SKYLAR secrets, the vault or private data directly.
5. A module failure must not crash the central platform.
6. All side-effecting actions need an explicit permission and audit path.
7. SentinelMind stays mock-only, public/synthetic-data-only and inside M14.
8. The official implementation ledger is not edited by Part 2.

## 9. Current implementation status (updated 2027-01-02)

The architecture is partly implemented.

- The backend is still a modular monolith with uv workspace packages. The core product runs without any module repository.
- Contract v1.0.0 is frozen in [`contracts/modules/v1/`](../../contracts/modules/v1/CONTRACT.md), with 9 schemas, 24 fixtures, a shared test kit and a reference app.
- Three independent module repositories exist locally: `modules/skylar-module-software-engineering/` (M12, DevPilot), `modules/skylar-module-llm/` (E03) and `modules/skylar-module-research/` (E11). All three declare contract v1.0.0 and have their own tests, docs and lock files. All three are registered Git submodules in `.gitmodules`, pinned to commits in the central index. M12 and E03 have thin central adapters; E11 is standalone with Stage C passed and has no central adapter yet.
- Central partial integration exists: `skylar_api/modules/registry.py` loads and validates `config/modules.yaml`; `modules/process.py` starts module processes with token injection; `modules/runtime.py` starts enabled records at app startup and stops them on shutdown; `modules/tokens.py` stores only token hashes and syncs module token stores; `modules/authorization.py` enforces required scopes at the gateway for enabled registry records; M12 and E03 have central adapters and routes. Both adapters read typed `Settings` and `.env.example` names, and E03 health/stream routes write central audit events. `config/modules.yaml` has enabled `llm` and `m12` records with token hashes, scopes, start blocks and checkouts under `${SKYLAR_HOME}/modules/<id>`.
- Also built: on-demand start and idle stop, periodic health polling, generic capability routing with retry, fallback, circuit breakers and metrics, the registry API, and generic `POST /api/modules/{module_id}/execute` and `GET /api/modules/{module_id}/status/{task_id}` routes. Central chat uses E03 through its HTTP adapter when `USE_MODULE_LLM=1` and `SKYLAR_NETWORK_ALLOWED=1`, and falls back to central `packages/llm` otherwise. Not built yet: cross-module export/delete. A module without a registry record stays in legacy feature-flag mode and has no central scope list yet.
- `modules/sentinelmind` is still specification only and holds no runnable code.
- The remaining 25 module repositories are proposed. E11 is created as a standalone module with Stage C passed, but it is not enabled in `config/modules.yaml` and the central `/api/research` route still uses the in-monolith research package. See the [complete audit](../reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md) for the verified test counts and full feature inventory.

## 10. LLM ownership decision (2026-12-27)

- **Decision update (2027-01-02):** central chat now uses E03 through `ModuleLLMProvider` in `backend/api/skylar_api/adapters/llm.py` when `USE_MODULE_LLM=1` and `SKYLAR_NETWORK_ALLOWED=1`. With the flag off (the default), chat uses the central `backend/packages/llm` as before.
- **Why:** E03 owns model routing under ADR-028. The provider bridge keeps the central chat stream, history, memory, tools and stop behaviour unchanged while E03 stays an independent module with its own contract, tests and data.
- **Boundary:** the thin HTTP adapter in `backend/api/skylar_api/adapters/llm.py` is the only central client for E03. The module never imports central code; E03 runs standalone with its own `.env` and data folder.
- **Compatibility and migration:** the flag stays the rollback path. Parity checks for streaming, model routing, budgets/limits, error and cancellation behaviour, token rotation and provider configuration are still needed before the flag becomes the default.
