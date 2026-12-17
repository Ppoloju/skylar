# SKYLAR master architecture

Status: **proposed**. This document builds on the Part 1 audit. It does not replace the existing specification or the Phase ledger.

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
- One new existing boundary is proposed: **E11 Web Research and Verification**. The repository has a separate `research` package with search, fetch, pipeline, verify and cache. It is not covered by E05 document RAG. It needs an explicit owner and later an API/UI, because the Part 1 audit found the package exists but is not wired into the API or UI.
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

## 9. Current implementation status

This architecture is not implemented.

- No separate module repositories exist.
- No module API contract is enforced in code yet.
- The current backend is still a modular monolith with workspace packages.
- The current API has no module registry and no generic `/capabilities` or `/execute` endpoints.
- The current `modules/sentinelmind` folder is specification only and holds no runnable code.
- Existing checks from Part 1: the backend check command is blocked by lint/format errors in two untracked scripts; mypy, pytest, frontend tests, build, Playwright and the security task passed when run separately.
