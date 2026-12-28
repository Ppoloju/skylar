# Part 8, Part 9 and Part 10 handover

**Status:** Part 7 handover. **Part 8 has not started. Implementation remains unauthorised.**
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Read first:** [`PART_07_FINAL_REPORT.md`](../../archive/reports/part-07/PART_07_FINAL_REPORT.md), [`DECISION_AND_APPROVAL_BLOCKERS.md`](DECISION_AND_APPROVAL_BLOCKERS.md), [`IMPLEMENTATION_READINESS_MATRIX.md`](IMPLEMENTATION_READINESS_MATRIX.md), [`MODULE_READINESS_MATRIX.md`](MODULE_READINESS_MATRIX.md), [`FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md`](FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md), [`SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](../part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md).

---

## 1. Part 8 — AI Development Tool Orchestration and Governance

**Purpose:** Define how the fixed six-tool set safely coordinates on SKYLAR tasks. **Part 8 is a planning/governance stage and must not implement modules.**

### 1.1 What Part 8 must define

| Area | Required content |
|---|---|
| Fixed tool set | Roles, allowed actions, forbidden actions and quota constraints for **Freebuff, Devin, GitHub Copilot, GitHub Codespaces, Antigravity, Google Jules**. No additions/replacements without explicit user approval. Codespaces is an environment, not an autonomous coding agent. |
| Tool allocation by task type | Which tool may take docs, tests, isolated module code, research, review, or verification tasks; which tasks must stay human/central-owner only (merges, pushes, deploys, secrets, ledger updates, security gates, architecture approvals). |
| Task packet contract | Required fields: task ID, wave/stage, repo, base commit, branch/worktree, **one owner**, reviewer, allowed paths/files, forbidden paths, dependencies, acceptance tests, exact commands, evidence required, stop conditions, escalation contact, time/quota budget, rollback/cleanup. |
| Ownership and concurrency | One writer per file/branch; max sustainable concurrent tasks (solo developer + 2-core laptop); no two agents editing the same file; no duplicate implementation; check existing branches/PRs before assignment; no assumption of shared memory/tasks/branches/state between tools. |
| Branch/PR rules | Agents work on isolated branches/worktrees; no pushes/merges/deploys unless explicitly approved; PR template requires independent evidence; human-controlled merge. |
| Evidence and completion claims | Require commands, exit codes, test counts, skipped/unrun flags, timestamps, file/line evidence; use the five DevPilot evidence levels; tests after last edit; no claim `verified` without executed evidence; agent-reported claims rechecked. |
| Commit hygiene | Apply A5: `.github/workflows/no-coauthor.yml` and `backend/scripts/sync_agent_rules.py` (or approved documentation correction); no AI attribution trailers; AGENTS rule coverage for all tools. |
| Security and data handling | No secrets in prompts/logs/branches; never open `.env` or `skylar.db`; default-deny egress; public/synthetic cloud data only; redaction; no repo script execution by analysis tools; review untrusted outputs as data. |
| Decision gates | Map D1–D10 and Q1–Q17 (plus proposed Q18–Q20 if accepted) to task-packet preconditions. Pending items block dependent tasks; Part 8 cannot approve them. |
| Wave/ledger governance | Task packets reference approved wave gates and the official ledger **`idea/part-06-implementation-plan.md`**; only authorised, evidence-backed changes to statuses; no competing ledger; status update format and approver. |
| Exception path | Stop conditions, blocked/escalation protocol, scope-change approval, conflict resolution, rework/handoff, quota outage fallback, secret-exposure response, failed-test quarantine. |
| Part 9 simulation plan | Scenarios and pass/fail criteria for Part 9; dry-run task packets; expected evidence artefacts. |
| Part 10 verification mapping | How the orchestration plan will prove approval and control readiness before implementation. |
| Quotas/operations | Codespaces ~60 h/mo at 2-core (snapshot, idle stop/max 12 h); Actions minutes; Kaggle public/synthetic only; local CPU/fake fallback; one heavy workload at a time. |

### 1.2 Inputs Part 8 must use

- [`AI_TOOL_COORDINATION_WORKFLOW.md`](../part-05/AI_TOOL_COORDINATION_WORKFLOW.md), [`ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`](../part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md), [`TESTING_AND_VERIFICATION_STRATEGY.md`](../part-05/TESTING_AND_VERIFICATION_STRATEGY.md), [`SECURITY_AND_QUALITY_GATES.md`](../part-05/SECURITY_AND_QUALITY_GATES.md).
- Part 7 blocker/decision registers and resource audit.
- Existing user constraints: ₹0/month, Windows 11 laptop, i3-7100U, 16 GB RAM, no CUDA, one heavy workload.

### 1.3 Part 8 exit criteria

1. Role/allowed-action matrix for all six tools, with Codespaces correctly classified as an environment.
2. Task-packet template and ownership/concurrency rules with no unowned task type.
3. Evidence, commit-hygiene, secret-handling and escalation protocols.
4. Explicit map from D1–D10/Q1–Q17 to task preconditions; no pending item silently treated as approved.
5. Defined Part 9 simulation scenarios with pass/fail criteria and synthetic fixtures.
6. No implementation, repo creation, commit/push or decision approval performed by Part 8.

---

## 2. Part 9 — End-to-End Workflow Simulation and Validation

**Purpose:** Simulate the governance/workflow end to end **without implementing production modules or using private data/secrets**, and prove that task packets, gates, handoffs and evidence controls work. Part 9 must not authorise implementation.

### 2.1 Scenarios Part 9 must simulate

| # | Scenario | What must be proven |
|---:|---|---|
| S1 | Approval → Roadmap A A1/A9 → Wave 0 contract freeze | Only approved scope starts; pending D/Q block tasks; contract kit/schemas/fixtures freeze; no module contract coding before freeze |
| S2 | Two tools on disjoint files of one bounded task (e.g., E03 fake provider + tests) | Single owner per task/file, no duplicate work, branch/worktree isolation, no conflicting edits, independent review |
| S3 | Contract + adapter proof with fake module behind feature flag | Contract kit pass, registry version pin, 401/403 scope, flag ON/OFF regression, clean 503, audit metadata, rollback |
| S4 | M12 read-only audit on a sample repo | Read-only guard, no repo modification/Git write, evidence levels, stale-test detection, secret redaction, no script execution |
| S5 | Failure injection: module stopped/hung, timeout, cancellation, KillSwitch | Clean degraded/503, no central crash, cancellation propagation, bounded retries/timeouts |
| S6 | Security gates: auth, egress deny, path traversal/symlink, untrusted text, error envelope | All deny-paths fail closed; no secrets/paths/stack traces leak; scanner/report evidence accepted |
| S7 | SentinelMind/M15 safety boundary | Mock-only, `allowed_hosts: []`, public/synthetic only, no vault/core DB, no live network/actuators; blocked when D3/A7 not satisfied |
| S8 | D1 rejection / E11 fallback; pending decision block | Task is blocked or routed to approved fallback (Q19 proposed); no unauthorised alternative |
| S9 | Quota outage / Codespaces idle stop / 2-core contention | Work pauses or falls back to local CPU/fake; no paid service; no lost evidence; graceful handoff |
| S10 | Tool handoff, rework and conflicting PR/branch | Handoff record transfers owner explicitly; old owner stops; conflicts are blocked and resolved, not silently overwritten |
| S11 | False completion claim / skipped test | Independent check catches claim; skipped/unrun tests marked unverified; no `verified` label without evidence |
| S12 | A2/A7 remote/TLS gate (only after those tasks) | HSTS behaviour matches docs, HTTPS/phone token revocation/offline checks pass where required |
| S13 | Git/docs baseline and ledger handling | Untracked docs/uncommitted work handled per Q17/Q18; ledger unchanged until authorised update; pre-existing work preserved |
| S14 | Release/rollback dry run | Version/changelog/contract pin/registry pin/rollback documented; no agent push/merge/deploy |

### 2.2 What Part 9 must validate

- Every task packet is complete and has one owner/reviewer; no unowned task type; no duplicate task.
- Pending decisions block work; no tool proceeds on an unapproved decision.
- Evidence is sufficient and independently checked; claims match commands/exit codes/test counts.
- No shared-state assumption; handoffs are explicit; no overlapping file writes.
- Hardware/quota limits make the simulated cadence feasible; free fallback works.
- Safety boundaries (SentinelMind/DevPilot/secrets/no push) hold under adversarial prompts and tool errors.
- Part 9 does not run production module implementation, does not create real module repos, does not use secrets/private data, and does not start implementation.

### 2.3 Part 9 exit criteria

1. All scenarios pass or produce a documented blocking finding with owner and required fix.
2. Evidence artefacts exist for each scenario (task packet, logs, exit codes, review record, exception path).
3. No unapproved scope change, conflicting write, secret leakage or false verified claim in any simulation.
4. Updated handover to Part 10 lists simulation results, unresolved blockers and exact authorisation preconditions.

---

## 3. Part 10 — Final Master Plan and Implementation Authorisation

**Purpose:** Assemble the final master plan, verify every precondition, and obtain **explicit user authorisation** for a named, bounded scope. Part 10 must not auto-start implementation.

### 3.1 What Part 10 must verify

| Verification area | Requirement |
|---|---|
| Decisions | D1–D10 explicitly approved or explicitly deferred with consequences; Q1–Q17 answered/formally deferred; proposed Q18–Q20 either incorporated by user or left out; **no silent approval** |
| Source authority | ADR-019–026 status aligned with D register; `idea/README.md`/status docs corrected or formally acknowledged; blueprint re-baseline question Q20 decided; no competing ledger |
| Roadmap A | A1/A9 passed for any code-touching scope; A2/A7 before E09/remote/SentinelMind; A8 before E10/Wave 2; A5 before multi-tool delegation; A6 closure or explicit deferral |
| Contract/Wave 0 | Contract v1 frozen with schemas/fixtures/kit and reference implementation pass; scoped token/registry/ModuleClient design; templates/naming/ports approved |
| Baseline | Working tree/commit state deliberate; pre-existing user work preserved; `tasks.py check` exit 0; security/E2E/clean-check evidence current; ledger diff reviewed |
| Part 8 orchestration | Tool role matrix, task packets, ownership, evidence, commit hygiene, escalation approved |
| Part 9 simulation | Scenarios pass or blocking findings resolved/accepted by user; evidence recorded |
| First slice | Exact repos/modules/scope, dependencies, acceptance criteria, owner/reviewer, rollback, stop conditions, time/quota budget; no SentinelMind runtime, no DevPilot writes |
| Security/safety | No secrets in cloud/tools; mock-only SentinelMind; read-only DevPilot; all deny-path gates; no paid dependency |
| Capacity/budget | User accepts weekly pace and realistic 19–30+ month range/burnout risk; ₹0 fallback; no guaranteed date |
| Authorisation wording | Explicit user statement naming scope, start conditions, limits and stop conditions; recorded date; implementation starts only after it |

### 3.2 Authorisation package

Part 10 should produce a short authorisation record referencing:

- exact approved scope and repos/modules (likely S0/S1 from [`FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md`](FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md));
- approved decisions/questions and ADR alignment;
- contract/version, baseline commit, gate evidence;
- task-packet/owner/reviewer assignments from Part 8;
- simulation evidence from Part 9;
- mandatory stop/escalation conditions;
- ledger update rule (only `idea/part-06-implementation-plan.md`, only authorised status changes);
- expiry/review point.

### 3.3 Part 10 exit criteria

1. User has explicitly approved the bounded implementation scope or declined it.
2. All mandatory gates are met or the user has explicitly accepted named residual risk with consequences.
3. No pending decision is treated as approved.
4. No implementation, repo creation or ledger status change occurs before the authorisation record exists.
5. The next action is user-directed; Part 10 does not automatically start coding.

---

## 4. Current gate status and what may proceed

| Stage | Allowed now? | Condition |
|---|---|---|
| Part 8 planning/governance | On user instruction | No implementation; use Part 7 inputs |
| Part 9 simulation | After Part 8 spec + user instruction | Synthetic/dry-run only; no production modules/secrets |
| Part 10 authorisation review | After Parts 8–9 and user decisions | Must not auto-authorise |
| Roadmap A fixes / Wave 0 / module implementation | **No** | Requires explicit decisions, Part 10 authorisation and gate evidence |

**Part 7 does not start Part 8 automatically.** The user must review this package and give the next instruction.

## 5. Open items specifically for Part 8/9/10

- Choose which tools may receive which task classes and whether agents may create local branches/commits (no push/merge without approval).
- Define how task packets and evidence are stored when parts of `docs/` remain untracked (Q17/Q18).
- Define A5 no-coauthor automation and rule-sync content.
- Decide Q9 first slice (recommended E03 + adapter proof vs M12-first).
- Decide how the official ledger is updated after authorised work.
- Decide whether Q18–Q20 enter the official register.
- Re-verify free-tier quotas and hardware at authorisation time.
