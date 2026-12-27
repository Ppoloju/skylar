# skylar-module-evaluation

An independent project in the SKYLAR ecosystem: module **E08 — AI Evaluation and Observability**.

| Field | Value |
|---|---|
| Module ID | E08 |
| Module name | AI Evaluation and Observability |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-evaluation` |
| Current status | PROPOSED independent repository; capability exists in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Own the built-in evaluation scripts, benchmark runner and regression reports.

## Scope and responsibilities
- Evaluation scripts for agents, memory, retrieval, model comparison, token/prompt/voice/long-prompt checks; benchmark runner; JSON/Markdown reports; run telemetry models.
- Extract: benchmark runner, SKYLAR evaluation datasets and result reports.

## Requirements
Derived requirement from Parts 2–4; original evaluation requirements in `idea/part-01-vision.md` and ledger in `idea/part-06-implementation-plan.md`.

## Architecture
Module owns eval fixtures, run outputs, benchmark reports and comparison artifacts. Central keeps product UI for activity/run history/status; CI calls E08 for evaluation. Package the runner and expose small HTTP/CLI contract.

## Dependencies
Optional adapters to E02, E03, E04, E05, E06, E11 under test. Not a runtime dependency of central chat.

## Interfaces (API boundary)
`/v1/capabilities/evaluation.run`, `GET /v1/status/{task_id}`, benchmark report retrieval.

## Permissions
Fixtures are public or synthetic. Never include private chats, secrets or real user documents in eval datasets. API keys are never written to reports.

## Security boundaries
No-network offline run; deterministic fake evaluation; report schema checks; regression thresholds; no secrets in JSON/Markdown output.

## Configuration
Own `.env.example`; synthetic/small fixtures; CPU lightweight mode; JSON/Markdown output; no model download required.

## Integration approach
Central CI/adapter calls runner; central keeps run UI/status; fixtures public/synthetic only. Wave 1A candidate (A1 premise resolved; eval scripts committed and lint-clean).

## Repository naming and URL
- Repository: `skylar-module-evaluation`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository. Central scripts IMPLEMENTED and lint-clean; repository not created. E08 was listed as blocked by A1 in early planning; A1 is now resolved because the scripts are tracked and `tasks.py check` passes.

## Verification status
Central tooling verified by `test_eval_agents.py`, `test_eval_retrieval.py`, `test_token_bench.py`, `test_prompt_curve.py`; live model benchmark runs not repeated in the 2026-12-26 audit. Independent module not implemented.

## Remaining work
- Package the runner, create a small HTTP/CLI contract, publish fixtures separately from private data, create repository after approval.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
Benchmark raw data in `idea/benchmarks/`; index in `docs/research/BENCHMARK_INVENTORY.md`.

## Notes
Extraction complexity: Low–Medium. Existing code: `backend/scripts/` (`eval_agents`, `eval_memory`, `eval_retrieval`, `model_compare`, `prompt_curve`, `token_bench`, `voice_benchmark`, `long_prompt_check`, `bench`, `agent_loop_eval`), `backend/scripts/eval/`, tests; run telemetry in `skylar_agents/runs.py` and `RunRow`.
