# skylar-module-tools

An independent project in the SKYLAR ecosystem: module **E07 — Tool Execution and Permission Management**.

| Field | Value |
|---|---|
| Module ID | E07 |
| Module name | Tool Execution and Permission Management |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-tools` |
| Current status | PROPOSED independent repository; capability exists in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Own tool registry, workspace confinement, permission gate and single-use approvals.

## Scope and responsibilities
- Tool registry, built-in file/URL/command/memory tools, workspace confinement, command allow-list, risk levels, argument-bound single-use approvals, expiry, execution records and audit events.
- Extract: tool registry, risk model, permission gate, approval state machine and workspace-confined execution.

## Requirements
Derived requirement from Parts 2–4; original tool/security requirements in `idea/part-04-apps-agents-security-avatar.md` and ledger in `idea/part-06-implementation-plan.md`.

## Architecture
Module owns tool definitions, pending approvals and execution records; final audit copy goes to E09/central. Central keeps approval UI, activity view, user identity and authoritative policy configuration. Needs approval/audit ports.

## Dependencies
Required: E09 policy/audit adapter. Optional: E11 for `open_url`.

## Interfaces (API boundary)
List tools, request execution, approval decision, approval status, cancellation.

## Permissions
Never bypass risk checks. Voice-origin writes need on-screen confirmation. No raw shell; allowed program names only. Approval is bound to arguments and single use. Workspace confinement.

## Security boundaries
Path traversal and workspace escape blocked; `run_command` uses allow-list and no shell with timeout/output cap; replay/expiry blocked; audit order enforced.

## Configuration
Own `.env.example`; local allow-list and workspace; fake tool set; local approval/audit store; no access to central workspace unless explicitly configured.

## Integration approach
Central adapter behind flag; central keeps approval UI and authoritative gate/policy; wires E09 audit port; E11 via contract. Wave 2 candidate. Carry P7-B07 E09 audit/policy interface ownership gap.

## Repository naming and URL
- Repository: `skylar-module-tools`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository. Capability IMPLEMENTED in central monolith; repository not created.

## Verification status
Central capability verified by `test_builtin_tools.py`, `test_tool_registry.py`, `test_permissions.py`, `test_approvals_api.py`, `test_tasks_api.py` in the 2026-12-26 audit. Independent module not implemented.

## Remaining work
- Define approval/audit ports; extract API routes; standalone store; keep central gate adapter for other modules.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
P7-B07 E09 audit/policy interface ownership gap recorded.

## Notes
Extraction complexity: Medium–High. Existing code: `backend/packages/tools/tools/` (`registry`, `permissions`, `builtin`, `workspace`, `audit`, `types`), approval/audit routes; UI `ApprovalPanel.tsx`, `ActivityView.tsx`.
