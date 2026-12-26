# Task packet and lifecycle specification

**Status:** Part 8 proposed specification. **No task packet, schema file, workflow or automation was created.** Task packets are design artefacts for Part 9 simulation and later authorised work only.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Related:** [`SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md`](SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md), [`CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md`](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md), [`DEVPILOT_ORCHESTRATION_AND_VERIFICATION.md`](DEVPILOT_ORCHESTRATION_AND_VERIFICATION.md)

---

## 1. Purpose and rules

Every unit of delegated work is a **task packet**: a complete, version-controlled, machine-readable record that a tool can read without relying on any conversation history.

Core rules:

1. One task = one unique ID = one implementation owner at a time.
2. No task is assigned until the packet is complete and its authorisation/dependency gates are satisfied or explicitly marked `BLOCKED`.
3. The implementation owner works only inside the exact permitted file scope.
4. A reviewer is independent of the implementer and never becomes a second implementation owner.
5. A task packet never approves a pending decision, changes an implementation ledger entry or widens its own permissions.
6. Task status is work management, **not** implementation status. Only the official ledger records implementation-plan completion.

---

## 2. Task ID format

`TP-<WAVE_OR_TRACK>-<MODULE|CENTRAL>-<NN>`

- `WAVE_OR_TRACK`: `W0`, `W1A`, `W1B`, `W2`, `W3`, `W4`, `RA` (Roadmap A), `DOC` (documentation/planning), `SIM` (Part 9 simulation).
- `MODULE|CENTRAL`: `CENTRAL`, `E01`–`E11`, `M01`–`M17`.
- `NN`: two-to-three digit sequence unique within the wave/module.
- Examples: `TP-W1A-E03-01`, `TP-W0-CENTRAL-01`, `TP-RA-CENTRAL-01`, `TP-SIM-SIM-01` is not allowed (use `TP-SIM-CENTRAL-01` for simulation coordination).
- IDs are never reused after cancellation. A replacement task gets a new ID and links the old one.

---

## 3. Task packet required fields

A task packet record (JSON, schema version `"1"`) contains at least these fields. The final JSON Schema will be written in a later authorised stage; Part 8 defines the content contract.

