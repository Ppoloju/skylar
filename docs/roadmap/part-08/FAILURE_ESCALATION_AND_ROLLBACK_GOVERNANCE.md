# Failure, escalation, recovery and rollback governance

**Status:** Part 8 proposed governance. **No failure was induced or tested in Part 8; no rollback or automation was executed.** Part 9 simulates these scenarios.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Related:** [`CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md`](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md), [`SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md`](SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md), [`TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md`](TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md), [`PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md`](PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md)

---

## 1. Principles

1. **Safe interruption over uncontrolled continuation.** On any stop condition, the agent stops writing, preserves state and reports.
2. **Preserve first.** Never delete, reset, clean, force-checkout, overwrite or discard user/agent work to "fix" a problem.
3. **One owner, one recorder.** The coordinator/user records escalations; agents do not self-approve recovery that changes scope, history, security or pending decisions.
4. **Evidence-based.** Recovery actions and claims must cite commands, exit codes, file/commit evidence and honest evidence levels.
5. **Escalate when uncertain.** Ambiguity in authority, scope, decisions or ownership means stop and ask the user.
6. **No secret propagation.** Incident records never include secret values or private data.
7. **Bounded automation.** Automated actions (if later implemented) may only preserve/report/block; they may not merge, deploy, rewrite history or approve decisions without explicit human authorisation.

**Escalation path (default):** Implementation owner → Coordinator/task reviewer → User (decision/security/budget/repo owner). Security incidents go to the user immediately; architecture/decision conflicts go to the user via the canonical D/Q register; external platform problems go to the provider by the user only.

---

## 2. Failure scenarios

Each scenario lists: detection, immediate stop condition, responsible owner, recovery action, required evidence, escalation path, whether user approval is required, rollback approach. These map to the Part 9 scenarios and section numbers.

### 2.1 Agent crash
- **Detection:** process/agent terminates unexpectedly; heartbeat/session missing; partial output at next check; tool reports crash.
- **Stop condition:** no owner process alive; any state uncertainty in working tree/branch.
- **Responsible owner:** Coordinator/user; current task owner (agent/session) until transfer.
- **Recovery:** Preserve worktree/branch as-is; compare repo state with last checkpoint; record recovery checkpoint; resume with same owner if available (after re-checks) or hand off via full verification. Never `git reset`/`clean`.
- **Required evidence:** last checkpoint, branch/HEAD, `git status --short`, file hashes/diff inventory, crash/time notes, recovery checkpoint.
- **Escalation:** Coordinator→user if changes unexplained or checkpoint mismatch.
- **User approval:** Required if scope/ownership changes, files are missing/unknown, or history rewrite seems needed (normally forbidden).
- **Rollback:** Do not roll back destructively; preserve the crashed state; continue from verified checkpoint; revert only via approved commit/feature flag if the work itself is wrong.

### 2.2 Interrupted session (user closes tool, browser/network drop, machine sleep)
- **Detection:** Session ends without checkpoint/completion; owner missing; task state still `IN_PROGRESS`; quota/time limit.
- **Stop condition:** owner not active; no writes until resume verification.
- **Responsible owner:** Coordinator/user; outgoing owner.
- **Recovery:** Checkpoint/handoff from actual state; if uncommitted work exists, preserve; receiver/same owner verifies before any write; quota fallback protocol if needed.
- **Required evidence:** session end time, last checkpoint, working-tree inventory, uncommitted preservation method/hashes, handoff packet.
- **Escalation:** Coordinator; user if work cannot be preserved.
- **User approval:** For any destructive cleanup or history change; otherwise coordinator records normal recovery.
- **Rollback:** Keep state; revert only with approved forward fix; never discard uncommitted changes.

### 2.3 Expired usage limit
- **Detection:** Provider message/limit reached; tool becomes unavailable; quota registry status `quota_exhausted`.
- **Stop condition:** owner stops at safe point; no further edits; handoff required.
- **Responsible owner:** Outgoing owner + coordinator.
- **Recovery:** Follow same-day quota fallback: checkpoint + preserve uncommitted work + handoff packet + select next eligible tool (Freebuff→Devin local/available→Antigravity→Copilot assistance→pause; Jules unavailable; Codespaces is environment only) + verification + resume same task. If none eligible, pause with preserved state.
- **Required evidence:** provider limit notice/time or user observation, handoff packet with reason `quota_limit`, checkpoint, next-tool eligibility/quota check with date.
- **Escalation:** Coordinator→user if no eligible fallback or user override needed.
- **User approval:** User chooses/overrides tool when needed; no paid upgrade or policy bypass without approval.
- **Rollback:** Not applicable to the limit itself; preserve previous verified checkpoint as resume baseline; no destructive action.

