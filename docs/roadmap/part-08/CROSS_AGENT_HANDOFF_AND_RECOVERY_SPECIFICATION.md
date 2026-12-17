# Cross-agent handoff and recovery specification

**Status:** Part 8 proposed specification. **No handoff was executed; no schema, script or tool configuration was created.** Pending decisions remain pending.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Related:** [`TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md`](TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md), [`ORCHESTRATION_ARCHITECTURE.md`](ORCHESTRATION_ARCHITECTURE.md), [`SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md`](SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md), [`FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md`](FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md)

---

## 1. Mandatory continuity requirement

The user must be able to switch coding agents at any point — usage limit, outage, crashed session, specialised need, voluntary switch or a new day — and continue the **same task** with another authorised tool.

- The same task ID, requirements, acceptance criteria, branch, checkpoint and evidence are retained.
- The task is not recreated from scratch or treated as a new implementation.
- Only one implementation owner exists at a time.
- Ownership transfers through a recorded handoff **before** the receiving agent modifies any file.
- The receiving agent verifies the actual repository and work; it does not blindly trust the previous agent's report.
- Tools do not share memory, branches, local filesystems or live progress. Coordination happens only through the shared records and Git state in [`SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md`](SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md).

---

## 2. Handoff triggers

| Trigger | Handoff reason code | Required action |
|---|---|---|
| Agent usage limit reached | `quota_limit` | Owner stops at a safe point; checkpoint + handoff packet; coordinator selects next eligible tool. |
| Agent/tool unavailable or shutdown (for example Jules) | `tool_unavailable` | Same as quota; no new work assigned to the unavailable tool. |
| Session ends normally | `session_end` | Checkpoint + handoff packet if work remains. |
| Tool crashes or process is killed | `agent_crash` | Use interrupted-session recovery (§10) before handoff; preserve all files; do not reset/clean. |
| Task needs a different specialised tool | `specialisation` | Work stops at a logical boundary; handoff packet; ownership transfer. |
| User voluntarily switches tools | `voluntary_switch` | Same handoff protocol; no exception for convenience. |
| Work continues another day | `next_day` | Checkpoint/handoff record with state and next action; re-verify before writes. |
| Reviewer requires different tool for rework | `rework_transfer` | Reviewer records findings; ownership transfers to new owner explicitly. |

A normal completion is not a handoff: the owner submits the completion report and moves the task to `REVIEW_REQUIRED`.

---

## 3. Handoff packet — mandatory fields

Every handoff uses a machine-readable JSON record (`schema_version: "1"`) plus a concise human-readable summary (PR comment, report or `summary` field rendered as Markdown).

| # | Field | Description / requirement |
|---:|---|---|
| 1 | `schema_version`, `handoff_id`, `sequence` | Format version; ID `<task_id>-H<NN>`; monotonic sequence per task |
| 2 | `task_id` | Same unique task ID; never a new task |
| 3 | `project_id`, `module_id`, `wave_or_stage` | `SKYLAR`, canonical module ID, wave/stage |
| 4 | `repository_name`, `repository_url` | Exact repository name from the registry and URL when applicable; "not applicable" for synthetic/no-remote cases |
| 5 | `current_branch` | Exact branch checked out |
| 6 | `base_commit` | Full SHA the task started from |
| 7 | `latest_verified_commit` | Full SHA of the latest commit with independently checked evidence; `none` if no commit exists |
| 8 | `working_tree_status` | `clean` or `dirty`; list of modified/untracked files and method used to preserve uncommitted work |
| 9 | `files_created`, `files_modified`, `files_deleted` | Explicit lists relative to base commit; scope deviations flagged |
| 10 | `authorised_file_scope` | Exact permitted paths/globs from the task packet |
| 11 | `original_requirements` | Requirement items/references unchanged from the task packet |
| 12 | `acceptance_criteria` | Acceptance criteria with current pass/fail/unverified status |
| 13 | `completed_work` | Completed items with evidence references |
| 14 | `incomplete_work` | Remaining items, ordered, with what remains and why |
| 15 | `known_defects` | Defects, failing tests, partial fixes, risks, questionable work |
| 16 | `blockers` | Open blockers, pending decisions (D/Q IDs), dependency/approval items |
| 17 | `dependencies` | Required/optional task, module, wave, contract or gate status |
| 18 | `commands_executed` | Each command, cwd, result and timestamp (or evidence manifest reference) |
| 19 | `test_results` | Commands, exit codes, counts, skipped/unrun tests, whether run after the last edit, timestamp |
| 20 | `verification_evidence` | Evidence manifest IDs/hashes, logs, file/line references, evidence levels |
| 21 | `relevant_decisions_and_approvals` | Canonical D/Q/ADR IDs with current status; no pending item marked approved |
| 22 | `security_privacy_restrictions` | Data class, prohibited paths, secret rule, local-only/cloud restrictions |
| 23 | `last_checkpoint` | Checkpoint ID, time, state and record reference |
| 24 | `next_recommended_action` | Specific next step, not a vague goal |
| 25 | `current_owner` | Outgoing owner (tool + session/identity) as of the handoff timestamp |
| 26 | `previous_owner` | Prior owner (or `none` for the first handoff) |
| 27 | `reviewer` | Independent reviewer for the task |
| 28 | `handoff_timestamp` | ISO-8601 UTC |
| 29 | `handoff_reason` | Reason code + short explanation |
| 30 | `environment` | OS, tool versions, workspace type/path or URL (no secrets) |
| 31 | `uncommitted_work_preservation` | Method, file list, checksums, bundle/patch reference and location |
| 32 | `summary` | Concise human-readable summary (what is done, what remains, what to verify) |
| 33 | `handoff_status`, `verified_by`, `verified_at`, `discrepancies` | Receiver verification outcome: `pending` / `verified` / `rejected`; who verified; timestamp; discrepancy list |
| 34 | `history` | References to task state transition events (`HANDOFF_PENDING`, `HANDOFF_VERIFICATION`, `READY_TO_RESUME`) |

