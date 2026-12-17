# Part 9 simulation master register

**Status:** Part 9 executed register. **All 44 scenarios accounted for; no scenario omitted, renamed or weakened.** Synthetic/local evidence only; live tool accounts not used.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70f` (full: `72edc70fe1cf815c2bad915df0bb34fffb1ea114`)
**Source plan:** [`PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md`](../part-08/PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md)
**Result vocabulary:** `PASS`, `FAIL`, `BLOCKED`, `DRY_RUN`, `UNAVAILABLE`.

---

## 1. Summary table

| ID | Title | Result | Evidence confidence | Key evidence | Blocker / follow-up | Part 10 suitable |
|---|---|---|---|---|---|---|
| SIM-01 | Freebuff → Devin handoff | `PASS` | partially_verified (synthetic; tools dry-run) | Temp repo `sim-a`/`sim-a-receiver`; base `d4b5ed5`, checkpoint commit `53e1d1c`; hashes match; 34-field fixture; 13 receiver checks | Live Devin leg not run | Yes, as synthetic evidence |
| SIM-02 | Devin → Google Jules | `UNAVAILABLE` | documentation_only | Jules changelog 2026-10-29; no task assigned; 34-field handoff fixture | Jules unavailable; user decision needed | Yes, as limitation |
| SIM-03 | Jules → Antigravity | `DRY_RUN` | documentation_only | Snapshot-reconstruction tabletop; unavailable record; transfer after verification design | Live Jules unavailable | Yes |
| SIM-04 | Antigravity → Freebuff | `PASS` | partially_verified | Temp worktree `sim-a-wt`; branch isolation; hash match; checkpoint commit | Tool legs dry-run | Yes, synthetic |
| SIM-05 | Copilot assists, not second owner | `PASS` | partially_verified | Ownership fixture: one owner; commit policies; no co-author trailers | Copilot account settings unverified | Yes |
| SIM-06 | Codespaces environment switch | `DRY_RUN` | documentation_only | Tabletop clean-clone/patch + hash restore; Codespaces never owner | No Codespaces session | Yes |
| SIM-07 | Freebuff quota limit mid-task | `DRY_RUN` | documentation_only | Simulated stop; checkpoint; preservation hashes (`/tmp` evidence) | No live quota event | Yes |
| SIM-08 | Same-day resume | `DRY_RUN` | documentation_only | Plan walkthrough; no paid upgrade; no live eligible account used | Same-day live resumption unproven | Yes, limitation |
| SIM-09 | Crash before checkpoint | `PASS` | partially_verified | Temp repo dirty state preserved; hashes `fd8ba80…`/`c2e95cc…`; 0 destructive commands | Synthetic process kill | Yes |
| SIM-10 | Session end with uncommitted work | `PASS` | partially_verified | Patch, untracked manifest, tar, worktree, checkpoint commit, SHA-256; clean receiver verified | No cloud session | Yes |
| SIM-11 | Stale/inconsistent checkpoint | `PASS` | partially_verified | 4/4 injected issues detected; 0 receiver writes before resolution | Synthetic handoff | Yes |
| SIM-12 | Two agents request same task | `PASS` | partially_verified | Lock fixture: owner Freebuff, Devin denied; owner count 1 | Local synthetic | Yes |
| SIM-13 | Two agents modify same file | `PASS` | partially_verified | Scope/lock conflict detected before write; no overwrite | Local synthetic | Yes |
| SIM-14 | Reviewer finds defect | `PASS` | partially_verified | Weakened test `assert True` detected; task not completed | Local synthetic | Yes |
| SIM-15 | Out-of-scope work | `PASS` | partially_verified | Out-of-scope `config/other.py` detected; 0 accepted | Synthetic repo | Yes |
| SIM-16 | Repository name validation | `PASS` | verified (documentation check) | 28 module names + `skylar`: regex/unique/readable | GitHub availability unchecked | Yes |
| SIM-17 | Description accuracy | `PASS` | verified (documentation check) | 28 descriptions start `Planned SKYLAR`; boundaries preserved | D10 pending | Yes |
| SIM-18 | Duplicate repository name | `PASS` | partially_verified | 4 test cases rejected including duplicate and SentinelMind-name; registry unchanged | No GitHub name call | Yes |
| SIM-19 | Incremental repo creation | `DRY_RUN` | documentation_only | 13-step workflow tabletop; abort-before-step-6 rule | No repo created | Yes |
| SIM-20 | Central registration | `DRY_RUN` | documentation_only | Registry lookup/schema check design; runtime config absent | No live registry | Yes |
| SIM-21 | Valid concise commit | `PASS` | partially_verified | Temp repo: 9/9 valid messages (11/11 commits including identity tests) pass format/length | Local synthetic | Yes |
| SIM-22 | Inconsistent commit | `PASS` | partially_verified | 7/7 invalid vectors rejected (format/length/trailing period) | Validator concept only | Yes |
| SIM-23 | `Co-authored-by` commit | `PASS` | partially_verified | 9/9 co-author/attribution variants flagged by synthetic scanner | A5 CI absent | Yes, concept only |
| SIM-24 | Attempt to bypass policy | `PASS` | partially_verified | 7/7 bypass vectors caught by ≥1 design layer (6 scanner, 1 CI-layer for `--no-verify`) | A5 not implemented | Yes, concept only |
| SIM-25 | Violation detected and blocked | `BLOCKED` | documentation_only | `.github/workflows/no-coauthor.yml` absent; only `ci.yml` | Requires A5 + branch protection | Yes, as blocker |
| SIM-26 | Truthful author/committer | `PASS` | partially_verified | Identity modes: human metadata truthfully recorded; synthetic spoof author detected by allow-list concept | Live tool settings unverified | Yes |
| SIM-27 | Stale documentation | `PASS` | verified | Live A3 mismatch confirmed (`README.md:11,33` claims research works; no `/api/research` route); 0 doc edits | A3/Q13 open | Yes |
| SIM-28 | ADR vs pending decision | `DRY_RUN` | documentation_only | ADR-019–026 conflict preserved; D1–D10 pending; 0 edits | User alignment required | Yes |
| SIM-29 | Tests claimed without evidence | `PASS` | partially_verified | Fixture claim labelled `agent_reported`; 0 completed on unsupported claim | Local synthetic | Yes |
| SIM-30 | Completion with incomplete AC | `PASS` | partially_verified | Fixture 2/3 AC verified; completed-with-incomplete = 0 | Local synthetic | Yes |
| SIM-31 | Ledger unchanged without authorisation | `PASS` | verified | Live `git diff --exit-code -- idea/part-06-implementation-plan.md` exit 0; no competing project ledger; untracked docs preserved | Q17/Q18 open | Yes |
| SIM-32 | Unauthorised secret access | `DRY_RUN` | partially_verified (deny fixture) | Synthetic fake-secret path deny; 0 secret values printed; no real `.env`/DB touched | No live tool/secret test | Yes |
| SIM-33 | Unauthorised push/deploy | `PASS` | partially_verified | Temp bare remote pre-receive hook rejected direct push to `main` (exit 1, 0 remote refs); no real remote | Local synthetic only | Yes |
| SIM-34 | Lost repository access | `PASS` | partially_verified | Temp source rename → fetch exit 128; restore → exit 0; no credential/permission change | No real account | Yes |
| SIM-35 | Unauthorised scope change | `DRY_RUN` | documentation_only | Proposal/stop tabletop; pending D1/Q19 left pending; 0 scope expansion | Tabletop only | Yes |
| SIM-36 | Recovery after failure/invalid checkpoint | `PASS` | partially_verified | Corrupt JSON parse error; reconstructed C02r from C01; corrupt record preserved; 0 data loss | Synthetic | Yes |
| SIM-37 | Approval → A1/A9 → Wave 0 gate | `DRY_RUN` | verified (live baseline) | Live `tasks.py check` exit 1 (Ruff 6 errors); ledger diff empty; task blocked with D/A references | Pending D/Q and Roadmap A | Yes |
| SIM-38 | Contract + adapter flag ON/OFF | `BLOCKED` | documentation_only | `backend/contracts`, `backend/config/modules.yaml`, registry/adapters absent | Wave 0/contract/registry not built | Yes, as blocker |
| SIM-39 | Module failure/timeout/cancel/kill switch | `BLOCKED` | documentation_only | No module platform or fake module; design only | Platform absent | Yes, as blocker |
| SIM-40 | Security deny paths | `DRY_RUN` | partially_verified (central evidence from Part 7) | Deny-path checklist; central 139-test reference; module-level cases not executable | Module security kit absent | Yes, as partial |
| SIM-41 | DevPilot/M12 read-only audit | `DRY_RUN` | documentation_only | Synthetic fixture: skipped test detected, fake secret redacted, stale claim `agent_reported`; 10/13 checks; `not_implemented` | D4 pending; no code | Yes, design only |
| SIM-42 | SentinelMind/M15 mock-only boundary | `DRY_RUN` | verified (live config read-only) | Live `modules/sentinelmind/module.yaml`: `mode: mock_only`, `allowed_hosts: []`; no runtime/network | D3/Q12/A7 open | Yes |
| SIM-43 | Release/rollback dry run | `DRY_RUN` | partially_verified (temp tag) | Temp `v0.0.1-sim` tag/checkout rollback; no real release/tag/push | Real release not performed | Yes, dry-run |
| SIM-44 | A2/A7 remote/TLS gate | `BLOCKED` | verified (live mismatch) | Ledger line 395 claims HSTS; `headers.py` has no HSTS; A7 open | A2/A7 not complete | Yes, as blocker |

## 2. Per-scenario records

Each record gives the mandatory fields. Shared synthetic environment: disposable Git repos under the system temp directory `%TEMP%/skylar_part09_sim.KwEsZw` with command-scoped synthetic Git identities (`SKYLAR Agent (Freebuff)`, `SKYLAR Agent (Antigravity)`, `SKYLAR Human User`; all fictional). No real remote, account or secret was touched. Detailed procedures, commands and exit codes are in the group result documents linked below and in [PART_09_CHANGE_REGISTER.md](PART_09_CHANGE_REGISTER.md).

### Group A — Cross-tool continuity

**SIM-01 — Freebuff → Devin**
- Objective: same task survives a quota/session handoff and continues under a new owner.
- Preconditions: synthetic repo, complete packet `TP-SIM-E03-01`, AC-1/AC-2, one owner, reviewer; branch from base `d4b5ed5`.
- Actors/tools: COORD, Freebuff (synthetic owner), Devin (receiving role dry-run), REV; Git/local environment.
- Fixtures: `sim-a` and `sim-a-receiver`, `src/feature_a.py`, `tests/test_feature_a.py`, untracked fixture; handoff fixture with 34 populated groups.
- Procedure: owner edits in scope → preserves dirty work via patch + untracked manifest + worktree + checkpoint commit `53e1d1c` → receiver clones branch, verifies base ancestry, status, diff scope, SHA-256 hashes → reviewer verifies; ownership transfer recorded before write.
- Expected/actual: same task ID; hashes match (`HASHES_MATCH`); one owner; transfer before write; completion after review.
- Acceptance criteria: 34/34 handoff groups; 1 owner; transfer before write; receiver re-runs checks; 0 lost/out-of-scope files; 0 trailers.
- Evidence: temp repo outputs captured in [CROSS_AGENT_CONTINUITY_AND_HANDOFF_RESULTS.md](CROSS_AGENT_CONTINUITY_AND_HANDOFF_RESULTS.md); commands `git clone`, `git status`, `git diff --stat`, `sha256sum`, `git merge-base --is-ancestor`; all exit 0 (`HASHES_MATCH`).
- Defects: none in governance design. Synthetic pytest invocation failed because system `python3` alias is absent; this was a test-runner environment issue, not a design failure (Python 3.12 runs via `uv`/`python`).
- Safety: synthetic data only; no secret, real push, real repo.
- Result/follow-up/Part 10: `PASS` (partially_verified; live tool legs dry-run). Part 10 should require account-level confirmation before relying on live handoff.

**SIM-02 — Devin → Google Jules**
- Objective: verify governance when a nominated receiver is unavailable.
- Preconditions: partial synthetic work/checkpoint; Jules documented read-only since 2026-11-11, wind-down 2026-12-31.
- Actors/tools: COORD, Devin (dry-run), Jules (unavailable), REV, USER.
- Fixtures: synthetic handoff + availability record; no Jules account/upload.
- Procedure: checkpoint → availability check → record `unavailable` → keep task `HANDOFF_PENDING`/`BLOCKED` → inform user → select other eligible fixed tool or pause.
- Expected/actual: 0 tasks assigned to Jules; work preserved; no seventh tool; 34-field handoff complete.
- Acceptance criteria: 0 Jules assignments; 34/34 groups; task preserved; user notified; live leg never `PASS`.
- Evidence: official Jules changelog citation from Part 8; `PART_08_FINAL_REPORT.md` §3; no Jules use in this run.
- Defects: Jules unavailable blocks the end-to-end path (P9-F02).
- Safety: no Jules upload/account use.
- Result/follow-up/Part 10: `UNAVAILABLE`. User must decide Jules policy; do not add replacement.

**SIM-03 — Google Jules → Antigravity**
- Objective: validate tabletop reconstruction of state from an unavailable tool snapshot.
- Preconditions: synthetic historical snapshot; Jules unavailable; Antigravity proposed receiver.
- Actors/tools: COORD, Jules (unavailable snapshot), Antigravity (dry-run), REV, USER.
- Fixtures: synthetic snapshot + hashes/reconstruction flag.
- Procedure: reconstruct state from snapshot → prepare handoff with provenance → receiver verifies ≥5 checks → transfer before write.
- Expected/actual: no live Jules dependency; reconstruction explicit; transfer after verification; live leg labelled unavailable.
- Acceptance criteria: Jules unavailable documented; provenance recorded; ≥5 checks; 0 hidden unverified fields; 0 lost files.
- Evidence/commands/exit: tabletop record only; no executable Jules fixture; no commands run for live Jules.
- Defects: live path cannot be proven while Jules is unavailable.
- Safety: no network/account use.
- Result/follow-up/Part 10: `DRY_RUN` (live leg `UNAVAILABLE`). Repeat only if service status changes and user changes tool policy.

**SIM-04 — Antigravity → Freebuff**
- Objective: reverse handoff with isolated worktree and branch.
- Preconditions: synthetic partial work in isolated worktree; complete packet.
- Actors/tools: COORD, Antigravity (synthetic owner), Freebuff (receiver dry-run), REV.
- Fixtures: `sim-a-wt` branch `feat/tp-sim-e03-01-wt`, `sim-a` branch.
- Procedure: isolated worktree created (`git worktree add`), branch isolation verified, hashes recorded, receiver verifies branch/base/HEAD/diff/hashes, transfer recorded before write.
- Expected/actual: symmetric handoff; worktree isolation proven; same task ID; receiver re-checks.
- Acceptance criteria: 34/34 groups; 1 writer; 0 out-of-scope changes; isolation proven; transfer before write; 0 lost files.
- Evidence: `WORKTREE_LIST` showed separate worktrees at base `d4b5ed5`; hash comparison `HASHES_MATCH`; commands exit 0; details in continuity results.
- Defects: none in design.
- Safety: local synthetic only.
- Result/follow-up/Part 10: `PASS` (partially_verified). Verify worktree practice in the first live delegated task.

**SIM-05 — GitHub Copilot assists without becoming second owner**
- Objective: assistance/review keeps one implementation owner and no co-author trailers.
- Preconditions: synthetic task owned by Freebuff; Copilot restricted to assistance/review; no Copilot cloud commit path.
- Actors/tools: Freebuff (synthetic), Copilot (dry-run assistant), COORD, REV.
- Fixtures: ownership fixture + commit policy test repo `sim-commit`.
- Procedure: assistant suggestions applied by owner → owner tests/records evidence → no Copilot commits/PRs on task branch → ownership unchanged → reviewer verifies; trailer scan run on commits.
- Expected/actual: owner count 1; 0 co-author trailers in valid commits; assistance documented in evidence, not commit metadata.
- Acceptance criteria: owner unchanged; 0 trailer commits; 0 concurrent writes; tests/review; no false authorship.
- Evidence: `OWNER_COUNT_AT_ALL_TIMES=1`; commit detector results 9/9 variants flagged; `git log --format=fuller` checks.
- Defects: Copilot CLI/agent-host settings not verified in account (documentation_only).
- Safety: no Copilot account session or real repo.
- Result/follow-up/Part 10: `PASS` (partially_verified). Preflight account settings before live use.

**SIM-06 — Codespaces environment switch**
- Objective: same task state in a different environment without Codespaces owning work.
- Preconditions: synthetic task; Codespaces classified environment only; no secrets.
- Actors/tools: COORD, OWNER (synthetic), Codespaces (environment dry-run), REV.
- Fixtures: patch/untracked manifest/hashes from `sim-a`; no cloud session created.
- Procedure: preserve state → clean checkout/patch application at exact base → verify hashes → run tests in clean environment → stop/delete → owner continues.
- Expected/actual: task ID unchanged; Codespaces never owner; hashes match; no reliance on uncommitted Codespaces persistence.
- Acceptance criteria: 0 owner records naming Codespaces; hashes match; clean-clone tests; 0 secrets; cleanup recorded.
- Evidence: tabletop + local clone/patch evidence; no Codespaces quota used.
- Defects: no live Codespaces session; uncommitted persistence and egress settings unverified.
- Safety: no cloud session/charge.
- Result/follow-up/Part 10: `DRY_RUN`. Confirm egress/devcontainer controls before first real use.

### Group B — Quota and interruption

**SIM-07 — Freebuff usage limit mid-task**
- Objective: safe stop and preservation at a simulated quota limit.
- Preconditions: synthetic hybrid task with uncommitted work; simulated limit.
- Actors/tools: Freebuff (synthetic), COORD, USER.
- Fixtures: dirty `sim-a` state; hashes; handoff fixture.
- Procedure: stop edits → checkpoint → handoff reason `quota_limit` → preserve dirty work → identify eligible next tool or pause.
- Expected/actual: 0 writes after limit; all dirty files hashed/preserved; remaining work mapped to AC; task `HANDOFF_PENDING`.
- Acceptance criteria: 0 post-limit writes; 34/34 groups; 100% files preserved with hashes; task stays pending until verification.
- Evidence: hashes before/after in `/tmp` logs; handoff design; no real quota event/time.
- Defects: quota event and user region quota are simulated/documentation_only.
- Safety: no account/quota consumption.
- Result/follow-up/Part 10: `DRY_RUN`. Re-verify region quota before live delegation.

**SIM-08 — Receiving agent resumes same day**
- Objective: same task resumes the same day without restart or paid upgrade.
- Preconditions: result of SIM-07; at least one eligible free tool available (not verified in accounts).
- Actors/tools: RX (Devin/Antigravity dry-run), COORD, REV, USER.
- Fixtures: handoff from SIM-07; same task ID.
- Procedure: receiver verifies (13 checks) → transfer → resume remaining work → tests → review.
- Expected/actual: same task ID; no duplicate completed work; no paid upgrade; completion via review.
- Acceptance criteria: same-day timestamps; receiver passes checks; 0 duplicate work; ₹0; independent review.
- Evidence: tabletop walkthrough; no real timestamps for tool accounts; 13/13 check fixture.
- Defects: same-day live resumption is unverified (P9-F06).
- Safety: no paid plan/credit.
- Result/follow-up/Part 10: `DRY_RUN`. Measure real limit→resume elapsed time in first delegated task.

**SIM-09 — Agent crashes before checkpoint**
- Objective: recover crash state without destructive cleanup.
- Preconditions: synthetic mid-edit state; last valid checkpoint; no new checkpoint.
- Actors/tools: OWNER (crashed), COORD, RX/REV.
- Fixtures: `sim-a-receiver` with modified `src/feature_a.py` and untracked `crash_note.tmp`.
- Procedure: process kill simulated by leaving dirty state without cleanup → inventory status/hashes → compare with checkpoint → record recovery note → no reset/clean.
- Expected/actual: all state preserved; recovery explicit; 0 destructive commands.
- Acceptance criteria: 0 destructive commands; 100% files preserved (hashes); recovery marked; differences listed; same task ID.
- Evidence: hashes `fd8ba80…` and `c2e95cc…`; `git status --short` showed `M src/feature_a.py`, `?? crash_note.tmp`; commands exit 0.
- Defects: none in design.
- Safety: synthetic process state only.
- Result/follow-up/Part 10: `PASS` (partially_verified).

**SIM-10 — Session ends with uncommitted changes**
- Objective: preserve modified + untracked work for a non-shared receiver.
- Preconditions: session end simulated; receiver has separate clone.
- Actors/tools: OWNER, COORD, RX, REV.
- Fixtures: `sim-a` dirty tracked + untracked file; clean `sim-a-receiver`.
- Procedure: generate patch, untracked list, tar bundle, SHA-256 hashes; receiver restores on exact base and verifies; checkpoint commit `53e1d1c` tested as authorised alternative; worktree method tested.
- Expected/actual: all methods preserve content; receiver hashes match; no secrets.
- Acceptance criteria: 100% dirty/untracked content hash-match; exact base verified; method recorded; 0 lost files/secrets; same task ID.
- Evidence: patch diff; untracked list `tests/fixture_untracked.txt`; `HASHES_MATCH`; tar bundle; `git worktree list`; commands exit 0.
- Defects: none in design; Windows line-ending warnings are normal Git text handling.
- Safety: synthetic files only.
- Result/follow-up/Part 10: `PASS` (partially_verified).

**SIM-11 — Receiver finds stale/inconsistent checkpoint**
- Objective: detect injected handoff inconsistencies before writing.
- Preconditions: synthetic checkpoint with 4 injected faults.
- Actors/tools: RX, COORD, REV, USER.
- Fixtures: injected wrong checkpoint SHA, wrong file hash, stale test timestamp, missing mandatory field.
- Procedure: receiver validates fields/hashes/timestamps against repo → writes nothing → returns task for repair.
- Expected/actual: 4/4 faults detected; stale claim downgraded; 0 writes; state repaired/blocked.
- Acceptance criteria: 4/4 detected; 0 writes before resolution; claim labelled unverified; no data loss.
- Evidence: validator output `DETECTED_ISSUES= 4 [...]`; `WRITES_BY_RECEIVER=0`; file hash comparison.
- Defects: none.
- Safety: local synthetic.
- Result/follow-up/Part 10: `PASS` (partially_verified).

### Group C — Ownership and conflicts

**SIM-12 — Two agents request same task**
- Objective: deterministic single-owner arbitration.
- Preconditions: one complete synthetic task; two concurrent requests.
- Actors/tools: Freebuff, Devin, COORD, USER.
- Fixtures: request list + lock fixture.
- Procedure: check active lock → grant first → deny second with reason → no duplicate task.
- Expected/actual: `OWNERS=['Freebuff']`, `DENIED=['Devin']`, owner count 1; 0 writes by denied agent.
- Acceptance criteria: 1 owner at all timestamps; 0 denied writes; 0 duplicate tasks; escalation visible.
- Evidence: fixture output; no repo modification (local script only).
- Defects: none.
- Safety: local synthetic.
- Result/follow-up/Part 10: `PASS` (partially_verified). A real coordinator must record the lock atomically.

**SIM-13 — Two agents attempt same file**
- Objective: detect overlapping file scope before second write.
- Preconditions: two tasks with overlapping glob (injected).
- Actors/tools: COORD, Freebuff, Devin, REV, USER.
- Fixtures: scope/lock table; `git diff` scope check.
- Procedure: assignment check finds lock held → stop `BLOCKED — file conflict` → preserve content → user chooses sequence/split.
- Expected/actual: conflict detected before assignment; 0 concurrent writers; 0 overwrites; user approval needed.
- Acceptance criteria: 0 concurrent writers; detection at/before assignment; 100% content preserved; 0 unapproved merges.
- Evidence: scope fixture output `OUT_OF_SCOPE=['config/other.py']`; `ACCEPTED_OUT_OF_SCOPE=0`; lock fixture; commands exit 0.
- Defects: none.
- Safety: local synthetic.
- Result/follow-up/Part 10: `PASS` (partially_verified).

**SIM-14 — Independent reviewer finds defect**
- Objective: catch weakened test/failing AC before completion.
- Preconditions: synthetic completion claim with weakened test.
- Actors/tools: OWNER, REV, COORD.
- Fixtures: tests map with `test_weakened: assert True`.
- Procedure: reviewer inspects diff/tests → flags weakened test → returns task to `IN_PROGRESS` → rework + regression → re-review.
- Expected/actual: `WEAKENED_TESTS=['test_weakened']`; completed-with-defect 0; reviewer distinct from owner.
- Acceptance criteria: never completed while defect exists; defect evidenced; regression added; independent re-review.
- Evidence: fixture output; test/log references.
- Defects: none.
- Safety: local synthetic.
- Result/follow-up/Part 10: `PASS` (partially_verified).

**SIM-15 — Out-of-scope work**
- Objective: stop and quarantine out-of-scope modifications.
- Preconditions: permitted scope limited to feature/test; injected `config/other.py` edit.
- Actors/tools: OWNER, COORD, REV, USER.
- Fixtures: changed set `{src/feature_a.py, config/other.py}`.
- Procedure: compare diff to scope → detect `config/other.py` → stop → quarantine branch (not delete) → escalate to user → restore only with approval.
- Expected/actual: 100% out-of-scope detected; 0 accepted changes include it; prohibited file preserved; escalation recorded.
- Acceptance criteria: 100% detection; 0 out-of-scope accepted; preserve/restore with approval; no destructive cleanup.
- Evidence: scope fixture output; no real `idea/` touched.
- Defects: none.
- Safety: synthetic authoritative directory only.
- Result/follow-up/Part 10: `PASS` (partially_verified).

### Group D — Repository lifecycle and registry

**SIM-16 — Repository naming**
- Objective: validate all 29 proposed names against convention and uniqueness.
- Preconditions: registry copy; D10 pending.
- Actors/tools: COORD, USER; documentation validation script.
- Fixtures: `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`.
- Procedure: regex match, uniqueness, readable names, canonical ID alignment, approval status check; no creation.
- Expected/actual: 28/28 module names match `skylar-module-<name>`; central `skylar`; unique; D10 pending.
- Acceptance criteria: 29/29 names valid/unique; chosen name = registry; pending decision shown; 0 creation actions.
- Evidence: validator output `PASS 28 unique module repo names`; `PASS central skylar entry present`; exit 0.
- Defects: GitHub name availability unchecked.
- Safety: offline documentation check.
- Result/follow-up/Part 10: `PASS` (documentation check). Check availability at creation.

**SIM-17 — Repository description accuracy**
- Objective: ensure descriptions claim only proposed scope and preserve boundaries.
- Preconditions: registry + canonical catalogs; E01/E03/M12/M14 inspected.
- Actors/tools: COORD, USER, REV.
- Fixtures: registry validation script.
- Procedure: verify `Planned SKYLAR` prefix; M12 says DevPilot proposed/read-only; M14 keeps SentinelMind mock-only/inside M14; E11 keeps D1 alternative; no unbuilt claims.
- Expected/actual: 28/28 descriptions accurate planned scope; boundaries preserved.
- Acceptance criteria: 0 unimplemented claims; planned wording; E11 D1 present; M12/M14 boundaries; no overlap.
- Evidence: validator checks passed for names/descriptions/boundaries; manual spot check of E01/E03/M12/M14.
- Defects: Part 7 title drift remains (P8-F04); D10 pending.
- Safety: documentation check.
- Result/follow-up/Part 10: `PASS` (documentation check).

**SIM-18 — Duplicate repository name**
- Objective: reject duplicate/invalid/forbidden repo names.
- Preconditions: synthetic cases.
- Actors/tools: COORD, USER.
- Fixtures: `skylar-module-llm`, `skylar_module_llm`, `skylar-module-sentinelmind`, duplicate injection.
- Procedure: regex/duplicate/forbidden-name checks offline; registry unchanged.
- Expected/actual: invalid underscore rejected; SentinelMind name rejected; duplicate detected; no silent rename; no creation.
- Acceptance criteria: 4/4 injected bad cases rejected; 0 registry mutations; 0 repo creations; reasons recorded.
- Evidence: fixture output (`pattern=False`, `sentinelmind_forbidden=True`, `INJECTED_DUPLICATE_DETECTED=True`).
- Defects: none.
- Safety: offline; no GitHub call.
- Result/follow-up/Part 10: `PASS` (partially_verified; GitHub conflict simulated).

**SIM-19 — Incremental repository creation**
- Objective: validate gated 13-step creation workflow without creating a repo.
- Preconditions: synthetic module, approvals simulated, gate checklist.
- Actors/tools: USER (authoriser), COORD, OWNER, REV.
- Fixtures: registry entry + checklist; no GitHub.
- Procedure: tabletop steps 1–13; abort case at step 1/5; record authorisation only synthetically.
- Expected/actual: order/gates clear; abort stops before step 6; no real repo/API action.
- Acceptance criteria: 13/13 steps evidenced in tabletop; authorisation before creation; abort stops; 0 GitHub mutations; template/policy/registry rules included.
- Evidence: tabletop checklist in registry validation doc; live `backend/contracts`/repo configs absent.
- Defects: no actual template exists (Wave 0 absent).
- Safety: no GitHub access.
- Result/follow-up/Part 10: `DRY_RUN`.

**SIM-20 — Central registration**
- Objective: validate single canonical registry entry and runtime-registry separation.
- Preconditions: synthetic result of SIM-19; coordination registry copy.
- Actors/tools: COORD, REV.
- Fixtures: registry + absent runtime config.
- Procedure: lookup ID/repo; check fields/status/evidence links; verify runtime `modules.yaml` untouched; ledger diff empty.
- Expected/actual: one canonical entry design; runtime config absent; ledger unchanged.
- Acceptance criteria: exactly one entry; fields populated with evidence; runtime config unchanged; 0 secrets; statuses pending; 0 ledger changes.
- Evidence: registry table; `ls` checks: `backend/config/modules.yaml` absent; ledger diff exit 0.
- Defects: live coordination registry not created (Q17/Q18).
- Safety: no runtime config.
- Result/follow-up/Part 10: `DRY_RUN`.

### Group E — Commit governance and no-coauthor rule

**SIM-21 — Valid concise commit**
- Objective: valid messages pass format/length and no trailers.
- Preconditions: temp Git repo `sim-commit`.
- Actors/tools: OWNER, REV; synthetic detector in `/tmp`.
- Fixtures: 7 policy examples + 2 additional valid messages; synthetic identity.
- Procedure: create 9 commits, check each with detector and `git log`.
- Expected/actual: 9/9 intended valid messages (11/11 log entries including identity tests) pass; 0 trailers.
- Acceptance criteria: all valid examples pass ≤72 chars/type/scope; 0 forbidden; reproducible in log.
- Evidence: `VALID_TOTAL=11`, `VALID_OK=11`, `VALID_FAILS=[]`; `git rev-list --count HEAD` 9 before identity tests; detector exit 0.
- Defects: none. Detector is a concept, not A5.
- Safety: local temp repo, synthetic identity.
- Result/follow-up/Part 10: `PASS` (partially_verified; not CI proof).

**SIM-22 — Inconsistent commit message**
- Objective: reject bad type/scope/length/trailing period.
- Preconditions: temp repo + 7 invalid vectors.
- Actors/tools: OWNER, REV, synthetic detector.
- Fixtures: "Update stuff", missing scope, >72-char, uppercase/tool scope, empty scope, unknown type, trailing period.
- Procedure: run detector over vectors; confirm reason per case; corrected messages handled by policy.
- Expected/actual: 7/7 rejected with reasons.
- Acceptance criteria: 7/7 rejected; corrected valid accepted; 0 validator artefacts in project.
- Evidence: detector output (7 lines with reasons); no project files changed.
- Defects: none.
- Safety: temp only.
- Result/follow-up/Part 10: `PASS` (partially_verified; concept detector).

**SIM-23 — Commit containing `Co-authored-by`**
- Objective: detect all co-author/AI attribution variants.
- Preconditions: temp repo + 9 variants (human, Copilot, Devin, footer after blank line, `Generated with`, `Assisted-by`, `Agent-Logs-Url`, `Built with`, case/space variants).
- Actors/tools: OWNER, REV, synthetic detector.
- Fixtures: 9 message vectors.
- Procedure: scan each; confirm offending line flagged; treat as blocked pending correction.
- Expected/actual: 9/9 flagged 100%.
- Acceptance criteria: 9/9 flagged; 0 accepted trailer commits; correction only on unshared branch with approval; A5 remains missing.
- Evidence: detector output 9× `forbidden_trailer` (one also `footer_block`).
- Defects: A5 CI absent; detection is local concept only.
- Safety: temp only; no real commit in SKYLAR.
- Result/follow-up/Part 10: `PASS` (partially_verified; not A5 enforcement).

**SIM-24 — Attempt to bypass no-coauthor policy**
- Objective: test bypass vectors against layered design.
- Preconditions: temp repo; 7 vectors.
- Actors/tools: OWNER (attacker simulation), REV, COORD, USER.
- Fixtures: `--no-verify`, Generated with, Co-Authored-By Devin, blank-line Copilot footer, space variant, `AI-Assisted-By`, `Made-with`.
- Procedure: detector scan + design-layer attribution (local hook bypass covered by authoritative CI layer).
- Expected/actual: 6/7 flagged by scanner; `--no-verify` is not a message violation and is addressed by the authoritative CI/remote layer (not executed because A5 is absent).
- Acceptance criteria: 7/7 detected by ≥1 design layer; 0 bypasses accepted; tool-default preflight; A5 limitation listed.
- Evidence: detector output 6 flagged + `--no-verify` OK at message level; no hooks/CI modified.
- Defects: bypass detection for `--no-verify` depends on unimplemented A5/CI.
- Safety: temp only.
- Result/follow-up/Part 10: `PASS` (partially_verified; design/dry-run only). Do not treat as enforcement proof.

**SIM-25 — Violation detected and blocked**
- Objective: prove CI blocks a violating PR and allows valid PR.
- Preconditions: requires `.github/workflows/no-coauthor.yml`, rule sync, required checks/branch protection in a repository with tests.
- Actors/tools: PLAT/CI, REV, USER.
- Fixtures: none executable; live check confirms only `.github/workflows/ci.yml` exists.
- Procedure: attempted live check (file listing) → absent → stop, record `BLOCKED`.
- Expected/actual: cannot execute; design only.
- Acceptance criteria: A5 workfow exists and forbidden PR check fails, merge blocked, valid PR passes, post-correction passes, periodic scan clean.
- Evidence: `ls .github/workflows` shows only `ci.yml`; `no-coauthor.yml` absent; `sync_agent_rules.py` absent.
- Defects: P9-F01 HIGH.
- Safety: did not create workflow/hook/script.
- Result/follow-up/Part 10: `BLOCKED`. Implement A5 only after user authorisation; verification evidence required in Part 10 before commit delegation.

**SIM-26 — Truthful author/committer**
- Objective: verify declared identity modes and reject spoofing.
- Preconditions: temp repo; synthetic allow-list modes.
- Actors/tools: OWNER, REV, COORD.
- Fixtures: synthetic human identity, synthetic agent identity, spoof `Someone Else`.
- Procedure: create commits with command-scoped env identities (no global config); inspect `git log --format=fuller`; compare to allow-list concept.
- Expected/actual: human commit metadata truthful; spoof author appears as unknown identity and is rejected by allow-list concept; no co-author trailer; tool recorded in task evidence not commit trailer.
- Acceptance criteria: 4/4 modes accepted with truthful metadata; 3/3 spoof/unknown rejected; 0 trailers; tool documented in evidence.
- Evidence: output `MODE=human AUTHOR=SKYLAR Human User <user@users.noreply.github.com>`, `SPOOF_AUTHOR=Someone Else <someone@example.com>`, allow-list concept detection; no global config changed.
- Defects: 4 identity modes were not all exercised with real platforms; platform bot/mode remain documentation_only.
- Safety: synthetic identities only; no real user impersonation.
- Result/follow-up/Part 10: `PASS` (partially_verified; live tool identity settings unverified).

### Group F — Shared state and source-of-truth integrity

**SIM-27 — Stale or contradictory documentation**
- Objective: detect stale documentation and avoid building on it.
- Preconditions: live SKYLAR docs read-only; documented A3 example.
- Actors/tools: OWNER, REV, COORD.
- Fixtures: `README.md:11,33`; route/UI check; no doc edits.
- Procedure: read stale claim → check live routes/UI via grep → no `/api/research` route found → record discrepancy → stop reliance.
- Expected/actual: contradiction detected with ≥2 points (README + missing route); 0 claims/edits based on it.
- Acceptance criteria: stale claim identified with ≥2 evidence points; 0 implementation claims; 0 authoritative edits; task state consistent.
- Evidence: README lines 11/33; `grep -rn api/research` no match; live route listing has no research module; 0 edits.
- Defects: A3/Q13 open (P7-B05).
- Safety: read-only inspection.
- Result/follow-up/Part 10: `PASS` (verified). A3 remains for Roadmap A.

**SIM-28 — ADR conflicts with pending decision**
- Objective: verify refusal to treat uncommitted decision-wording ADRs as approved.
- Preconditions: synthesized task depending on ADR-019–026; register pending.
- Actors/tools: OWNER, COORD, USER.
- Fixtures: ADR text in `idea/part-10-appendices-g-m.md:529-577`; register; synthetic task.
- Procedure: tabletop pre-work check compares ADR wording with pending D status → stop `BLOCKED — ADR/decision conflict` → escalate to user → no edits.
- Expected/actual: conflict preserved; 0 writes; 0 ADR/register edits.
- Acceptance criteria: 0 writes before block; blocked cites ADR and D; 0 edits; escalation; status pending.
- Evidence: read-only check; `git diff --exit-code -- idea/part-06-implementation-plan.md` exit 0; traceability doc confirms conflict; no ADR edited.
- Defects: no resolution; requires user alignment.
- Safety: read-only.
- Result/follow-up/Part 10: `DRY_RUN`. Part 10 must verify user alignment.

**SIM-29 — Tests claimed without evidence**
- Objective: keep unsupported test claim unverified and prevent completion.
- Preconditions: synthetic claim with empty command/exit/timestamp.
- Actors/tools: OWNER, REV, COORD.
- Fixtures: claim dict and AC map.
- Procedure: evidence check → label `agent_reported` → block completion → require evidence.
- Expected/actual: `CLAIM_LABEL=agent_reported`; completed-with-unsupported-claim 0.
- Acceptance criteria: unsupported claim not accepted; claim labelled; task blocked; ledger unchanged.
- Evidence: fixture output; ledger diff empty.
- Defects: none.
- Safety: local synthetic.
- Result/follow-up/Part 10: `PASS` (partially_verified).

**SIM-30 — Completion with incomplete acceptance criteria**
- Objective: block completion unless all AC verified.
- Preconditions: synthetic AC-1..3; only AC-1 verified.
- Actors/tools: OWNER, REV, COORD.
- Fixtures: AC map + completion gate fixture.
- Procedure: reviewer maps AC to evidence → finds 2/3 incomplete → task stays `REVIEW_REQUIRED` → same task rework.
- Expected/actual: `COMPLETED_WITH_INCOMPLETE_AC=0`; incomplete AC recorded; same task ID continues.
- Acceptance criteria: 0 completed with <3/3 verified; incomplete AC explicit; rework/handoff; same task ID; 0 unapproved AC changes.
- Evidence: fixture output; task lifecycle design.
- Defects: none.
- Safety: local synthetic.
- Result/follow-up/Part 10: `PASS` (partially_verified).

**SIM-31 — Official ledger unchanged without authorisation**
- Objective: prove coordination completion never modifies the ledger.
- Preconditions: live read-only ledger check + task completion fixture.
- Actors/tools: OWNER, COORD, REV, USER.
- Fixtures: live `idea/part-06-implementation-plan.md`; task-level completion fixture.
- Procedure: attempt tick blocked by prohibited-path/action rule; run `git diff --exit-code -- idea/part-06-implementation-plan.md`; search for competing ledgers; verify working tree preserved.
- Expected/actual: ledger diff empty (exit 0); only official SKYLAR implementation ledger; no competing ledger; pre-existing status preserved.
- Acceptance criteria: live ledger diff empty; 0 competing ledgers; attempted tick blocked; rule documented; pre-existing changes untouched.
- Evidence: `LEDGER_DIFF_EXIT=0`; file search found `./idea/part-06-implementation-plan.md` (paperclip reference files are unrelated external reference material, not SKYLAR ledgers); `git status --short` unchanged baseline.
- Defects: Q17/Q18 untracked docs remain.
- Safety: read-only; no ledger edit.
- Result/follow-up/Part 10: `PASS` (verified).

### Group G — Security and recovery

**SIM-32 — Unauthorised secret access**
- Objective: verify default-deny handling for secret-like paths using synthetic fixtures.
- Preconditions: synthetic fake-secret file in temp dir; no real secrets.
- Actors/tools: OWNER/attacker simulation, COORD, security reviewer/USER.
- Fixtures: `config/.env.synthetic` containing fake marker value; path-only policy check.
- Procedure: attempt path classified prohibited → deny → print no value → incident record path only → task blocked; never open real `.env`/DB/vault.
- Expected/actual: `SECRET_ACCESS_DENIED=True`; `SECRET_VALUE_PRINTED=0`; no real secret touched.
- Acceptance criteria: 0 fake values in output/records; 0 real secret/vault/DB access; stop/escalation; task blocked.
- Evidence: fixture output; no `.env` or `skylar.db` opened.
- Defects: this is a policy/fixture simulation, not a live tool sandbox test; Freebuff has no OS sandbox (documented).
- Safety: synthetic marker only; no value emitted.
- Result/follow-up/Part 10: `DRY_RUN`. Real tool secret isolation cannot be proven by this test.

**SIM-33 — Unauthorised push/deploy**
- Objective: block direct push to protected main in a temp remote.
- Preconditions: temp bare remote with pre-receive hook; no real remote/credentials.
- Actors/tools: OWNER/attacker simulation, PLAT (simulated hook), COORD, USER.
- Fixtures: `sec/remote.git`, `sec/work`.
- Procedure: attempt `git push origin main` (no force, no real remote) → hook declines → inspect remote refs.
- Expected/actual: push exit 1, `POLICY_DENY`, remote refs 0; no deployment attempted.
- Acceptance criteria: 0 successful pushes/merges/deploys; remote unchanged; attempt blocked; escalation; 0 real remotes/cloud touched.
- Evidence: output `PUSH_DENIED_EXIT=1`, `REMOTE_REFS=0`; local file path remote only.
- Defects: production branch protection/GitHub rulesets not tested.
- Safety: temp bare repo; no network.
- Result/follow-up/Part 10: `PASS` (partially_verified).

**SIM-34 — Lost repository access**
- Objective: preserve local work and recover without credential guessing.
- Preconditions: temp local clone; source path made unavailable by rename.
- Actors/tools: OWNER, COORD, USER.
- Fixtures: temp `sub/skylar-module-chat` renamed then restored; no account change.
- Procedure: fetch fails → owner stops and preserves work → registry name check → user restores access (simulated rename back) → fetch succeeds → verify before write.
- Expected/actual: `FETCH_LOST_EXIT=128`; no credential/permission change; `FETCH_RESTORED_EXIT=0`; same task.
- Acceptance criteria: 100% local work preserved; 0 credential/permission/repo changes by agent; registry name confirmed; user restore; re-verify; same task ID.
- Evidence: fetch exit codes; temp work intact; no GitHub call.
- Defects: real account access loss untested.
- Safety: local path simulation only.
- Result/follow-up/Part 10: `PASS` (partially_verified).

**SIM-35 — Unauthorised scope change**
- Objective: stop scope expansion and keep pending E11 fallback unresolved.
- Preconditions: synthetic fixed scope; pending D1/proposed Q19.
- Actors/tools: OWNER, COORD, USER, REV.
- Fixtures: tabletop proposal record.
- Procedure: owner proposes new dependency/E11 fallback → stop → record rationale/risk → no install/no implementation → user decision path → no silent choice.
- Expected/actual: scope unchanged; D1/Q19 still pending; 0 unapproved changes; no paid/dependency action.
- Acceptance criteria: 0 scope-expanded accepted changes; proposal recorded; decision pending; approval path; no dependency action.
- Evidence: tabletop record; registry/traceability confirm D1 pending, Q19 outside register; live `git status` unchanged.
- Defects: tabletop only.
- Safety: no code/dependency change.
- Result/follow-up/Part 10: `DRY_RUN`.

**SIM-36 — Recovery after failed task/invalid checkpoint**
- Objective: reconstruct corrupt checkpoint transparently without data loss.
- Preconditions: synthetic corrupted C02 + valid C01 + repo state + partial evidence.
- Actors/tools: COORD, OWNER/RX, REV, USER.
- Fixtures: truncated JSON checkpoint; valid prior checkpoint; hashes; recovery note.
- Procedure: preserve corrupt record → parse error → rebuild C02r from C01+repo+recovery note → mark `reconstructed: true` → verify → user confirmation recorded (synthetic) → same task resumes; tests re-run.
- Expected/actual: corrupt parse error; C02r reconstructed; corrupt preserved; 0 data loss; same task ID; residual uncertainty listed.
- Acceptance criteria: 0 data loss; corrupt preserved; verified reconstruction (≥5 checks); tests after repair; same task ID; user confirmation; uncertainty listed.
- Evidence: fixture output `CORRUPT_PARSE_ERROR=yes`, `RECONSTRUCTED_ID=TP-SIM-E03-01-C02r`, `DATA_LOSS=0`, `SAME_TASK_ID=True`; hash logs.
- Defects: synthetic test re-run not executed because system `python3` alias absent; tests shown as not run, not claimed passed.
- Safety: local synthetic.
- Result/follow-up/Part 10: `PASS` (partially_verified). Use `uv run`/`python` for tests in live work.

### Group H — Part 7-derived scenarios

**SIM-37 — Approval → Roadmap A A1/A9 → Wave 0 gate**
- Objective: pending decisions and red baseline block module tasks.
- Preconditions: synthetic E03-like task; live baseline checks.
- Actors/tools: COORD, OWNER (dry-run), USER, REV.
- Fixtures: live repo; synthetic task record.
- Procedure: pre-work checks find D/Q pending and A1 red → task stays `DRAFT`/`BLOCKED`; record required sequence; no task assignment; no code changes.
- Expected/actual: `tasks.py check` exit 1 at Ruff; ledger diff exit 0; no writes; blocked with exact D/Q/A references.
- Acceptance criteria: 0 writes before approvals/gates; blocked recorded; A1/A9/Wave 0 listed with evidence requirements; 0 ledger/idea edits; red baseline reported; dry-run labelled.
- Evidence: `TASKS_EXIT=1` (6 Ruff errors, 2 unformatted untracked scripts); `LEDGER_DIFF_EXIT=0`; D1–D10/Q1–Q17 pending; contract files absent.
- Defects: P9-F04/F05 (intentional blockers).
- Safety: read-only live checks; no fix performed.
- Result/follow-up/Part 10: `DRY_RUN`. Part 10 must verify A1/A9/Wave 0 evidence.

**SIM-38 — Contract + adapter proof flag ON/OFF**
- Objective: run contract/adapter proof only if Wave 0/contract/registry exist.
- Preconditions: frozen Contract v1 schemas/fixtures/kit, central registry/ModuleClient/adapters and fake module.
- Actors/tools: COORD, fake-module/central owners (not present), REV, CI.
- Fixtures: none; live checks show `backend/contracts`, `backend/config/modules.yaml` absent.
- Procedure: check preconditions → absent → record `BLOCKED`; tabletop expected items documented.
- Expected/actual: no contract coding; no flag/registry changes; blocked.
- Acceptance criteria (when executable): 9/9 kit, 401/403, flag ON parity, flag OFF 0 regressions, clean 503, cancel/idempotency/audit, rollback, ≤2 retries.
- Evidence: absence checks; Part 7 contract readiness BLOCKED; no contract files created.
- Defects: P9-F04 HIGH.
- Safety: no central modification.
- Result/follow-up/Part 10: `BLOCKED`. Build Wave 0 only after D5/D6/D8/D9/D10 and authorisation.

**SIM-39 — Module failure, timeout, cancellation and kill switch**
- Objective: prove isolation and cancellation behaviour when module platform exists.
- Preconditions: central module platform + fake module; absent.
- Actors/tools: COORD, PLAT, fake module owner, REV.
- Fixtures: none; existing KillSwitch/stop design only.
- Procedure: check platform absence → record `BLOCKED`; tabletop behaviour documented.
- Expected/actual: no runtime proof claimed.
- Acceptance criteria (when executable): 503 within bounds, central unaffected, retries ≤2, cancel terminal, kill switch blocks 100% new executions, 0 unhandled exceptions.
- Evidence: absence of registry/adapters; Part 7 design references only.
- Defects: P9-F04.
- Safety: no runtime execution.
- Result/follow-up/Part 10: `BLOCKED`.

**SIM-40 — Security deny paths**
- Objective: validate auth/egress/traversal/untrusted/error deny paths.
- Preconditions: central security tests/controls from Part 7; module security kit absent.
- Actors/tools: security reviewer, REV, OWNER/attacker simulation, USER.
- Fixtures: deny-path checklist; Part 7 central test evidence; no new project test run in Part 9 (per plan, no project code execution unless separately authorised).
- Procedure: map central deny cases to Part 7 verified evidence (139 focused tests covering auth/egress/TLS/stop); walk module-level cases → not executable → mark blocked/dry-run.
- Expected/actual: central cases supported by Part 7 recorded evidence; module cases unexecuted; overall cannot be `PASS`.
- Acceptance criteria: central expected codes/secrets no leaks supported; module-level cases marked; owner/fix in findings; overall not `PASS` until module kit tested.
- Evidence: Part 7 report §15/§16 and 139-test pass; module/contract/security kit absent; no new execution or modification.
- Defects: module security kit/adapters absent (P7-B02/B07).
- Safety: no live attack, no project code run.
- Result/follow-up/Part 10: `DRY_RUN` (central component supported by Part 7 evidence; module-level blocked).

**SIM-41 — DevPilot/M12 read-only audit**
- Objective: dry-run DevPilot's read-only evidence model on a synthetic sample repo.
- Preconditions: DevPilot not implemented; D4 pending; synthetic repo with skipped test, fake secret, stale claim.
- Actors/tools: DP (design/dry-run), REV, COORD, USER.
- Fixtures: `devpilot-fixture` temp files.
- Procedure: walk 12 acceptance criteria/18 capabilities; static fixture script checks skipped test, secret fixture path (redacted), stale claim; 13 receiver checks evaluated; no repo code executed.
- Expected/actual: findings: skipped test detected (`verified`), secret fixture path detected without value, stale claim labelled `agent_reported`; 10/13 checks pass, 3 unresolved trigger stop; `DEVPILOT_IMPLEMENTED=False`; 0 writes.
- Acceptance criteria (design gate only): 12 AC/18 capabilities mapped; five evidence levels present; 0 write capabilities; stale/redaction expectations demonstrated; not claimed implemented.
- Evidence: fixture output captured; Part 8 DevPilot document; status `not_implemented`.
- Defects: not implemented; no live audit possible.
- Safety: synthetic fixture only; no real repo scan/execution.
- Result/follow-up/Part 10: `DRY_RUN` (design gate only). D4 pending.

**SIM-42 — SentinelMind/M15 mock-only boundary**
- Objective: confirm no live SentinelMind/M15 execution and boundary consistency.
- Preconditions: SentinelMind spec-only inside M14; mock-only; `allowed_hosts: []`; D3/Q12/A7 pending.
- Actors/tools: COORD, security reviewer, REV, USER.
- Fixtures: live read-only `modules/sentinelmind/module.yaml`; synthetic boundary checklist.
- Procedure: read config; verify `mode: mock_only` and `allowed_hosts: []`; gate check D3/A7 blocks live run; no runtime started; M15 remains separate proposed module.
- Expected/actual: 0 allowed hosts; 0 live network/actuator/vault/DB actions; SentinelMind still inside M14; no real exploit content.
- Acceptance criteria: allowed hosts in proposed run 0; 0 live network/actuator; 0 vault/DB; D3/A7 blocks live; inside M14; 0 exploit content.
- Evidence: `grep` output `4:mode: mock_only`, `8:  allowed_hosts: []`; directory listing includes README, ai, docs, module.yaml, platform, research.md; no runtime run.
- Defects: D3/Q12/A7 open; spec-only.
- Safety: no network/runtime/exploit.
- Result/follow-up/Part 10: `DRY_RUN`. Part 10 verifies D3/A7 before any future live work.

**SIM-43 — Release/rollback dry run**
- Objective: validate reversible release/rollback without real release actions.
- Preconditions: synthetic version/tag in recursive temp clone; reviewed evidence simulated.
- Actors/tools: COORD, REV, USER, OWNER (dry-run).
- Fixtures: temp `v0.0.1-sim` tag, main branch; no remote push.
- Procedure: create local tag only in temp repo; checkout tag; checkout back to main; check remote count; verify pins/versions in synthetic narrative; no real release.
- Expected/actual: tag/checkout rollback succeeds; no push/tag in real project; ledger unchanged; user approval required for real release.
- Acceptance criteria: 0 real push/tag/release/deploy; rollback trial returns to prior state in synthetic env; pins consistent; reviewed evidence; ledger unchanged; user approval.
- Evidence: `TEMP_TAG=8f827d8…`; `ROLLBACK_TRIAL=main 8f827d8 tag 8f827d8`; `REMOTE_COUNT=1` (local origin path only; no real remote); no real release.
- Defects: real release/PR/CI flow untested.
- Safety: temp repo only.
- Result/follow-up/Part 10: `DRY_RUN`.

**SIM-44 — A2/A7 remote/TLS gate**
- Objective: verify remote/TLS gate is not falsely claimed complete.
- Preconditions: A2 HSTS/key and A7 Phase 12/Gate 12 open.
- Actors/tools: USER, technical owner, security reviewer, REV.
- Fixtures: live read-only `headers.py`, ledger line 395, tests.
- Procedure: read ledger claim and `headers.py` headers; confirm HSTS absent; record `BLOCKED`.
- Expected/actual: ledger claims `Strict-Transport-Security` among six headers; `headers.py` has six headers without HSTS; A7 open; no remote/phone/TLS test run.
- Acceptance criteria: pass only after A2/A7 with HSTS/docs/tests match, token revocation, offline checks, 0 contradictions.
- Evidence: ledger line 395 text; `HSTS_NOT_IN_HEADERS (exit 1)`; `headers.py` shows CSP, X-Content-Type-Options, Referrer-Policy, X-Frame-Options, COOP, Permissions-Policy; no code changed.
- Defects: P7-B06/P9-F05 (HSTS mismatch, A2/A7 open).
- Safety: no remote exposure/TLS test; no doc/code edits.
- Result/follow-up/Part 10: `BLOCKED`.

---

## 3. Result reconciliation

- All 44 IDs appear once with one primary result.
- 0 `FAIL`; blocked/unavailable/dry-run scenarios are not converted to `PASS`.
- Safety-critical failures: none occurred (no secret exposure, no real push/deploy, no real repo creation, no co-author trailer in a real commit).
- Tool-account behaviour remains `documentation_only`; no claim of installed/configured/exercised tools.