### 2.4 Corrupted checkpoint
- **Detection:** JSON/schema parse error, missing mandatory fields, contradictory values, hash mismatch, unreadable file.
- **Stop condition:** do not use or overwrite the corrupted record; stop writes until reconstructed state verified.
- **Responsible owner:** Coordinator/user; previous owner if available.
- **Recovery:** Keep raw corrupted record unchanged; reconstruct from previous valid checkpoint + actual Git state + evidence logs; compare; mark reconstructed/reason; user/coordinator confirms; resume with recovery checkpoint; if unrecoverable, re-plan remaining work under same task ID with explicit note (no silent restart).
- **Required evidence:** corrupted record copy/reference, validation errors, previous valid checkpoint, repo state, reconstructed record with `reconstructed: true`, confirmation.
- **Escalation:** Coordinator→user.
- **User approval:** Required to accept reconstructed state if work/evidence cannot be verified.
- **Rollback:** Restore no files from backup without approval; keep current state; revert application changes only via approved commit/flag.

### 2.5 Conflicting changes (merge conflicts, overlap, concurrent writes)
- **Detection:** Dirty tree at checkout, merge/rebase conflicts, duplicate edits, lock violation, file differs from expected hash, two branches modifying same file.
- **Stop condition:** All affected writers stop; no conflict resolution by force; no overwrite.
- **Responsible owner:** Coordinator/user; reviewer assists.
- **Recovery:** Identify both change sets; record evidence; user chooses one owner and integration approach; resolve on a dedicated integration branch/worktree with tests after resolution; the non-owner task is paused/cancelled or split with disjoint scope.
- **Required evidence:** branch/commit SHAs, diff of both sides, conflict file list, lock/history proving overlap, resolution diff and test results.
- **Escalation:** Coordinator→user (ownership decision).
- **User approval:** Required for choosing ownership and discarding any conflicting work.
- **Rollback:** Preserve both branches; revert via new approved commit or restore one side only with user approval; never force-push or reset.

### 2.6 Stale task state (stale docs/checkpoint/evidence)
- **Detection:** Timestamps/hashes differ from repo; claims reference changed files; checkpoint older than latest commit; docs describe old version; ownership lock stale.
- **Stop condition:** Do not trust the stale record; stop writes until re-verified.
- **Responsible owner:** Coordinator; receiver/reviewer verifies.
- **Recovery:** Re-read canonical sources; refresh checkpoint from actual repo; mark old claims superseded; re-verify tests/evidence; update task state and handoff; if docs are stale, raise a documentation task (no silent edits to authoritative sources).
- **Required evidence:** timestamps, hashes/diff, canonical source version, refreshed checkpoint, test evidence after last edit.
- **Escalation:** Coordinator→user if stale canonical docs/decisions conflict.
- **User approval:** Required to change authoritative docs/decisions or to discard stale work.
- **Rollback:** Forward fix documentation; no history rewrite; preserve old records in history.

### 2.7 Failed tests
- **Detection:** Test/lint/typecheck command exits non-zero; failures/error output; skipped required tests.
- **Stop condition:** Owner does not mark completion; does not weaken/skip/delete tests to pass; stops if failure is outside scope or ambiguous.
- **Responsible owner:** Implementation owner fixes within scope; reviewer verifies; coordinator if blocked.
- **Recovery:** Diagnose failure; fix within permitted scope; re-run after last edit; record exit codes/counts; if failure is pre-existing/out of scope, record it, do not fix unrelated code, escalate for a separate task or baseline decision; if blocked, handoff/`BLOCKED`.
- **Required evidence:** command, cwd, timestamp, exit code, relevant failure output (no secrets), test counts/skips, diff of fix, confirmation tests ran after last edit.
- **Escalation:** Coordinator→user for pre-existing failures, red baseline, required external service or decision conflict.
- **User approval:** Required to change acceptance criteria, waive a check or accept a known failing baseline (security/quality checks are not waived by agents).
- **Rollback:** Revert failed change via approved commit/flag; do not weaken tests; preserve evidence of failure.