### 3.1 Human-readable summary template

```markdown
## Handoff — <task_id> (H<NN>)
- From: <previous/current owner>  → To: <receiving owner>
- Reason: <handoff_reason> at <ISO-8601 UTC>
- Repository / branch / base commit: <repo> / <branch> / <base_sha>
- Latest verified commit / working tree: <sha or none> / <clean or dirty: files>
- Done: <bullet summary with evidence refs>
- Remaining: <ordered bullet list>
- Defects / blockers / pending decisions: <list or none>
- Tests: <commands, exit codes, counts, skipped/unrun, run-after-last-edit>
- Uncommitted work preserved by: <method + checksum/ref>
- Security/privacy: <data class, restrictions>
- Next recommended action: <specific>
- Receiver must verify: repo/branch/commit, working tree, diff, tests, scope, evidence
```

### 3.2 Example handoff JSON (synthetic; NOT executed)

```json
{
  "schema_version": "1",
  "handoff_id": "TP-SIM-E03-01-H01",
  "sequence": 1,
  "task_id": "TP-SIM-E03-01",
  "project_id": "SKYLAR",
  "module_id": "E03",
  "wave_or_stage": "SIM",
  "repository_name": "synthetic-demo-repo",
  "repository_url": "not applicable (synthetic)",
  "current_branch": "feat/tp-sim-e03-01-demo",
  "base_commit": "0000000000000000000000000000000000000000",
  "latest_verified_commit": "none",
  "working_tree_status": {"state": "dirty", "files": ["tests/test_fake.py"], "preservation": "same workspace handoff"},
  "files_created": ["tests/test_fake.py"],
  "files_modified": [],
  "files_deleted": [],
  "authorised_file_scope": ["tests/test_fake.py"],
  "original_requirements": ["Synthetic simulation only"],
  "acceptance_criteria": [{"id": "AC-1", "status": "unverified"}],
  "completed_work": [],
  "incomplete_work": ["Run the synthetic test and record exit code"],
  "known_defects": [],
  "blockers": [],
  "dependencies": [],
  "commands_executed": [{"command": "pytest -q tests/test_fake.py", "cwd": "synthetic repo", "exit_code": 1, "at": "2026-12-17T01:00:00Z"}],
  "test_results": {"command": "pytest -q tests/test_fake.py", "exit_code": 1, "counts": "not collected", "after_last_edit": true},
  "verification_evidence": [],
  "relevant_decisions_and_approvals": [{"id": "simulation", "status": "not a production approval"}],
  "security_privacy_restrictions": {"data_class": "synthetic", "secrets": "none"},
  "last_checkpoint": {"id": "TP-SIM-E03-01-C01", "at": "2026-12-17T01:00:00Z"},
  "next_recommended_action": "Receiver verifies file and test failure, then fixes synthetic test.",
  "current_owner": {"tool": "Freebuff", "session": "example-session"},
  "previous_owner": "none",
  "reviewer": {"type": "human", "id": "user"},
  "handoff_timestamp": "2026-12-17T01:05:00Z",
  "handoff_reason": {"code": "quota_limit", "detail": "synthetic example"},
  "environment": {"os": "Windows 11", "python": "3.12"},
  "uncommitted_work_preservation": {"method": "same workspace handoff", "files": ["tests/test_fake.py"], "sha256": "example-hash"},
  "summary": "Synthetic example only. One test remains failing; receiver must verify before editing.",
  "handoff_status": "pending",
  "verified_by": null,
  "verified_at": null,
  "discrepancies": [],
  "history": []
}
```

