# Orchestration architecture

**Status:** Part 8 proposed architecture and governance design. **Not implemented; no script, service, database, workflow or repository was created.** Pending decisions are not approved.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Fixed tool set:** Freebuff, Devin, GitHub Copilot, GitHub Codespaces (environment), Antigravity, Google Jules
**Related:** [`SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md`](SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md), [`TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md`](TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md), [`CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md`](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md)

---

## 1. Design principles

1. **Tool independence.** No task depends on one agent's conversation, provider memory, local workspace or session. Shared state lives in version-controlled project records.
2. **Canonical input.** Every agent reads the same authoritative sources and task packet. `idea/` remains the scope authority; `idea/part-06-implementation-plan.md` remains the only implementation ledger.
3. **One implementation owner.** One task has one implementation owner at a time and one writer per file/work scope. A reviewer can inspect work without becoming a second owner.
4. **Explicit handoff.** Ownership transfers through a recorded handoff and verification before the receiving agent writes.
5. **Evidence over claims.** An agent's statement is `agent_reported` until independently checked with commands, exit codes, timestamps and file/line evidence.
6. **Human authorisation.** Agents do not create repositories, approve decisions, push/merge/deploy or edit the ledger unless the user explicitly authorises that action. Read-only analysis and local edits inside a task packet are the default.
7. **Least privilege and privacy.** No secrets, private chats, memories, documents, `.env`, `skylar.db` or vault data in any tool. SentinelMind stays mock-only inside M14; DevPilot stays read-only inside M12.
8. **Simple, portable, ₹0.** File-based state in Git; no orchestration server, database or paid platform. Windows and cloud workspaces can both read the same records.
9. **Safe stop.** When a check fails, a source conflicts, ownership is unclear or a violation occurs, work stops and escalates instead of continuing.
10. **No competing ledger.** Coordination task status is work management; it never replaces the official implementation ledger.

---

## 2. Architecture components and boundaries

```mermaid
flowchart TB
  U["User / coordinator"] --> CS["Coordination state (Git)\ntask packets, active-work locks,\nhandoffs, checkpoints, evidence, registries"]
  AUTH["Authoritative sources\nidea/ + ledger + decision register +\narchitecture/research/roadmap"] --> CS
  CS --> T1["Freebuff"]
  CS --> T2["Devin"]
  CS --> T3["GitHub Copilot"]
  CS --> T4["Antigravity"]
  CS --> T5["Google Jules\n(unavailable)"]
  CS -. "environment only" .-> ENV["GitHub Codespaces"]
  T1 --> R["Repositories + task branch/worktree"]
  T2 --> R
  T3 --> R
  T4 --> R
  ENV --> R
  R --> CI["CI / PR / branch protection\ncontract + tests + security + commit checks"]
  CI --> RV["Independent reviewer + DevPilot read-only evidence (planned M12)"]
  RV --> U
  U --> REG["User-controlled records\napproval register / official ledger (only when authorised)"]
```

| Component | Role and boundary |
|---|---|
| **User / coordinator** | Owns decisions, authorises repositories/commits/pushes/merges, assigns tasks, grants permissions, resolves escalations. May delegate scheduling to a tool/human coordinator, but approval authority stays with the user. |
| **Authoritative sources** | `idea/` (scope, requirements, ADRs, ledger), decision register, architecture/standards, research evidence and roadmap. Read-only to agents. |
| **Coordination state (proposed `docs/coordination/`)** | Task packets, ownership/active-work lock, handoff and checkpoint records, evidence manifests, repository registry, tool/quota registry. Version-controlled and machine-readable; never an implementation ledger. |
| **Agent tools** | Freebuff, Devin, GitHub Copilot, Antigravity, Google Jules. Receive a task packet, work as the single owner on a declared branch/worktree, record checkpoints, report evidence. Jules is currently unavailable. |
| **Codespaces environment** | Cloud Linux environment used by the owner or verifier for clean-clone, Java, PostgreSQL and Stage C checks. It is not an implementation owner and adds no shared memory. |
| **Repositories and branches** | Central `skylar` plus future module repos. Central `skylar` is the integration authority. Each task works on its declared branch/worktree; no direct push to `main`; no agent merge/deploy. |
| **CI and PR gates** | Required checks: lint/format/typecheck/tests, contract kit, security/secret checks, no-coauthor and commit-format checks (when implemented), independent review. Branch protection blocks forbidden actions. |
| **Reviewer / DevPilot** | Independent reviewer (different tool/human) verifies evidence. DevPilot is a planned read-only subsystem inside M12 (pending D4); it supplies evidence and recommendations, never approvals or writes. |
| **Ledger/approval records** | Updated only by the user/authorised owner after the official verification process. Agents never tick the ledger or change D/Q status. |

---