| Field | Type / format | Required | Content and rules |
|---|---|---|---|
| `schema_version` | string | Yes | `"1"` |
| `task_id` | string | Yes | Unique ID per §2 |
| `title` | string | Yes | Short plain title |
| `project` | string | Yes | `SKYLAR` |
| `module_id` | string | Yes | `CENTRAL`, `E01`–`E11` or `M01`–`M17` |
| `wave_or_stage` | string | Yes | `W0`, `W1A`, `W1B`, `W2`, `W3`, `W4`, `RA`, `DOC` or `SIM`; lifecycle stage if relevant |
| `objective` | string | Yes | One clear outcome statement |
| `requirements` | array of objects | Yes | Source references (`idea/` section, ADR/D/Q ID, standard path) plus concise requirement text; no invented scope |
| `acceptance_criteria` | array of objects | Yes | Each item has `id`, measurable `criterion`, `check_method` (exact command/test/manual inspection) and `evidence_type`; vague aspirations are rejected |
| `assigned_agent` | enum | Yes | Exactly one of `Freebuff`, `Devin`, `GitHub Copilot`, `Antigravity`, `Google Jules`; **Codespaces is not a valid agent value** |
| `implementation_owner` | object | Yes | Exactly one owner: tool for coding agents plus session/workspace identifier; never two owners; owner is the only writer |
| `reviewer` | object | Yes | Independent human or different fixed tool; must not equal the implementation owner or its session |
| `repository` | string | Yes | Exact canonical repository name from the registry (`skylar` or `skylar-module-<name>`), or an explicit `pending-creation` marker with its gate |
| `base_commit` | string | Yes | Full 40-character SHA the work starts from; for a not-yet-created repo: `none` plus repository-creation gate |
| `branch` | string | Yes | Task branch name from the base; exact name recorded here |
| `worktree_environment` | object | Yes | `environment` (`local`, `worktree`, `cloud-agent`, `codespaces`), path/URL where applicable, OS, tool versions; Codespaces may appear here only |
| `time_quota_budget` | object | Yes | Expected session/time box, quota limits known at assignment, heavy-workload flag; one heavy workload at a time |
| `permitted_file_scope` | object | Yes | Explicit allow-list of files/paths/globs the owner may create or modify; must be narrow and non-overlapping with any other active task |
| `prohibited_paths` | array | Yes | Always includes `idea/`, `reference/`, `backend/.env`, `backend/data/skylar.db`, vault/secrets, other repositories unless explicitly in scope |
| `prohibited_actions` | array | Yes | At minimum: push/merge/deploy/release/publish without explicit user authorisation, edit ledger/ADR/decision register/AGENTS/security policy, access secrets or private user data, destructive Git commands, create repositories, add AI attribution trailers |
| `dependencies` | array of objects | Yes | Required/optional tasks, modules, waves, contracts and gates with current status; unresolved required dependency means `BLOCKED` |
| `required_approvals` | array of objects | Yes | Relevant D1–D10, Q1–Q17, ADR/source alignment and explicit user authorisation references with status; no pending item is treated as approved |
| `security_privacy_restrictions` | object | Yes | Data class (`public`/`synthetic`/`repo-code`/`private`), cloud permission, secret rule, local-only flags, SentinelMind/DevPilot restrictions if relevant |
| `identity_mode` | enum | Yes | Git identity policy mode for any authorised commit (`human`, `platform_agent`, `local_agent_authorised_user_identity`, `local_agent_declared_identity`); see [`GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md`](GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md) |
| `test_requirements` | array of objects | Yes | Exact commands, working directory, offline/network rules, test counts/exit code expectations; tests must run after the last edit |
| `evidence_requirements` | array | Yes | Commands, exit codes, test counts, skipped/unrun flags, timestamps, commit/diff references, file/line evidence, evidence classification per item |
| `stop_conditions` | array | Yes | At minimum: critical pre-work check fails, pending decision needed, scope/ownership conflict, out-of-scope change needed, test/evidence inconsistency, secret exposure, tool unavailable/quota end, stale checkpoint |
| `escalation_path` | object | Yes | Contact/owner for blockers, conflicts, security and decisions (user/coordinator, security reviewer, reviewer); no silent workaround |
| `rollback_or_recovery_plan` | string + array | Yes | How to stop safely, preserve changes, revert via branch/feature flag, restore state; never destructive to user work |
| `completion_report` | object | Yes | Required report location (`docs/coordination/evidence/<task_id>/manifest.json` proposed), fields, and reviewer verification |
| `handoff_requirement` | string | Yes | When a handoff packet is mandatory (quota, session end, tool unavailable, crash recovery, voluntary switch) |
| `authorisation` | object | Yes | User authorisation record reference/date and scope; if absent the task is `DRAFT`/`BLOCKED` |
| `status` | enum | Yes | Current lifecycle state; stored with append-only history |
| `history` | array of objects | Yes | Append-only events: `at`, `actor`, `from`, `to`, `reason`, record reference |
| `created_at` / `updated_at` | ISO-8601 UTC | Yes | Timestamps |
| `notes` | string | No | Human note; never used for mandatory fields |

### 3.1 Required-field completion rules

- A packet is **incomplete** if any required field is missing, empty, ambiguous or conflicts with a canonical source. An incomplete packet is not assigned.
- `acceptance_criteria`, `test_requirements` and `evidence_requirements` must align: every acceptance criterion must name how it is checked and what evidence proves it.
- The permitted scope must state both allowed paths and prohibited paths.
- The packet must list dependency/approval status from the canonical register; an agent cannot change it to "approved".
- `implementation_owner` and `reviewer` are distinct.

### 3.2 Illustrative packet example (synthetic; NOT authorised)

