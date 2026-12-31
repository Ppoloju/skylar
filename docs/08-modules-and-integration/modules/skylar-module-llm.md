# skylar-module-llm

An independent project in the SKYLAR ecosystem: module **E03 — Local LLM and Model Management**.

| Field | Value |
|---|---|
| Module ID | E03 |
| Module name | Local LLM and Model Management |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-llm` |
| Current status | IMPLEMENTED as an independent repository (with thin central adapter) |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Provide local and optional cloud model providers, routing, fallback, budgets and the embedding runtime.

## Scope and responsibilities
- Providers (fake, Ollama, optional cloud off by default), router with timeout/retry/fallback/budget, model catalogue, embedding runtime, usage reporting, batch/reset, prompt guard.
- Ollama quality and speed: `MODULE_LLM_MODEL` defaults to `llama3.2:3b`, short plain prompts go to `MODULE_LLM_FAST_MODEL` (default `llama3.2:1b`) with fallback to the main model, `MODULE_LLM_KEEP_ALIVE` (default `30m`) keeps the model loaded, and `llm.complete` allows up to 60 s (`MODULE_LLM_TIMEOUT_S` default `60`).
- Independent module exposes health, capabilities, streaming, routing, embeddings and token scopes.

## Requirements
Derived requirement from Parts 2–4; D2/D5–D8/D10 resolved on 18 December 2026; contract v1.0.0 frozen 19 December 2026.

## Architecture
Independent FastAPI service in its own repository. Central keeps Settings UI and cloud-key/budget policy. Central `packages/llm` still serves central chat; E03 is an optional module through a thin health/stream adapter.

## Dependencies
No required core dependency. Optional network to loopback Ollama or a configured cloud provider.

## Interfaces (API boundary)
Implemented capabilities: model completion, streaming, routing, embeddings, batch/reset, health/capabilities; scoped per-module tokens; prompt guard.

## Permissions
Local-only default. Cloud calls require explicit central permission and budget. Keys never appear in logs or module responses. Module token scopes enforced module-side.

## Security boundaries
TLS/loopback service, bearer tokens with scopes, prompt guard, clean streamed output, encrypted task store when `MODULE_LLM_STORE_KEY` is set, shared data-folder write lock.

## Configuration
Own `.env.example` and `MODULE_LLM_STORE_KEY`; `USE_MODULE_LLM`, `SKYLAR_MODULE_LLM_URL`, `SKYLAR_MODULE_LLM_TOKEN` for the central adapter (present in `backend/.env.example` and typed `Settings`). `config/modules.yaml` has an enabled `llm` record with a token hash, all six capability scopes, a `start` block and the checkout `${SKYLAR_HOME}/modules/llm` (a local directory junction to `modules/skylar-module-llm`; its ignored `.env` holds the module settings and matching token hash).

## Integration approach
Thin central health/stream adapter in `backend/api/skylar_api/adapters/llm.py` behind `USE_MODULE_LLM` + network switch; E03 audit events wired; gateway scope check applies when an enabled registry record exists. Not a submodule. Enabled `config/modules.yaml` record exists; the scheduler starts the module from it and the gateway checks `auth.scopes`. Central chat still uses central `packages/llm` (ADR-028).

## Repository naming and URL
- Repository: `skylar-module-llm`
- GitHub: https://github.com/Ppoloju/skylar-module-llm
- Local clone: `modules/skylar-module-llm/`

## Implementation status
IMPLEMENTED independent module v0.1.0, contract v1.0.0, 115 module tests passed on 2026-12-31 (113 in the 2026-12-26 audit). Not fully integrated into the central app.

## Verification status
Module checks passed (ruff, format, mypy, pytest, 115 passed on 2026-12-31). Live cloud calls not verified. Central adapter tests pass. Not registered as a Git submodule.

## Remaining work
- Move central chat onto E03 routing (Wave 2 parity; ADR-028 keeps central `packages/llm` as fallback).
- Register the submodule only with approval; live cloud verification when configured.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
Independent repo README/docs: `modules/skylar-module-llm/README.md`, `docs/api.md`, `docs/architecture.md`, `docs/testing.md`, `docs/stage-c-report.md`.

## Notes
Extraction complexity: Medium. Existing central code: `backend/packages/llm/llm/` (`providers`, `router`, `cloud`, `types`), `backend/scripts/ollama_client.py`, model routes, `ModelSelector.tsx`. Independent module: `modules/skylar-module-llm/` — 6 capabilities, fake/Ollama providers, streaming, embeddings, batch/reset, prompt guard, persisted task state.