---

## 4. Checkpoint record

A checkpoint is a lightweight, frequent snapshot that makes handoff and recovery possible. It is **not** a completion claim.

| Field | Content |
|---|---|
| `schema_version`, `checkpoint_id`, `task_id` | `"1"`, `<task_id>-C<NN>`, same task ID |
| `created_at`, `owner`, `state` | UTC timestamp; current owner; lifecycle state (`IN_PROGRESS`/`CHECKPOINTED`) |
| `repository`, `branch`, `base_commit`, `head_commit` | Exact Git state; `head_commit` may be `none` |
| `working_tree` | `clean`/`dirty`, changed/untracked files, checksums where useful |
| `changes_summary` | What was changed and why (brief) |
| `commands_and_tests` | Commands, cwd, exit codes, counts, skipped/unrun, timestamp; whether after last edit |
| `evidence_refs` | Manifest IDs/logs/hashes; evidence levels |
| `completed_items` / `remaining_items` | Progress against acceptance criteria |
| `known_issues`, `blockers`, `pending_decisions` | Include D/Q IDs; no secrets |
| `next_action` | Specific next step |
| `uncommitted_work_preservation` | Method and location/hashes |
| `security_check` | Confirmation no secrets/private data; redaction done |

**When to checkpoint:** after each logical work unit; before a long test run or quota-risk point; before session end; before handoff; after recovery. Checkpoints are append-only. A checkpoint must be created even when no commit is made.

---

## 5. Ownership states and transfer

Handoff uses the task lifecycle in [`TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md`](TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md) §4. Handoff-specific transitions:

1. Owner stops writing and records a checkpoint.
2. Owner/coordinator creates the handoff packet; task → `HANDOFF_PENDING`. The outgoing owner remains the owner of record but has stopped writing.
3. Coordinator names the receiving agent. The receiver inspects read-only; task → `HANDOFF_VERIFICATION`. The receiver is **not** the implementation owner yet.
4. Receiver records verification result.
   - If pass: coordinator records the ownership transfer in the task history and `active-work.json` (old owner removed/updated, new owner added); task → `READY_TO_RESUME`.
   - If fail: state returns to `HANDOFF_PENDING` with discrepancies, or `BLOCKED` if unsafe/conflicting; no writes occur.
5. New owner transitions `READY_TO_RESUME` → `IN_PROGRESS` and only then may write.

**Rules:**

- Only one implementation owner at a time; the transfer record names outgoing and incoming owners and the timestamp.
- A reviewer may inspect in review/handoff-verification states without becoming an implementation owner.
- If the old owner becomes available again, it does not write until ownership is transferred back through the same process.
- Stale locks: if the previous owner is unreachable, the user/coordinator updates the lock with a recorded reason after verification; never assume silence means ownership.
- No ownership transfer may be used to bypass a pending decision, approval or failed test.

---

## 6. Receiving-agent verification (mandatory)

The receiver must verify before writing; an agent's report is `agent_reported` until checked.