```json
{
  "schema_version": "1",
  "task_id": "TP-SIM-E03-01",
  "title": "Simulation example — synthetic fake-provider test task",
  "project": "SKYLAR",
  "module_id": "E03",
  "wave_or_stage": "SIM",
  "objective": "Demonstrate a complete task packet in a synthetic repository.",
  "requirements": [
    {"source": "docs/roadmap/part-08/PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md", "text": "Synthetic simulation only"}
  ],
  "acceptance_criteria": [
    {"id": "AC-1", "criterion": "Fake provider returns the fixed synthetic response", "check_method": "pytest -q tests/test_fake.py", "evidence_type": "test exit 0 and output"}
  ],
  "assigned_agent": "Freebuff",
  "implementation_owner": {"tool": "Freebuff", "session": "example-session", "human_coordinator": "user"},
  "reviewer": {"type": "human", "id": "user"},
  "repository": "synthetic-demo-repo",
  "base_commit": "0000000000000000000000000000000000000000",
  "branch": "feat/tp-sim-e03-01-demo",
  "worktree_environment": {"environment": "worktree", "os": "Windows 11", "python": "3.12"},
  "time_quota_budget": {"sessions": 1, "heavy": false},
  "permitted_file_scope": {"paths": ["tests/test_fake.py"], "globs": []},
  "prohibited_paths": ["idea/", "reference/", "backend/.env", "backend/data/skylar.db"],
  "prohibited_actions": ["push", "merge", "deploy", "edit ledger", "access secrets", "add AI attribution trailers"],
  "dependencies": [{"item": "synthetic baseline", "status": "simulated"}],
  "required_approvals": [{"item": "simulation only", "status": "no production approval"}],
  "security_privacy_restrictions": {"data_class": "synthetic", "cloud_allowed": false, "secrets": "none"},
  "identity_mode": "local_agent_declared_identity",
  "test_requirements": [{"command": "pytest -q tests/test_fake.py", "cwd": "synthetic repo", "after_last_edit": true}],
  "evidence_requirements": ["command, exit code, timestamp, commit"],
  "stop_conditions": ["scope change", "missing dependency", "test failure", "secret exposure"],
  "escalation_path": {"coordinator": "user", "reviewer": "user"},
  "rollback_or_recovery_plan": "Leave files untouched; do not commit; restore the synthetic baseline copy.",
  "completion_report": {"path": "docs/coordination/evidence/TP-SIM-E03-01/manifest.json"},
  "handoff_requirement": "Create handoff packet on quota end or session end.",
  "authorisation": {"recorded": false, "reference": "synthetic simulation only"},
  "status": "DRAFT",
  "history": [{"at": "2026-12-17T00:00:00Z", "actor": "example", "from": null, "to": "DRAFT", "reason": "illustrative"}],
  "created_at": "2026-12-17T00:00:00Z",
  "updated_at": "2026-12-17T00:00:00Z"
}
```

---

## 4. Lifecycle states and transitions

```mermaid
stateDiagram-v2
  [*] --> DRAFT
  DRAFT --> ASSIGNED: packet complete + gates OK + user assign
  ASSIGNED --> IN_PROGRESS: pre-work checks pass
  IN_PROGRESS --> CHECKPOINTED: owner records checkpoint
  CHECKPOINTED --> IN_PROGRESS: same owner resumes after re-check
  IN_PROGRESS --> HANDOFF_PENDING: handoff packet issued; owner stops
  CHECKPOINTED --> HANDOFF_PENDING: handoff packet issued
  HANDOFF_PENDING --> HANDOFF_VERIFICATION: receiver starts read-only verification
  HANDOFF_VERIFICATION --> READY_TO_RESUME: verification passed + ownership transfer recorded
  HANDOFF_VERIFICATION --> HANDOFF_PENDING: discrepancy returned to coordinator
  HANDOFF_VERIFICATION --> BLOCKED: conflict/secret/unsafe state
  READY_TO_RESUME --> IN_PROGRESS: new owner accepts and starts work
  IN_PROGRESS --> REVIEW_REQUIRED: completion report + evidence submitted
  CHECKPOINTED --> REVIEW_REQUIRED: completion report submitted
  REVIEW_REQUIRED --> COMPLETED: independent reviewer verifies
  REVIEW_REQUIRED --> IN_PROGRESS: rework by same owner
  REVIEW_REQUIRED --> HANDOFF_PENDING: new owner needed for rework
  ASSIGNED --> BLOCKED: pre-work check fails
  IN_PROGRESS --> BLOCKED: stop condition triggered
  CHECKPOINTED --> BLOCKED: stop condition triggered
  HANDOFF_PENDING --> BLOCKED: handoff cannot complete
  READY_TO_RESUME --> BLOCKED: issue found before writing
  REVIEW_REQUIRED --> BLOCKED: unresolved defect/decision
  BLOCKED --> ASSIGNED: blocker resolved by user/coordinator
  DRAFT --> CANCELLED: user cancels
  ASSIGNED --> CANCELLED: user cancels
  IN_PROGRESS --> CANCELLED: user cancels; work preserved
  CHECKPOINTED --> CANCELLED: user cancels; work preserved
  HANDOFF_PENDING --> CANCELLED: user cancels; work preserved
  BLOCKED --> CANCELLED: user cancels; work preserved
  COMPLETED --> [*]
  CANCELLED --> [*]
```

