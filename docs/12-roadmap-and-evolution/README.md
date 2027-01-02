# Stage 12 — Roadmap and Future Evolution

This stage owns remaining work, deferred capabilities and future direction. Roadmap changes must preserve historical context.

## Authoritative roadmap records

| Record | Location |
|---|---|
| Final implementation roadmap | [`roadmap/part-10/FINAL_IMPLEMENTATION_ROADMAP.md`](../roadmap/part-10/FINAL_IMPLEMENTATION_ROADMAP.md) |
| Master implementation roadmap | [`roadmap/part-04/MASTER_IMPLEMENTATION_ROADMAP.md`](../roadmap/part-04/MASTER_IMPLEMENTATION_ROADMAP.md) |
| Module-by-module roadmap | [`roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md`](../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md) |
| Development waves and milestones | [`roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md`](../roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md) |
| Dependency and critical path | [`roadmap/part-04/DEPENDENCY_AND_CRITICAL_PATH.md`](../roadmap/part-04/DEPENDENCY_AND_CRITICAL_PATH.md) |
| First production slice and day-one plan | [`roadmap/part-10/FIRST_PRODUCTION_SLICE_AND_DAY_ONE_PLAN.md`](../roadmap/part-10/FIRST_PRODUCTION_SLICE_AND_DAY_ONE_PLAN.md) |
| Readiness and risk register | [`roadmap/part-10/FINAL_READINESS_AND_RISK_REGISTER.md`](../roadmap/part-10/FINAL_READINESS_AND_RISK_REGISTER.md) |
| Final readiness package index | [`roadmap/part-10/README.md`](../roadmap/part-10/README.md) |
| Module development roadmap (research) | [`research/MODULE_DEVELOPMENT_ROADMAP.md`](../research/MODULE_DEVELOPMENT_ROADMAP.md) |

## Remaining work (from verified state)

### Central platform stabilisation (A-series)

- A1 check baseline — **resolved** (scripts tracked and lint-clean; `tasks.py check` passes).
- A2 HSTS documentation/code consistency — verify current status.
- A3 research route documentation — **resolved** (route and UI wired; Q13 closed).
- A4 documentation drift — this centralization pass addresses active drift; keep it current.
- A5 no-coauthor workflow and rule sync — project governance updated.
- A6 Phase 6B closure (avatar artwork optional).
- A7 Phase 12 closure (Android companion and Gate 12).
- A8 PostgreSQL parity — proven 18 December 2026 (PostgreSQL 16.2); re-verify with a test DB URL.
- A9 clean security and E2E re-verification.

### Central module integration (C-series)

- **C1:** live `config/modules.yaml` workflow, capability routing, scope enforcement for legacy path, E03 audit parity, move E03 adapter to a neutral location, add E03 env names to `backend/.env.example`.
- **C2:** periodic health poller, on-demand start/idle stop, single-heavy-workload mutex, module status UI.
- **C3:** generic capability router, registry API, async task map, circuit breaker, cross-module export/delete.

### Module repository governance

- Submodule registration for E03, M12 and E11 is done (`.gitmodules`, pinned commits in `MODULE_REPOSITORY_PLAN.md` §11). E11 is standalone with Stage C passed; its central adapter and registry record remain open.
- LLM ownership: central chat uses E03 when `USE_MODULE_LLM=1` and `SKYLAR_NETWORK_ALLOWED=1`, with central `packages/llm` as the legacy fallback (ADR-028). Remaining work: parity checks before the flag becomes the default.
- No placeholder repositories; create each repository only after explicit approval.

### Module waves

- Wave 1A: E08 extraction, E11 central adapter and registry integration (E11 standalone repository done, Stage C passed 2027-01-02), central adapter proof.
- Wave 1B: E06, M11, M02, M15, M12 increments.
- Wave 2: E04, E05, E01, E07, E02 (after store/port work).
- Wave 3: M01, M09, M03, E09/E10 helpers/ports, M13, M14 base.
- Wave 4: M04, M06, M07, M08, M10, M17, M05, M16 and SentinelMind S1–S6.

### Feature work

- GraphRAG under M03 (not implemented).
- SentinelMind runnable code under M14 (specification only; mock-only rules apply).
- Android companion (Phase 12.7) and real-phone Gate 12.
- Gmail/Google app linking (not built).

## Deferred and rejected capabilities

| Capability | Disposition | Reason |
|---|---|---|
| pgvector / vector database | Deferred (ADR-015/027) | Reopen at 1,000 rows or 100 ms p95 |
| Figma avatar artwork (6B.1–6B.7) | Deferred/optional (Q15) | Code-drawn avatar accepted for prototype |
| Wake word (Phase 6.8) | Deferred/optional | Unbuilt |
| Containers/Kubernetes | Rejected/retired (ADR-017) | Native Windows process; no container phase |
| Paid APIs / cloud AI keys | Rejected by cost rule | Free-only, local-first |
| MCP integration | Optional, off by default (D9) | Not required |
| Optional hosted observability stack | Rejected by cost rule | Lightweight local monitoring |
| Separate SentinelMind repository | Not proposed | Stays inside M14 (D3) |
| Separate DevPilot repository | Not proposed | Stays inside M12 (D4) |

## Links

- **Upstream:** [Implementation](../07-implementation/README.md), [Releases and Current State](../11-releases-and-current-state/README.md)
- **Decisions:** [decisions/README.md](../decisions/README.md)