## 3. End-to-end workflow

```mermaid
sequenceDiagram
  participant U as User/coordinator
  participant S as Coordination state
  participant A as Owner tool
  participant R as Repo/branch/worktree
  participant V as Independent reviewer
  participant L as Official ledger (authorised only)

  U->>S: Create/approve task packet (scope, owner, criteria, gates)
  A->>S: Read packet; verify approvals, no overlap, repo state
  A->>A: Run pre-work checks; stop on any failed condition
  A->>R: Work only in permitted files on task branch/worktree
  A->>R: Run tests after last edit
  A->>S: Checkpoint + completion report + evidence
  U->>S: Handoff record if owner changes
  V->>R: Inspect diff, re-run checks, compare acceptance criteria
  V->>S: Verification result with evidence levels
  alt accepted
    U->>L: Update only if an authorised ledger milestone passed
  else rejected
    V->>S: Defects; return to owner or new owner via handoff
  end
```

### 3.1 Rules on the flow

- **Task creation:** Only the user/coordinator creates or edits the task packet. The packet names one implementation owner, one reviewer, branch, permitted files and gate status.
- **Pre-work:** The owner checks the capability does not already exist, another module does not own it, no other task/agent owns the same files, dependencies and approvals are satisfied, acceptance criteria are clear, and security/data rules are sufficient. If a critical check fails, stop and report.
- **Work:** The owner changes only permitted files on the task branch/worktree. No other agent writes concurrently. Commits are optional unless the packet authorises them; pushes require explicit user authorisation.
- **Checkpoint:** The owner records progress, commands, exit codes, test results, remaining work and blockers at logical boundaries and before any quota/session risk.
- **Completion:** The owner records a completion report with evidence and the five-level evidence classification. The task enters `REVIEW_REQUIRED`.
- **Review:** An independent reviewer (different tool/human) re-runs checks on the exact commit, inspects actual changes and flags stale or unsupported claims. The reviewer does not implement.
- **Ledger:** The official ledger is untouched by agents. It is updated only through the authorised process in [`MODULE_DEVELOPMENT_LIFECYCLE.md`](../part-05/MODULE_DEVELOPMENT_LIFECYCLE.md) stage 19. Module completion is tracked in wave gates, not ticked into Part 6.

---

## 4. Required continuity example: Freebuff → Devin on one task

This is a design walkthrough, **not an executed simulation**. Part 9 owns the simulation of scenario SIM-01/SIM-07/SIM-08 in [`PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md`](PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md).

### 4.1 Morning — Freebuff

1. The user creates task `TP-W1A-E03-01` (synthetic ID for illustration) with scope, acceptance criteria, allowed files, branch, approvals and evidence requirements.
2. Freebuff reads the task packet and the canonical sources. It confirms task ownership in `state/active-work.json` and verifies the branch/base commit/working tree.
3. Freebuff works only inside the permitted file scope on the task branch/worktree. It makes no out-of-scope edits and touches no secrets or private data.
4. Freebuff records completed changes, commands and results in a checkpoint. It runs the required tests after the last edit and records exit codes, counts, skips and timestamps.
5. Freebuff updates the checkpoint with unfinished work, known issues and the next recommended action. It does not mark the task `COMPLETED` and does not touch the ledger.

### 4.2 Usage limit reached

6. Freebuff becomes unavailable (quota exhausted). The task state changes to `HANDOFF_PENDING` with reason `quota_limit`. The user/coordinator records the handoff timestamp. Freebuff stops writing.
7. A handoff packet is created from the last checkpoint and actual repository state. It includes the branch, base and latest commit, working-tree status, files changed, tests, evidence, blockers and the exact remaining work. Uncommitted work is preserved by the declared method (same workspace handoff, worktree, authorised checkpoint commit, or patch/bundle).

### 4.3 Afternoon — Devin

8. Devin reads the same task ID and coordination state. It checks the latest branch, commit and working-tree state in the actual repository.
9. Devin inspects the actual changes instead of trusting Freebuff's report. It verifies the branch/commit/base, file hashes/diff, test evidence and timestamps, and re-runs relevant tests where practical.
10. Devin identifies completed, incomplete and questionable work. If evidence is stale, missing or inconsistent, it records a discrepancy and stops for user/coordinator resolution.
11. The coordinator records the ownership transfer from Freebuff to Devin in the task history and active-work lock. Devin confirms it is now the sole owner.
12. Devin transitions the task to `IN_PROGRESS` and resumes from the verified checkpoint. The task remains the same task ID; it is not recreated or treated as new implementation.

**Pass condition for the example:** same task ID throughout; only one writer at any time; handoff packet complete; receiving agent re-verifies; no overwrite/discard of uncommitted work; no secret exposure; no duplicate implementation; recorded ownership transfer before writes.

---