| State | Who may write project files | Allowed actions | Required records |
|---|---|---|---|
| `DRAFT` | No one | Coordinator/user completes packet; no agent writes | Packet draft, missing-item list |
| `ASSIGNED` | No one | Owner performs read-only pre-work checks | Packet complete; approvals/deps recorded; assignment history |
| `IN_PROGRESS` | Recorded implementation owner only | Edit permitted files; run tests; record checkpoints; do not push/merge/deploy unless separately authorised | Checkpoints, commands/evidence, history |
| `CHECKPOINTED` | No one until resumed | Owner may resume after re-checking ownership/state | Checkpoint record |
| `HANDOFF_PENDING` | No one | Outgoing owner prepares handoff packet; coordinator confirms | Handoff packet, reason, timestamp |
| `HANDOFF_VERIFICATION` | No one (receiver read-only) | Receiver inspects repo/changes/evidence, re-runs tests, records discrepancies | Verification record |
| `READY_TO_RESUME` | New owner after transition to `IN_PROGRESS` | Verify ownership record; then transition to `IN_PROGRESS` before writing | Handoff verification pass + ownership transfer record |
| `REVIEW_REQUIRED` | No one | Independent reviewer inspects, re-runs checks, records pass/fail | Completion report + evidence manifest + review record |
| `COMPLETED` | No one | Close task; ledger rule applies only through authorised process | Verified review record, evidence, closure note |
| `BLOCKED` | No one | Record blocker; wait for user/coordinator resolution | Blocker description, owner/next action, escalation |
| `CANCELLED` | No one | Preserve all work; close task | Cancellation record by user, preservation note |

**Rules:** Only one implementation owner at any time. A reviewer can inspect in `REVIEW_REQUIRED`/`HANDOFF_VERIFICATION` without becoming an owner. A state change is an append-only history event. No state is skipped. `COMPLETED` requires independent verification; an agent's completion report alone never completes a task.

---

## 5. Assignment rules (pre-work checks)

Before starting work, the owner must record answers to all checks. If any critical check fails, it stops and reports; it does not work around it.

| # | Check | Critical? | How to verify |
|---:|---|---|---|
| 1 | Does the capability already exist? | Yes | Search code/docs/canonical modules; cite findings in the checkpoint. |
| 2 | Does another module own it? | Yes | Check `MODULE_DEPENDENCY_MATRIX.md` ownership/overlap rules; if owned, call via contract, do not re-implement. |
| 3 | Is another task already implementing it? | Yes | Check task registry and open tasks; duplicate means stop and report. |
| 4 | Is another agent working on the same files? | Yes | Check `active-work.json` and open branches/PRs; no overlapping lock. |
| 5 | Are dependencies satisfied? | Yes | Check upstream Stage C/D/E gates, Wave 0/contract, Roadmap A gates, task deps. |
| 6 | Is the task authorised? | Yes | Check required D/Q approvals/ADR status and explicit user authorisation; pending decision means stop. |
| 7 | Are acceptance criteria sufficiently clear and measurable? | Yes | Every criterion has a check method and evidence; ambiguity means stop. |
| 8 | Are security, data and environment permissions sufficient and compliant? | Yes | Data class vs local/cloud rule; secrets prohibition; SentinelMind/DevPilot boundaries; least privilege. |
| 9 | Is the repository/branch/base state valid? | Yes | Repo exists (or creation gate met), branch/base recorded, working tree expected, no unrelated uncommitted changes at risk. |
| 10 | Can the owner comply with policy (no AI trailers, identity mode, no autonomous push/merge/deploy)? | Yes | Tool settings verified; if not compliant, restrict role or stop. |
| 11 | Is the reviewer independent and available? | Yes | Reviewer ≠ owner/session; human or different fixed tool. |

---

## 6. One owner, concurrency and task splitting