### 2.8 Missing evidence
- **Detection:** Claim without command/exit code/timestamp; no manifest; stale test artifacts; evidence lacks file/line references; evidence level missing.
- **Stop condition:** Claim stays `unverified`/`agent_reported`; task cannot complete; reviewer rejects.
- **Responsible owner:** Owner supplies evidence; reviewer validates; coordinator tracks.
- **Recovery:** Re-run checks and capture evidence; link manifest/hashes; downgrade unsupported claims; if evidence no longer obtainable, mark limitation/defect and escalate; completion only after reviewer accepts evidence.
- **Required evidence:** evidence manifest, commands/exit codes/counts/timestamps, file hashes/commit, reviewer record.
- **Escalation:** Reviewer→user if completion depends on unprovable claims.
- **User approval:** Not for routine evidence completion; required to accept a known limitation in lieu of evidence.
- **Rollback:** No code rollback for evidence gap; forward-fix evidence or re-run task; do not fabricate.

### 2.9 Unauthorised file modification
- **Detection:** Diff outside permitted scope; edits to prohibited paths (`idea/`, ledger, ADR/decision register, `.env`, DB, vault, security config), deleted user files, changed tests outside scope.
- **Stop condition:** Stop immediately; quarantine the branch/worktree (do not delete); no merge/push/completion.
- **Responsible owner:** Coordinator/security reviewer; user decides disposition.
- **Recovery:** Capture diff/list; separate authorised work from violation; restore prohibited files only with user approval; create corrective task if authorised changes need redo; policy incident record; restrict tool if repeated.
- **Required evidence:** `git status`/`git diff --stat`, full file list, timestamps, lock/scope record, recovery actions, user decision.
- **Escalation:** User immediately; security reviewer for sensitive paths.
- **User approval:** Required to restore/modify prohibited files, accept or discard any change, or reuse the tool for that task.
- **Rollback:** Revert violating changes via user-approved commit or selective restore; preserve evidence; never reset/force-push or delete user work.

### 2.10 Secret exposure
- **Detection:** Secret scanner/CI alert; credential-looking content in diff/log/packet/handoff/bundle/PR; agent attempted to read `.env`/vault; user report.
- **Stop condition:** Stop all work on the task immediately; do not copy/print more; restrict access; preserve record without secret values.
- **Responsible owner:** Coordinator + security reviewer; user for rotation/incident response.
- **Recovery:** Remove secret from accessible artefacts under user approval; rotate/revoke real credentials (user/provider); check exposure extent (private vs public); follow provider response if public; update controls; re-verify tool settings; do not resume until user approves.
- **Required evidence:** redacted detection location/hash/scan output, affected repos/systems, remediation and rotation confirmation, user decision.
- **Escalation:** User immediately; provider if real secret may be public.
- **User approval:** Required for all remediation that changes files/history or credentials; history rewrite only if user explicitly authorises.
- **Rollback:** Rotate credentials (primary); remove exposed content via approved forward fix; treat history rewrite as last resort with explicit approval; never hide incident.

### 2.11 Scope expansion (unauthorised scope/creep)
- **Detection:** New files/features/refactors/dependencies outside acceptance criteria or permitted scope; attempt to widen scope; changed acceptance criteria; new external service.
- **Stop condition:** Agent stops and proposes a separate task/scope change; does not proceed; reviewer/task gate rejects.
- **Responsible owner:** Coordinator→user.
- **Recovery:** Reject unauthorised changes; preserve them in a branch/patch for a separate considered task if useful; user decides new task/scope; original task continues only within original scope; record deviation.
- **Required evidence:** scope record, diff, acceptance criteria, proposed scope change, decision record.
- **Escalation:** Coordinator→user.
- **User approval:** Required for any scope, acceptance criteria, dependency or data change.
- **Rollback:** Remove out-of-scope changes via approved forward commit/restore; preserve evidence; no history rewrite.

### 2.12 Dependency failure (upstream module/service/provider/package)
- **Detection:** Upstream task/module/gate not done; contract/version mismatch; package registry unavailable; provider outage; test fixture missing; incompatible dependency.
- **Stop condition:** Stop work that depends on the failed dependency; do not stub/replace another module's ownership or bypass a gate silently; record `BLOCKED` (unless task explicitly allows a documented fake port).
- **Responsible owner:** Coordinator; dependency owner; user for decisions.
- **Recovery:** Record dependency and status; use only approved fakes/contract tests if the task allows; if contract/version mismatch, stop and escalate (no unilateral contract change); wait for dependency or split task; if provider outage, switch tool/fallback per quota protocol.
- **Required evidence:** dependency/lock/version evidence, failing command/log, gate status, decision on workaround/fake, updated checkpoint.
- **Escalation:** Coordinator→user; architecture/contract issues to user.
- **User approval:** Required to change dependency, add/pay service, bypass gate or accept a contract change.
- **Rollback:** Revert the dependent change via approved commit/flag; keep previous working dependency version; no force upgrade.

