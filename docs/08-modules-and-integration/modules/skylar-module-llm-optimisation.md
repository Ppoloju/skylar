# skylar-module-llm-optimisation

An independent project in the SKYLAR ecosystem: module **M01 — Hardware-Aware AI Model Optimisation and Token Economy**.

| Field | Value |
|---|---|
| Module ID | M01 |
| Module name | Hardware-Aware AI Model Optimisation and Token Economy |
| Series | M-series (specialised intelligence and engineering module) |
| Proposed/actual repository | `skylar-module-llm-optimisation` |
| Current status | PROPOSED independent repository; not implemented |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Specialised module catalog (M01–M17)](../../architecture/SPECIALISED_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/SPECIALISED_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Reduce model cost, memory and token use on constrained hardware.

## Scope and responsibilities
Quantisation and model-format experiments; CPU/GPU-aware model selection; memory and inference profiling; tokenisation efficiency; prompt/context compression; input/output token cost analysis; resource- and cost-constrained routing recommendations; benchmark experiments.

## Requirements
Derived requirement from Parts 2–4 (proposed scope). Original specification scope: `idea/part-05-repository-and-setup.md` and the implementation ledger `idea/part-06-implementation-plan.md`.

## Architecture
- Technology: Python; ONNX Runtime/llama.cpp adapters optional; CPU baseline; benchmark reports in JSON/Markdown.
- Standalone execution: CLI plus local API; synthetic prompts and a tiny local model or recorded measurements; demo mode uses static benchmark fixtures.
- Hardware class: Moderate CPU; optional GPU; cloud GPU recommended for large-model quantisation experiments.
- Complexity: Medium–High
- 

## Dependencies
Required: E03 model runtime adapter. Optional: E08 evaluation runner, M11 benchmark datasets. Cloud GPU optional.

## Interfaces (API boundary)
`optimise.recommend`, `benchmark.run`, `token.analyse`, `compress.context`.

## Permissions
Declares tools, risk levels, allowed hosts (default none), ports and heavy/light flag in `module.yaml`; central enforces declared permissions. Anything that changes state is mock-only until a human approves each action.

## Security boundaries
Production model routing (E03); public benchmark datasets (M11); mandatory cloud/GPU. Recommendations only, never routes production traffic.

## Configuration
Own `.env.example` with names and safe defaults only; no secrets in Git; data under `${SKYLAR_HOME}/modules/<name>`.

## Integration approach
Central thin adapter + registry pin + scoped token + feature flag (default off) through Contract v1 when approved; no direct database or vault access; no duplicate ownership. Wave 3 candidate (planning estimate).

## Repository naming and URL
- Repository: `skylar-module-llm-optimisation`
- GitHub: not created (proposed)
- Local clone: none

## Implementation status
**PROPOSED** — no repository, code or verification exists. All capabilities below are planned scope, not delivered functionality.

## Verification status
Not implemented; not verified. Listed planned tests are acceptance targets for future work.

## Remaining work
All module work remains: create repository only after explicit owner approval, implement capabilities, add tests, run Stage C standalone verification, then integrate through a central adapter behind a default-off flag.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
No code or repository exists. Catalog and research profiles are the only evidence.

## Notes
Wave: Wave 3. Research basis: Branch F — `docs/research/llm-optimisation/README.md`.