- **One active implementation owner per task.** The owner is recorded by tool and session/workspace.
- **One writer per file or isolated work scope.** A file or file set belongs to at most one active task. Use different repos, branches or worktrees for parallel work.
- **Locks:** `active-work.json` maps `(repository, branch/worktree, file_globs)` to `task_id` + owner. Locks are created at assignment and released on completion/cancellation or transferred on verified handoff.
- **Review is separate.** A reviewer inspects and re-runs checks read-only; review does not create write ownership. If the reviewer needs to fix something, it must be the owner or receive an explicit ownership transfer after the handoff procedure.
- **No duplicate implementation.** If overlapping work is found, stop both/all affected tasks and escalate to the user for one owner.
- **Task splitting:** Two agents may work in parallel only when (a) deliverables are independent and have separate acceptance criteria, (b) their permitted file sets are disjoint (no shared writable file or config), (c) neither depends on the other's uncommitted output, (d) each has its own owner/reviewer/branch/worktree, and (e) dependency order is recorded. Otherwise keep one task and one owner.
- **Integration sits with the central owner.** Splitting a module task from central adapter work is allowed when file sets are disjoint and each has its own task packet; the adapter task depends on the module's verified evidence.
- **Ownership transfer** follows [`CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md`](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md). The old owner stops writing before the handoff packet is issued; the receiver writes only after transfer is recorded.

---

## 7. Acceptance, evidence and completion report

The completion report must include:

- task ID, final state, branch, base commit, HEAD commit or explicit `no commit` with working-tree summary;
- files created/modified/deleted and confirmation they match permitted scope (or an approved scope change record);
- every acceptance criterion with result and evidence reference;
- exact commands executed (with working directory and timestamp), exit codes, test counts, skips and unrun checks;
- confirmation tests ran after the last relevant edit;
- evidence classification for each claim (`verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`) — the owner may claim only what it ran, and independent verification promotes to `verified`;
- known defects, limitations, blockers, decisions needed and next recommended action;
- security/privacy confirmation: no secrets, no private data, no out-of-scope files, no AI attribution trailers;
- rollback instructions;
- statement that the official ledger was not modified.

**Reviewer checks:** reread acceptance criteria, inspect the actual diff and file scope, verify commit/branch state, re-run required commands/tests where practical, compare timestamps (tests must post-date last edit), validate evidence labels, check no deleted/skipped/weakened tests, check no reinforces of prohibited actions, and record `accepted`, `rejected` or `blocked` with reasons. The reviewer does not approve its own work.

**Ledger rule:** Only the user or authorised ledger owner updates `idea/part-06-implementation-plan.md`, only for a central-platform milestone whose own verification passed, following the official lifecycle. Module completion and task `COMPLETED` state do not tick the Part 6 ledger; module readiness is tracked in wave gates.

---

## 8. Prohibited actions and unowned task types

Agents must never:

- create or rename repositories, change visibility/licence, or configure branch protection;
- push to `main`, force-push, rewrite history, merge, deploy, release or publish;
- update `idea/`, the ledger, ADRs, decision register, `CONTRIBUTING.md` or security policy;
- weaken, bypass or skip security, quality or no-coauthor checks;
- access or expose secrets, `.env`, `skylar.db`, vault data, tokens, private chats, memories or documents;
- modify files outside the permitted scope, change task acceptance criteria, or mark the task complete;
- install paid services, add unapproved dependencies or widen network egress;
- run destructive commands or delete user work;
- enable SentinelMind runtime, DevPilot writes, or any write path forbidden by D3/D4;
- add `Co-authored-by` or any AI attribution trailer/footer;
- impersonate the user or another person in commit metadata.

**Unowned task types and their owners:**

| Task type | Owner |
|---|---|
| Decision approval / deferral | User (canonical decision register) |
| Architecture change / ADR update | User after review; no agent edits ADRs |
| Repository creation/config | User with explicit authorisation (incremental repo workflow) |
| Ledger update | User/authorised ledger owner only |
| Push / PR merge / release / deploy | User explicitly; never autonomous |
| Security gate waiver / risk acceptance | User with recorded rationale |
| Secret/vault management | User/central platform only |
| Task packet creation/scope changes/ownership transfer | User/coordinator |
| Independent verification | Reviewer (different fixed tool/human) or DevPilot evidence (read-only) once approved |

---

## 9. Decision gates in task packets

- Reference canonical D1–D10, Q1–Q17 and (only if approved) Q18–Q20 by ID and status.
- Any task touching a pending decision is `BLOCKED` until the decision is approved or explicitly deferred with recorded consequences allowing that work.
- Preserve the ADR-019–026 conflict: until the user aligns ADR status with the decision register, tasks that depend on ADR-019–026 architecture are blocked/escalated rather than treated as approved.
- See [`PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md`](PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md) for the full mapping. Part 8 does not approve any item.
