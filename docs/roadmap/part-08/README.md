# SKYLAR Master Development — Part 8: AI Development Tool Orchestration and Governance

**Status:** Complete Part 8 planning and governance package with findings. **Part 8 did not implement anything, approve any decision, create any repository or change any ledger.** Part 9 has not started.
**Date:** 2026-12-17
**Baseline verified:** `main` @ `72edc70fe1cf815c2bad915df0bb34fffb1ea114` (short `72edc70`)
**Fixed tool set:** Freebuff, Devin, GitHub Copilot, GitHub Codespaces, Antigravity, Google Jules
**Authority policy:** [`SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](../part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md)
**Only implementation ledger:** [`idea/part-06-implementation-plan.md`](../../01-idea-and-vision/idea/part-06-implementation-plan.md) (unchanged)
**Final report:** [`PART_08_FINAL_REPORT.md`](../../archive/reports/part-08/PART_08_FINAL_REPORT.md)

---

## 1. Purpose

Part 8 designs how the six fixed AI development tools work on SKYLAR as one governed team. The core requirement is tool independence:

> Regardless of which authorised AI development tool is used, every agent works from the same authoritative project information, understands the current implementation state, respects task ownership and continues unfinished work without losing context.

The user can switch agents at any point, including when an agent reaches a usage limit or becomes unavailable. The same task ID, requirements, acceptance criteria, branch, evidence and unfinished work must survive the switch. Task ownership transfers explicitly before the receiving agent writes files.

Part 8 is a research, architecture, specification and governance stage. It is **not** an implementation phase.

---

## 2. Package index

| # | Document | Purpose |
|---:|---|---|
| 1 | [README.md](README.md) | This overview, index and status |
| 2 | [AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md](AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md) | Six-tool capability research, role, access, quota and permission comparison |
| 3 | [ORCHESTRATION_ARCHITECTURE.md](ORCHESTRATION_ARCHITECTURE.md) | Architecture, components, boundaries, workflows and the Freebuff→Devin continuity model |
| 4 | [SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md](SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md) | Canonical sources, machine-readable coordination state, conflict handling and Git visibility |
| 5 | [TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md](TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md) | Task packet schema, lifecycle, assignment rules, single ownership and review |
| 6 | [CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md) | Handoff packet, checkpoints, verification, ownership transfer and uncommitted-work preservation |
| 7 | [REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md](REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) | Central `skylar` plus all 28 proposed module repository names and descriptions |
| 8 | [GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md](GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md) | Uniform concise commits, truthful authorship and absolute no-coauthor enforcement design |
| 9 | [SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md](SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md) | Least privilege, secrets, local/cloud boundaries, SentinelMind and DevPilot preservation |
| 10 | [QUOTA_AND_RESOURCE_FALLBACK_STRATEGY.md](QUOTA_AND_RESOURCE_FALLBACK_STRATEGY.md) | Date-stamped quotas, same-day agent switching, CPU-first work and ₹0/month rules |
| 11 | [DEVPILOT_ORCHESTRATION_AND_VERIFICATION.md](DEVPILOT_ORCHESTRATION_AND_VERIFICATION.md) | Read-only DevPilot responsibilities, five evidence levels and interim manual verification |
| 12 | [FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md](FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md) | Stop conditions, escalation, recovery and rollback for 15 failure scenarios |
| 13 | [PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md](PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md) | 36 required plus 8 Part 7-derived simulation scenarios with pass/fail criteria |
| 14 | [PART_10_FINAL_VERIFICATION_MAPPING.md](PART_10_FINAL_VERIFICATION_MAPPING.md) | Requirements and evidence Part 10 must verify before user authorisation |
| 15 | [PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md](PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md) | Traceability to Part 7 findings, D1–D10, Q1–Q17, proposed Q18–Q20, ADRs and standards |
| 16 | [PART_08_CHANGE_REGISTER.md](PART_08_CHANGE_REGISTER.md) | Files created/updated, preservation and validation evidence |
| — | [PART_08_FINAL_REPORT.md](../../archive/reports/part-08/PART_08_FINAL_REPORT.md) | Canonical Part 8 final report |

---

## 3. Required inputs used

- All Part 7 handover files: [`PART_07_FINAL_REPORT.md`](../../archive/reports/part-07/PART_07_FINAL_REPORT.md), [`PART_08_09_10_HANDOVER.md`](../part-07/PART_08_09_10_HANDOVER.md), [`IMPLEMENTATION_READINESS_MATRIX.md`](../part-07/IMPLEMENTATION_READINESS_MATRIX.md), [`MODULE_READINESS_MATRIX.md`](../part-07/MODULE_READINESS_MATRIX.md), [`DECISION_AND_APPROVAL_BLOCKERS.md`](../part-07/DECISION_AND_APPROVAL_BLOCKERS.md), [`CRITICAL_PATH_AND_PRECONDITIONS.md`](../part-07/CRITICAL_PATH_AND_PRECONDITIONS.md), [`SECURITY_AND_QUALITY_READINESS_AUDIT.md`](../part-07/SECURITY_AND_QUALITY_READINESS_AUDIT.md), [`RESOURCE_AND_OPERATIONAL_READINESS.md`](../part-07/RESOURCE_AND_OPERATIONAL_READINESS.md), [`FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md`](../part-07/FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md), [`PART_07_CHANGE_REGISTER.md`](../part-07/PART_07_CHANGE_REGISTER.md), [`README.md`](../part-07/README.md).
- Canonical sources: [`docs/SKYLAR_MASTER_BLUEPRINT.md`](../../SKYLAR_MASTER_BLUEPRINT.md), [`docs/architecture/`](../../architecture/README.md), [`docs/research/`](../../research/README.md), [`docs/roadmap/part-04/`](../part-04/README.md), [`docs/roadmap/part-05/`](../part-05/README.md), [`docs/roadmap/part-06/`](../part-06/README.md), [`idea/README.md`](../../01-idea-and-vision/idea/README.md), [`CONTRIBUTING.md`](../../../CONTRIBUTING.md).
- Existing coordination documents: [`AI_TOOL_COORDINATION_WORKFLOW.md`](../part-05/AI_TOOL_COORDINATION_WORKFLOW.md), [`AI_DEVELOPMENT_TOOL_ALLOCATION.md`](../part-04/AI_DEVELOPMENT_TOOL_ALLOCATION.md), [`MODULE_DEVELOPMENT_LIFECYCLE.md`](../part-05/MODULE_DEVELOPMENT_LIFECYCLE.md), [`PULL_REQUEST_AND_RELEASE_WORKFLOW.md`](../part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md), [`DOCUMENTATION_GOVERNANCE.md`](../part-05/DOCUMENTATION_GOVERNANCE.md), [`DEVPILOT_REQUIREMENTS.md`](../../research/devpilot/DEVPILOT_REQUIREMENTS.md).
- Live repository checks: branch/commit, working tree, `.github/workflows/` (only `ci.yml`), missing `backend/scripts/sync_agent_rules.py`, absent `backend/contracts`, `backend/config/modules.yaml`, `docs/architecture/repositories/`.
- Six-tool primary-source research performed **2026-12-17** from official vendor documentation and changelogs. No tool was installed, configured or exercised in Part 8.

---

## 4. What Part 8 designed

1. **Six-tool capability and permission model** with Codespaces classified as a cloud environment, not an autonomous agent. Every tool has a defined role, allowed actions, prohibited actions, default permission cap, selection rule and user override.
2. **Tool-independent coordination architecture**: canonical repositories plus a version-controlled coordination state (task packets, ownership locks, checkpoints, handoff records, evidence manifests, repository and tool registries) stored in Git. No agent memory, provider memory or shared workspace is required.
3. **Task packets and lifecycle**: one unique task ID, one implementation owner, separate reviewer, explicit file scope, prohibited actions, approvals, tests, evidence, stop conditions, quota budget, rollback and completion report.
4. **Cross-agent handoff and recovery**: documented handoff packet schema (machine-readable plus human summary), checkpoint schema, ownership state machine, receiving-agent verification before writing, and safe preservation of uncommitted work without assuming a shared filesystem.
5. **Repository naming and description registry**: central `skylar` plus all 28 proposed module repositories (`E01–E11`, `M01–M17`), unique names, accurate proposed-scope descriptions, E11's pending D1 alternative, SentinelMind inside M14, DevPilot read-only inside M12, and the incremental repository creation workflow.
6. **Uniform commit convention and absolute no-coauthor policy**: `type(scope): short description`, truthful identity rules, tool-default attribution controls, CI/PR/hook compliance checks, violation blocking, module template inclusion and A5 implementation acceptance criteria.
7. **Security and privacy governance**: least privilege by tool and environment, secrets and private data prohibitions, local-only versus cloud-safe task classes, SentinelMind mock-only and `allowed_hosts: []`, DevPilot read-only.
8. **Quota-aware ₹0 continuity**: date-stamped quota records, same-day fallback ladder, tool unavailability handling (including Jules), CPU-first execution and one-heavy-workload rule.
9. **DevPilot orchestration and verification**: read-only, inside M12, five evidence levels, minimum evidence per level, no self-approval, no write access without D4.
10. **Failure, escalation and rollback governance** for 15 failure classes.
11. **Part 9 simulation plan**: 36 required scenarios plus 8 Part 7-derived scenarios with actors, steps, evidence and measurable pass/fail criteria.
12. **Part 10 verification mapping** and full decision/requirement traceability.

---

## 5. Findings that require user attention

Part 8 records these without approving or resolving them:

| ID | Severity | Finding |
|---|---|---|
| P8-F01 | HIGH | **Google Jules is unavailable.** Official Jules changelog `2026-10-29` states Jules winds down on 2026-12-31 and became read-only on 2026-11-11. On 2026-12-17 it cannot run new tasks. The fixed six-tool list is preserved; no replacement tool is added. Any workflow involving Jules is unavailable until the user decides how to handle this. |
| P8-F02 | HIGH | **Coordination state is not visible across tools/environments yet.** `docs/` is untracked and pre-existing uncommitted work sits only in this working tree (P7-B10). Handoff to a cloud or isolated agent needs committed state or a user-mediated bundle. Q17/Q18 remain open. |
| P8-F03 | HIGH | **Hosted agents add AI attribution by default.** Official documentation confirms GitHub Copilot cloud agent commits are authored by Copilot with the human marked as co-author; Copilot CLI adds `Co-authored-by: Copilot` by default; Devin adds `Generated with Devin` / `Co-Authored-By: Devin` by default unless `attribution: false`. These defaults conflict with the absolute no-coauthor policy. The design requires explicit configuration, preflight verification, blocking CI and restricted use of non-compliant commit paths. |
| P8-F04 | MEDIUM | **Module title drift in Part 7.** The Part 7 report and module readiness matrix use different module titles (for example "E07 Agent Orchestration", "M14 Companion / SentinelMind", "M16 Robotics & Edge") from the canonical Part 2/3/4/6 catalogs and blueprint (for example E07 Tool Execution and Permission Management, M14 Security Compliance, M16 Video Intelligence). Part 8 uses the canonical module IDs, names and repository names, preserves the Part 7 findings by ID, and records the drift for correction. |
| P8-F05 | MEDIUM | **A5 no-coauthor enforcement files are missing.** `.github/workflows/no-coauthor.yml` and `backend/scripts/sync_agent_rules.py` do not exist; only `.github/workflows/ci.yml` exists. The policy is designed but not enforced automatically until A5 is implemented under Q16. |
| P8-F06 | MEDIUM | **Quota and plan facts are point-in-time and partly unpublished.** Freebuff free hours depend on region; Copilot Free/Student AI-credit amounts are not published; Devin cloud-agent access by plan boundary is implied not stated; Antigravity free weekly quota has no published number and its Windows sandbox needs Windows 11 24H2 + the August 2026 update. Quotas must be re-verified before delegation and never treated as permanent. |
| P8-F07 | MEDIUM | **Training/data defaults differ by tool.** Copilot Free/Pro/Pro+/Max may use interactions for training unless opted out (from 2026-04-24; Student status unknown); Antigravity personal-account interactions are used for improvement with a telemetry opt-out; Freebuff Cloud sends viewed code to model providers. Privacy settings are preflight checks, not assumptions. |
| P8-F08 | MEDIUM | **Part 6/Part 7 governance issues remain open:** D1–D10 pending, Q1–Q17 open, proposed Q18–Q20 outside the register, ADR-019–026 status conflict, Contract v1 draft, red `tasks.py check`, untracked `docs/`. Part 8 maps them to orchestration gates without resolving them. |

See [`PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md](PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md) for the full mapping.

---

## 6. Verdict and limits

**Part 8 verdict:** `COMPLETE_WITH_FINDINGS`.

The orchestration architecture, tool governance, task packets, cross-agent continuity, repository registry, commit policy and no-coauthor enforcement **design** are sufficiently specified for Part 9 to simulate. The findings above must be carried into Part 9 and Part 10. Part 8 does **not** prove that any tool has been integrated, that any handoff has occurred or that any enforcement check is running.

**Part 8 did not:**
- modify application source, tests, dependencies, configuration or migrations;
- create scripts, hooks, workflows or executable automation;
- implement `no-coauthor.yml` or `sync_agent_rules.py`;
- create or initialise any GitHub repository;
- edit `idea/`, the implementation ledger, ADRs or the decision/question register;
- approve D1–D10, answer Q1–Q17 or promote proposed Q18–Q20;
- commit, push, merge, deploy, delete or reorganise existing documents;
- run the Part 9 simulations or start Part 9.

The next stage is user review of this package. Part 9 begins only on explicit user instruction.