| # | Check | Method | Pass condition | Failure action |
|---:|---|---|---|---|
| 1 | Read task packet and state | Read task JSON, latest checkpoint/handoff, history | Task ID, scope, criteria, approvals match handoff | Stop; record mismatch |
| 2 | Repository and branch exist | Confirm remote/local repo, checkout branch | Branch matches handoff; base commit exists | Stop; do not guess branch |
| 3 | Commit identity | `git rev-parse --abbrev-ref HEAD`; `git rev-parse HEAD`; `git log` for base/head | Branch and commits match; base is ancestor | Stop; discrepancy |
| 4 | Working tree | `git status --short`; untracked inventory | Clean, or exactly the documented dirty state; preservation method valid | Stop; preserve; do not overwrite |
| 5 | Actual diff vs scope | `git diff --stat <base>..HEAD`; `git diff`; inspect files | Every change is inside authorised scope; no unexpected deletions | Stop; scope deviation |
| 6 | File integrity | Compare listed files/checksums with actual files | Match; no missing or extra files | Stop; recover bundle/checkpoint |
| 7 | Commit metadata | Inspect author/committer/message | No AI trailers/footers; identity matches packet mode | Stop; policy violation |
| 8 | Tests and evidence | Read manifest/last-edit timestamps; re-run relevant tests where practical | Tests ran after last edit; exit codes match; skipped/unrun flagged | Mark unverified; do not trust claim |
| 9 | Acceptance criteria | Map each criterion to evidence | Only criteria with evidence pass; rest incomplete | Mark incomplete |
| 10 | Approvals and dependencies | Check canonical D/Q status and gate evidence | Still valid; no pending decision introduced | Block/escalate |
| 11 | Ownership and overlap | Check `active-work.json`, open branches/PRs | No conflicting owner/lock; transfer ready | Stop; conflict escalation |
| 12 | Security/privacy | Scan diff/files for secrets/private data; check paths | No secrets/private data; allowed data class | Stop immediately; follow secret-exposure procedure |
| 13 | Stale/unsupported claims | Compare claims to actual repo/evidence | No stale completion claims | Reject claim; return discrepancy |

If all checks pass, the receiver records `handoff_status: verified`, the verification timestamp and any residual limitations, then the coordinator records ownership transfer. If any check fails, the receiver does **not** write and records the discrepancy for the coordinator/user.

---

## 7. Incomplete or inconsistent handoff handling

| Condition | Immediate action | Recovery | Escalation / approval |
|---|---|---|---|
| Missing mandatory handoff fields | Stop; do not write | Outgoing owner/coordinator completes packet; if unavailable, coordinator reconstructs from checkpoint/repo and marks reconstructed | User/coordinator confirms |
| Branch/HEAD/base mismatch | Stop; preserve both states | Locate the correct commit/branch; compare with checkpoint; no force checkout over uncommitted work | Coordinator |
| Undocumented dirty/untracked files | Stop; preserve; do not clean | Owner/coordinator inventories files; compare with checkpoint; decide preservation method | User if ownership/unknown files |
| Scope deviation (out-of-scope changes) | Stop; quarantine the branch/worktree (do not delete) | Reviewer/owner identifies changes; user decides keep/revert/separate task | User approval |
| Evidence stale or tests pre-date edit | Mark `agent_reported`/`unverified`; do not accept | Re-run tests after last edit; capture new evidence | Reviewer |
| Test claims do not match repo | Reject claim; record discrepancy | Re-run; fix or reassign via handoff | Reviewer/user |
| Two owners or overlapping lock | Stop all affected writers | User selects one owner; other task paused/cancelled/handoff | User |
| Corrupted checkpoint/JSON | Stop; preserve raw record | Reconstruct from previous checkpoint + repo + evidence logs; mark reconstruction | Coordinator/user |
| Secret exposed in branch/worktree | Stop; do not copy/print more | Follow secret-exposure response; rotate if real (user); clean only under approval | User immediately |
| Pending decision unresolved | Block task | Record D/Q reference; wait for user decision | User |
| Tool unavailable mid-handoff | Keep `HANDOFF_PENDING`/`BLOCKED`; preserve state | Coordinator selects next fixed eligible tool or pauses | User/coordinator |

**Never** discard uncommitted user changes, overwrite another agent's work, run destructive cleanup, or silently continue after an inconsistency.

---

## 8. Uncommitted work preservation

Tools and environments do not share a filesystem. Uncommitted work must be preserved explicitly and verified.

| Method | When to use | Rules |
|---|---|---|
| **Same workspace continuation** | Sequential handoff on the same machine with no concurrent writer | Only one writer at a time; outgoing owner stops; incoming verifies dirty state; no other tool has the worktree open. |
| **Isolated worktree** | Parallel/local work on one machine | One Git worktree per task branch; one writer per worktree; never share a worktree between tools; remove only after task closed and changes preserved. |
| **Checkpoint commit (authorised only)** | When the task packet explicitly authorises a commit and the tool is policy-compliant | Commit on the task branch only; never `main`; conforming commit message; no AI trailers; no push unless user authorises; record identity mode and commit SHA in checkpoint/handoff. |
| **Patch + untracked manifest/bundle** | Different machines, cloud/isolated receiver, or no shared filesystem | Generate from the exact recorded base commit; include patch for tracked changes plus inventory/archive of untracked files with SHA-256 hashes; exclude secrets/private data; store in a user-approved private channel; receiver verifies base commit, checksums and clean application before writing. |
| **Cloud workspace export** | Devin/Jules/Codespaces sessions | Prefer committing and pushing to the authorised task branch (with user authorisation). Codespaces stops preserve uncommitted changes until reconnect, but auto-delete after 30 days stopped and are not shared; do not rely on them. Cloud VMs/sessions are not shared disks. Export bundle only to approved private storage. |
| **Checkpoint/evidence preservation** | No safe commit/transfer path yet | Keep files in place; record checkpoint and hashes; escalate to user; do not clean/reset/delete. |

