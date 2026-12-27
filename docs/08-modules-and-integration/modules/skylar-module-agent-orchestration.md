# skylar-module-agent-orchestration

An independent project in the SKYLAR ecosystem: module **E02 — AI Agent Orchestration and Routing**.

| Field | Value |
|---|---|
| Module ID | E02 |
| Module name | AI Agent Orchestration and Routing |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-agent-orchestration` |
| Current status | PROPOSED independent repository; capability exists in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Own the agent registry, tool loop, task board, coordinator routing, run budgets and checkpoints.

## Scope and responsibilities
- Agent specs/skills, single-agent tool loop, rule-first coordinator, task checkout locks, delegation depth, run budgets/telemetry, taint checks, idempotent resume.
- Extract: agent registry, loop, coordinator, task board rules, run records, skills loader and budgets.

## Requirements
Derived requirement from Parts 2–4; original agent/automation requirements live in `idea/part-04-apps-agents-security-avatar.md` and the ledger in `idea/part-06-implementation-plan.md`.

## Architecture
Module owns agent execution domain logic; central keeps AgentBoard UI, final authentication, module process lifecycle, central policy and audit sink. Needs explicit store port and tool-gate port before extraction.

## Dependencies
Required: E03, E07. Optional: E04, E01, E09, E08.

## Interfaces (API boundary)
`/v1/capabilities/agent.run`, `/v1/capabilities/coordinator.handle`; task lookup/finish, run status, run cancellation.

## Permissions
The agent loop must never bypass the E07 tool permission gate. Origin (typed vs voice) and lethal-trio taint checks stay enforced. No direct vault access.

## Security boundaries
Application-level policy and workspace checks (not an OS sandbox); taint rule blocks outbound tools after private data and untrusted content combine; approval wait and denial are recorded.

## Configuration
Own `.env.example`; local SQLite or in-memory task/run store; fake LLM and fake tools; sample agent and skills; CPU demo.

## Integration approach
Central `E02Adapter` behind flag; central keeps coordinator/agent/task/run routes and routes tool calls through E07. Wave 2 candidate.

## Repository naming and URL
- Repository: `skylar-module-agent-orchestration`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository. Capability IMPLEMENTED in central `skylar_agents` package and API; repository not created.

## Verification status
Central capability verified by agent backend tests and `AgentBoard.test.tsx` in the 2026-12-26 audit. Independent module not implemented.

## Remaining work
- Define store port and tool-gate port; move API routes; add standalone fake runtime; keep central coordinator adapter.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
Existing evidence: `test_agent_spec.py`, `test_agent_registry.py`, `test_skill_permissions.py`, `test_lethal_trio.py`, `test_quoted_tool_output.py`, `test_kill_switch.py`.

## Notes
Extraction complexity: Medium–High. Existing packages: `backend/packages/agents/skylar_agents/` (`loop`, `coordinator`, `registry`, `runner`, `tasks`, `skills`, `spec`, `budgets`, `runs`, `taint`), `backend/agents/*/AGENTS.md`, `backend/skills/`; API task/run/coordinator routes; UI `AgentBoard.tsx`.