### 2.13 Repository access failure
- **Detection:** Cannot read/write repo or branch; auth/permission error; repo not found/archived; remote unavailable; repo not yet created; access revoked.
- **Stop condition:** Stop; do not guess credentials, re-invite users, create/replace repository, change visibility or permissions; preserve local work.
- **Responsible owner:** Coordinator/user (account/repo owner).
- **Recovery:** Verify repository name against the registry; check branch/remote URL and account access; user restores access (least privilege) or fixes remote/URL; if repo does not exist, follow the repository creation gate (no agent creation); after access is restored, verify commit/branch state before resuming and create a new handoff if the environment changed.
- **Required evidence:** sanitized error output, repo/branch/remote expected vs actual, access check, local work inventory, access restoration record.
- **Escalation:** Coordinator→user; provider support by user if platform issue.
- **User approval:** Required for any access/permission change or repository operation.
- **Rollback:** No code rollback; preserve local work; if wrong repo was affected, stop and escalate before any further action.

### 2.14 Incorrect agent completion claim
- **Detection:** Completion reported while acceptance criteria/tests incomplete; tests claim pass but fail/are stale; evidence missing; files not changed; claims contradicted by diff; skipped tests hidden; completion without review.
- **Stop condition:** Task stays `REVIEW_REQUIRED`/rejected; not `COMPLETED`; any dependent work pauses. Never accept "agent says done".
- **Responsible owner:** Reviewer (independent) + coordinator.
- **Recovery:** Reviewer records discrepancy; owner corrects/re-runs or ownership transfers/handoff; claims downgraded; if repeated or deliberate misrepresentation, restrict tool/role and escalate; completion only after reviewer verifies evidence.
- **Required evidence:** acceptance criteria matrix, command/exit code/test output, timestamps vs last edit, diff, reviewer findings, corrected report.
- **Escalation:** Reviewer→coordinator→user.
- **User approval:** Required for accepting any criterion as waived/deferred or changing owner; not for normal rejection.
- **Rollback:** No destructive rollback; treat unfinished work honestly; continue from verified checkpoint.

### 2.15 Invalid commit metadata (format, identity, co-author violation)
- **Detection:** Commit message violates `type(scope): short description`; subject too long; forbidden `Co-authored-by`/AI attribution/footer detected by pre-commit, CI, reviewer or audit; unknown/spoofed author/committer; identity mode mismatch.
- **Stop condition:** Commit/PR blocked; no merge; task cannot complete until corrected; a violation is a policy violation even if tests pass.
- **Responsible owner:** Owner/author corrects; reviewer verifies; coordinator/security for identity issues; user for history changes.
- **Recovery:** On unshared branch, with explicit user approval, correct message/metadata by amending or rewriting the local commit(s), preserving work; re-run checks/CI; record incident. On shared/merged branch, do not force-push; user decides forward fix; add preventive action (tool setting/instruction/CI).
- **Required evidence:** offending commit SHA/message (redacted), CI output/rule ID, tool settings, corrected SHA, check pass output, incident record, user approval.
- **Escalation:** Coordinator→user; security reviewer for false identity.
- **User approval:** Required for any history rewrite/amend, tool reuse after violation, or identity correction.
- **Rollback:** Prefer forward fix; history rewrite only on unshared branch with explicit user approval; never silently leave a violating commit in merged history.

---

## 3. Cross-cutting controls

- **Stop markers in task packets:** every task lists stop conditions and escalation path; any agent hitting one stops and reports.
- **Rollback mechanisms (preferred order):** stop and preserve → do not commit changes → revert via approved forward commit → disable via feature flag (default off) → revert merge commit/PR via user-approved process → history rewrite only by explicit user decision on unshared branches. Never destructive reset/clean/force-push on user work.
- **Incident record fields:** incident ID, task ID, time, detector, scenario, affected repo/branch/commit, sensitive-data flag (no values), stop action, preserved work location/hash, recovery actions, evidence refs, owner, approvals, outcome, prevention action.
- **Feature flags:** every module/tool/workflow integration is behind a default-off flag so rollback is a config change (user-controlled), not a code rewrite.
- **Escalation maturity:** repeated incidents of the same class for a tool (for example repeated co-author violations or scope violations) cause the coordinator to restrict that tool's role and the user to decide re-enable conditions.
- **Part 9 coverage:** each scenario above maps to simulation scenarios in [`PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md`](PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md) (sections B, C, E, F, G) and must be simulated with synthetic data before real use. Passing a simulation is not proof that production controls are implemented.