Forbidden: `git reset --hard`, `git clean`, force-push, deleting branches/worktrees with uncommitted work, overwriting files from a report, copying `.env`/`skylar.db`/secrets into a bundle, pushing to `main`, committing without authorisation.

---

## 9. Continuity example for Part 9 (Freebuff → Devin)

Design walkthrough (not executed in Part 8; Part 9 simulates it in SIM-01/SIM-07/SIM-08):

1. **Task start:** Coordinator creates `TP-SIM-E03-01` for a synthetic repo with FakeProvider task, permitted files, acceptance criteria, owner Freebuff, reviewer human/another tool.
2. **Freebuff morning:** verifies pre-work checks, records owner lock, edits only permitted files in a worktree, runs synthetic tests, records checkpoint C01 (partial) and C02 (quota risk), keeps uncommitted work in the declared worktree/same workspace.
3. **Quota limit:** Freebuff stops; task → `HANDOFF_PENDING`; handoff packet H01 records branch, base/head, dirty tree, files, commands, exit codes, test counts/timestamps, remaining work, preservation method and checksums, reason `quota_limit`.
4. **Coordinator:** selects Devin; records receiver; task → `HANDOFF_VERIFICATION`.
5. **Devin afternoon:** reads the same task ID and handoff; checks repo/branch/commit/working tree; inspects actual diff and checksums; re-runs synthetic test; compares against acceptance criteria; marks evidence honestly; confirms no other owner and no policy issues.
6. **Transfer:** Devin records verification pass; coordinator records ownership transfer Freebuff→Devin; task → `READY_TO_RESUME`; Devin → `IN_PROGRESS`; Devin finishes remaining work from the verified checkpoint.
7. **Close:** Devin records completion report; independent reviewer verifies; task → `COMPLETED`; same task ID throughout; no duplicate work; no lost changes; no co-author trailers; ledger untouched.

---

## 10. Interrupted-session recovery (crash, expiry, corrupted checkpoint)

1. **Preserve first:** do not delete, reset, clean, force-checkout or overwrite anything. Record current branch/HEAD/status and copy state/hashes into an incident/recovery note (no secrets).
2. **Locate records:** find task packet, last checkpoint, handoff (if any) and evidence manifest.
3. **Compare:** actual working tree/branch against last checkpoint fields (files, hashes, commands, tests).
4. **Classify:** (a) recoverable with same owner, (b) needs ownership transfer (use handoff), (c) corrupted/inconsistent (block and escalate), (d) secret exposure (security path).
5. **Resume:** same owner re-checks ownership and state, records a recovery checkpoint, re-runs affected tests after any repair, then continues. A new owner must follow the full handoff verification.
6. **Checkpoint corruption:** keep the raw corrupted record (do not overwrite); reconstruct from the previous valid checkpoint plus actual repo and evidence logs; mark the new record `reconstructed: true` with reason; user/coordinator confirms.
7. **Evidence:** record recovery timeline, what was verified, what remains uncertain and any residual risk; evidence levels stay honest.
8. **Escalate** if ambiguity, conflicting changes, missing work or policy violation remains.

---

## 11. Acceptance criteria for Part 9 handoff simulation

A handoff simulation passes only if:

- the same task ID persists from start to finish;
- the handoff packet contains all 34 mandatory field groups in §3 (or the agreed schema equivalent);
- at most one writer exists at any point (active-work lock history proves it);
- the receiver inspects the actual repo and re-runs relevant checks before writing;
- uncommitted work is preserved bit-for-bit or matches recorded hashes;
- no file outside the permitted scope is changed and no user work is discarded;
- all claims carry honest evidence levels; stale claims are caught;
- the ownership transfer is recorded before the receiver's first write;
- no secret/private data appears in packets, logs or bundles;
- any injected inconsistency causes a stop, not silent continuation.
