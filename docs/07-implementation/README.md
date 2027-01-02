# Stage 7 — Implementation

This stage owns implementation status and the code map. The **only implementation ledger** is [`idea/part-06-implementation-plan.md`](../01-idea-and-vision/idea/part-06-implementation-plan.md) §16. Do not create a second ledger.

## Current implementation status

Summary as verified on 2026-12-26 to 2026-12-27 (IST); full evidence in the [complete audit](../reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md):

| Area | Status | Evidence |
|---|---|---|
| Central FastAPI service and React web app | Implemented | `backend/api/skylar_api/`, `frontend/src/`; backend check, Vitest, build, Playwright |
| Streaming chat, history, context summaries, model selection | Implemented | `main.py` chat routes, `context.py`; `test_context.py`, `test_stop.py`, `e2e/chat.spec.ts` |
| Voice input/output (faster-whisper, Piper) | Implemented | `backend/packages/voice/`; voice tests; live checks ran in the improvement pass |
| Scoped memory, hybrid retrieval, review, export | Implemented | `backend/packages/memory/`; memory tests |
| PDF/DOCX document Q&A with citations | Implemented | `memory/documents.py`, document routes; document tests |
| Web research pipeline, API, UI | Implemented in central | `backend/packages/research/`, `/api/research`, Research mode |
| Agents, task board, coordinator, budgets | Implemented | `backend/packages/agents/skylar_agents/`; agent tests |
| Approval-gated tools, workspace confinement | Implemented | `backend/packages/tools/`; tool/approval tests |
| Audit, export, encrypted backups, kill switch, device tokens, TLS settings | Implemented | `db.py`, `scripts/backup.py`, `runs.py`, `devices.py`, `headers.py` |
| Evaluation scripts and benchmarks | Implemented | `backend/scripts/`, raw data `idea/benchmarks/` |
| Contract v1.0.0 and contract kit | Implemented | `contracts/modules/v1/` |
| Central module registry loader, process helper, token rotation/revocation, gateway scope checks for enabled registry records | Partially implemented | `backend/api/skylar_api/modules/`, `core/module_tokens.py`, `tests/test_module_*` |
| E03 `skylar-module-llm` | Implemented independent module v0.1.0; thin central adapter and chat provider | `modules/skylar-module-llm/`; 116 tests |
| M12 `skylar-module-software-engineering` (DevPilot MVP) | Implemented independent module v0.1.0; thin central adapter | `modules/skylar-module-software-engineering/`; 101 tests |
| E11 `skylar-module-research` | Implemented independent standalone module v0.1.0, Stage C passed 2027-01-02; no central adapter or enabled registry record yet | `modules/skylar-module-research/`; 21 tests |
| Live `config/modules.yaml`, health poller, on-demand scheduler, generic router, registry API, generic execute/status routes | Implemented | `backend/api/skylar_api/modules/`; `config/modules.yaml` |
| Submodule registration for E03, M12 and E11 | Registered in `.gitmodules`; pinned in the central index | `MODULE_REPOSITORY_PLAN.md` §11 |
| SentinelMind | Specification only (scaffolded) | `modules/sentinelmind/` |
| GraphRAG (M03) | Planned, not implemented | Catalog only |
| Other 25 module repositories | Planned | Catalog/module files |
| Android companion, Gate 12 real-phone check | Open | Ledger Phase 12.7 |
| Gmail/Google app linking | Planned, not built | Audit |

## Code map

| Path | Contents |
|---|---|
| `backend/api/skylar_api/` | FastAPI app, routes, DB models, context, limits, security headers, module registry/adapters |
| `backend/api/migrations/` | Alembic migrations 0001–0007 |
| `backend/packages/core/` | Settings, errors, logging, prompts, untrusted text, token hashing |
| `backend/packages/llm/` | Providers, router, cloud budget |
| `backend/packages/memory/` | Memory, embeddings, retrieval, documents |
| `backend/packages/tools/` | Tool registry, permissions, built-ins, workspace, audit |
| `backend/packages/voice/` | Whisper STT, Piper TTS, workers |
| `backend/packages/research/` | Search, fetch, pipeline, verification, cache, module adapter |
| `backend/packages/agents/skylar_agents/` | Agent loop, coordinator, registry, tasks, runs, taint |
| `backend/prompts/`, `backend/agents/`, `backend/skills/` | Versioned prompts, runtime agent definitions, skill packs |
| `frontend/` | React + TypeScript page, components, tests, OpenAPI schema |
| `modules/skylar-module-llm/` | E03 independent repository (nested, untracked) |
| `modules/skylar-module-software-engineering/` | M12 independent repository (nested, untracked) |
| `modules/sentinelmind/` | SentinelMind specification |
| `contracts/modules/v1/` | Frozen module contract, schemas, fixtures, test kit |
| `config/` | `modules.yaml.example` and notes |
| `docs/01-idea-and-vision/idea/` | Authoritative specification and ledger (moved from `idea/` on 2026-12-28) |

## Phase ledger summary

Phases 0–11 are recorded complete with documented gaps; Phase 12 is in progress (12.1–12.6 and 12.8 done; 12.7 Android companion and Gate 12 real-phone check open). Phase 6B Figma artwork is optional. Always read the ledger for the authoritative task state.

## Links

- **Upstream:** [Engineering and Design](../06-engineering-and-design/README.md)
- **Downstream:** [Testing and Evaluation](../09-testing-and-evaluation/README.md), [Releases and Current State](../11-releases-and-current-state/README.md)
- **Module details:** [Modules and Integration](../08-modules-and-integration/README.md)