## 5. Branch, repository and workspace isolation

| Layer | Proposed rule |
|---|---|
| **Main branch** | Protected in every repository: no direct pushes; PR required; required checks and independent review; no force-push or deletion; merge/release by user. |
| **Task branch** | One branch per task or logical change; name `<type>/<task-or-module>-<slug>` (for example `feat/tp-w1a-e03-01-fake-provider`); created from the recorded base commit; exact name recorded in the task packet. |
| **Worktree** | For parallel or isolated work on one machine, use one Git worktree per active task (`git worktree add`). One writer per worktree. Never let two tools share one worktree. |
| **Cloud agent branch** | Hosted agents work on their own branch and, where available, open a draft PR. Copilot's `copilot/` branch, Devin's session branch and Jules's session branch are isolated; assignees must not reuse another tool's branch. |
| **Codespaces** | An environment tied to one repository/branch. Multiple codespaces can exist for a branch but stay isolated. Uncommitted changes survive stop until reconnect, but are not shared; push/commit to the authorised branch before handoff. |
| **Local workspace** | The user's Windows working tree. Pre-existing uncommitted user work is never discarded or overwritten. Agents work in the packet's worktree or verify that the working tree is clean and expected. |
| **PR preparation** | The owner prepares the PR only when the packet authorises it. The PR template requires scope, contract impact, test evidence, security/licence impact, rollback and the no-coauthor checklist. |
| **Review and integration** | Central `skylar` is the integration authority. Module repositories do not bypass central integration governance. Module source stays canonical in its repo; central keeps adapters, registry and config. |
| **Push/merge/deploy** | Agents do not push, merge, deploy or release autonomously. Each requires explicit user authorisation recorded in the packet or a user action. Branch protection and credential scoping enforce this outside the tool wherever possible. |
| **Recovery** | Never use destructive Git commands (`reset --hard`, `clean -fd`, force-push, history rewrite) on shared work. Preserve uncommitted work; see [`CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md`](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md). |

---

## 6. Ownership, review and evidence

- **Task state** moves through the lifecycle in [`TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md`](TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md). Writing is allowed only in `IN_PROGRESS` by the recorded owner. Verification states are read-only.
- **Reviewer independence:** The reviewer is not the implementation owner and does not share the same tool session. A reviewer may inspect, comment and run checks without becoming an implementation owner. Returned defects go to the owner or a formally transferred new owner.
- **Evidence levels:** `verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`. Minimum evidence is defined in [`DEVPILOT_ORCHESTRATION_AND_VERIFICATION.md`](DEVPILOT_ORCHESTRATION_AND_VERIFICATION.md).
- **Tests after last edit:** a test pass counts only if it ran after the last relevant file change and its output is captured. Skipped or unrun checks are reported as such and stay `unverified`.
- **DevPilot:** planned read-only subsystem inside M12; not built. Until D4 is approved and M12 exists, independent verification is done by a human or a different fixed tool using the same evidence rules. DevPilot never approves work or writes.

---

## 7. Why this design and what is not used

| Alternative considered | Decision | Reason |
|---|---|---|
| Agent conversation/provider memory as shared state | Rejected | Tools do not share memory; context can be compacted or lost; not portable across vendors. |
| Orchestration server/database/queue | Rejected for now | Adds running infrastructure, cost, backup and security surface on a 2-core ₹0 laptop; file-based Git state is enough for a solo developer and small task counts. Revisit only with evidence. |
| One shared filesystem for all tools | Rejected | Cloud agents, Codespaces and Jules/Devin VMs do not share local disks; uncommitted state is invisible. |
| New implementation ledger in coordination state | Rejected | The official ledger is `idea/part-06-implementation-plan.md`. Coordination state tracks work, ownership and evidence only. |
| Seventh "orchestrator" AI tool | Rejected | Fixed six-tool set; user did not authorise another tool. |
| Shared task state via Slack/Notion/Linear | Not adopted | Not in the fixed set; adds external service and data exposure; not required. |
| Philo: local DB for task state | Rejected for now | Not visible to cloud/other machines, not diffable or easily backed up; JSON/YAML in Git is simpler and portable. |

---

## 8. Boundaries and handover

- **Part 8** defines the architecture, schemas, rules and acceptance criteria. It does not create the coordination files, scripts, workflows or any repository.
- **Part 9** must simulate the workflow end to end with synthetic data and record evidence for all scenarios in [`PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md`](PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md).
- **Part 10** must verify the requirements in [`PART_10_FINAL_VERIFICATION_MAPPING.md`](PART_10_FINAL_VERIFICATION_MAPPING.md) before obtaining explicit user authorisation.
- Until approvals and Part 10 authorisation exist, only this planning documentation may be produced on user instruction. No implementation, repo creation, contract build or module work is authorised.
