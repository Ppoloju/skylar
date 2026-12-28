# SKYLAR Master Development — Part 9 Final Report
## End-to-End Workflow Simulation and Validation

**Report status:** Complete — Part 9 validation only. **No implementation, repository creation, contract build, tool-account change or decision approval was performed or authorised.**
**Date:** 2026-12-17
**Repository baseline:** `Ppoloju/skylar`, branch `main`, commit `72edc70fe1cf815c2bad915df0bb34fffb1ea114` (short `72edc70`)
**Authority policy:** [`SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](../../../roadmap/part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md)
**Official implementation ledger:** [`idea/part-06-implementation-plan.md`](../../../01-idea-and-vision/idea/part-06-implementation-plan.md) (unchanged; diff empty)
**Part 9 package:** [`docs/roadmap/part-09/README.md`](../../../roadmap/part-09/README.md)
**Master register:** [`PART_09_SIMULATION_MASTER_REGISTER.md`](../../../roadmap/part-09/PART_09_SIMULATION_MASTER_REGISTER.md)
**Change/validation record:** [`PART_09_CHANGE_REGISTER.md`](../../../roadmap/part-09/PART_09_CHANGE_REGISTER.md)
**Part 9 verdict:** **`VALIDATED_WITH_FINDINGS`**
**Part 10 status:** not started. Part 9 hands over to Part 10 and stops.

---

## 1. Executive summary

Part 9 independently inspected the live repository and the Parts 1–8 documents, then validated the governance design using disposable local Git repositories, synthetic fixtures and read-only live checks. No production data, secret, real repository, cloud session or paid resource was used.

**Outcome:** the six-tool coordination, handoff, repository, commit-policy, shared-state, security, failure/recovery and resource designs are coherent and practical enough for **Part 10 review**, with material findings and blocked paths. **Verdict: `VALIDATED_WITH_FINDINGS`.** This does not authorise implementation.

Results across all 44 Part 9 scenarios:

| Result | Count | Scenario IDs |
|---|---:|---|
| `PASS` | 25 | SIM-01, 04, 05, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 21, 22, 23, 24, 26, 27, 29, 30, 31, 33, 34, 36 |
| `DRY_RUN` | 14 | SIM-03, 06, 07, 08, 19, 20, 28, 32, 35, 37, 40, 41, 42, 43 |
| `BLOCKED` | 4 | SIM-25 (A5 absent), SIM-38 (contract/Wave 0 absent), SIM-39 (module platform absent), SIM-44 (A2/A7 open) |
| `UNAVAILABLE` | 1 | SIM-02 (Google Jules unavailable) |
| `FAIL` | 0 | — |

Key findings:
- The Freebuff→Devin handoff mechanics worked on a synthetic repo (same task ID, branch/base, hashes, checksum match, preservation methods, receiver verification, ownership transfer before write). The live tool leg was **not** exercised.
- A5 no-coauthor enforcement is **absent** (`.github/workflows/no-coauthor.yml` and `backend/scripts/sync_agent_rules.py` do not exist). SIM-25 is `BLOCKED`. A synthetic local detector detected the tested attribution variants, but it is not CI/branch-protection enforcement.
- Jules is unavailable; no replacement was added. Codespaces remained an environment, never an owner.
- Git submodules are **recommended** (`SUBMODULES_RECOMMENDED`) based on local simulation; GitHub private auth/Actions permissions remain unverified.
- The 29-entry repository registry is internally consistent; 0 repositories were created.
- The official ledger is unchanged; D1–D10 remain pending, Q1–Q17 open, proposed Q18–Q20 outside the register, ADR-019–026 conflict preserved.
- Baseline `tasks.py check` remains red and HSTS docs/code mismatch remains; **implementation readiness is NOT READY**.

---

## 2. Methodology and evidence rules

1. **Live inspection first:** branch/HEAD/status/staged/unstaged/untracked/ledger/workflows/A5/coordination/repo artefacts checked (see change register §2). Baseline matched Part 8.
2. **Document review:** Part 8 package and Part 9 scenario plan; Part 7 report, blockers, handover, readiness/security/resource docs; Parts 1–6 authority, catalogs, standards, register, ledger; `AGENTS.md`; live modules config.
3. **Safe execution:** disposable temp repos and synthetic fixtures only; command-scoped synthetic identities; no global config; no real remote/credentials; temp artefacts removed after evidence capture.
4. **Honest labelling:** primary results `PASS`/`FAIL`/`BLOCKED`/`DRY_RUN`/`UNAVAILABLE`; supplementary confidence uses the five levels (`verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`). A tabletop exercise was not treated as an executed test; a synthetic detector was not treated as A5; a local submodule test was not treated as GitHub proof.
5. **Preservation:** no reset/clean/stash/branch change/commit/push; pre-existing working tree preserved exactly.

**What was executed vs simulated vs unexecuted:**

| Category | Examples |
|---|---|
| Executed local synthetic (PASS) | Handoff/checkpoint fixtures, hashes, preservation methods, commit-message tests, attribution scanner, identity fixture, lock/scope/defect/evidence gates, temp push denial, lost-access recovery, corrupt-checkpoint reconstruction |
| Executed read-only live checks (verified) | Branch/HEAD/status, ledger diff, `tasks.py check`, absence of A5/contract/registry/coordination files, HSTS/config mismatch, SentinelMind `module.yaml`, registry/doc/field counts |
| Tabletop/dry-run | Live tool legs, quota event/same-day resume, Codespaces, repo creation/registration, ADR blocked path, scope-change proposal, security deny-path full set, release/rollback, DevPilot/SentinelMind runtime, contract/platform |
| Unexecuted/blocked | SIM-25 CI blocking (A5), SIM-38 contract/adapter, SIM-39 module platform failure/kill switch, SIM-44 remote/TLS |

---

## 3. Live baseline preservation

Verified before and after Part 9:

- Branch `main`, HEAD `72edc70fe1cf815c2bad915df0bb34fffb1ea114`.
- Modified tracked pre-existing: `idea/benchmarks/agent_eval_llama3.2_1b.json`, `idea/part-10-appendices-g-m.md` (+83/−34).
- Untracked pre-existing preserved: `backend/logs/`, `backend/scripts/eval/memories.json`, `backend/scripts/eval_memory.py`, `backend/scripts/model_compare.py`, `idea/benchmarks/model_compare.json`, `docs/` (extended only by Part 9 docs).
- `git diff --exit-code -- idea/part-06-implementation-plan.md` → exit 0 (ledger unchanged).
- `git diff --cached --quiet` → exit 0 (nothing staged).
- `.github/workflows/` contains only `ci.yml`; `.github/workflows/no-coauthor.yml`, `backend/scripts/sync_agent_rules.py`, `backend/contracts`, `backend/config/modules.yaml`, `docs/architecture/repositories/`, `docs/coordination/`, `.gitmodules` all absent.
- `git submodule status` empty; no repository/submodule created.
- `cd backend && uv run python tasks.py check` → exit 1 at Ruff (6 errors, 2 unformatted files in untracked eval scripts); recorded, not fixed.
- No commits, pushes, merges, rebases, stashes, resets, cleans, deletions or moves. No tool was installed/configured/authenticated; no account setting changed.

---

## 4. All 44 scenario results (summary)

Full fields (objective, preconditions, actors, tools, environment, fixtures, procedure, expected/actual, criteria, evidence, commands/exit codes, defects, safety, follow-up, Part 10 suitability) are in the master register's per-scenario records and the group result documents.

- **Group A — Cross-tool continuity:** SIM-01 `PASS` (synthetic Freebuff→Devin with 34-group fixture, hash match, transfer before write; tool legs dry-run); SIM-02 `UNAVAILABLE` (Jules); SIM-03 `DRY_RUN`; SIM-04 `PASS` (worktree isolation); SIM-05 `PASS` (Copilot assistance, one owner, no trailers; settings unverified); SIM-06 `DRY_RUN` (Codespaces environment only).
- **Group B — Quota/interruption:** SIM-07 `DRY_RUN`; SIM-08 `DRY_RUN`; SIM-09 `PASS` (crash state preserved without destructive commands); SIM-10 `PASS` (patch/manifest/worktree/checkpoint/hash preservation); SIM-11 `PASS` (4/4 injected inconsistencies detected).
- **Group C — Conflicts:** SIM-12 `PASS` (one owner, second denied); SIM-13 `PASS` (file conflict before write); SIM-14 `PASS` (weakened test caught); SIM-15 `PASS` (out-of-scope detected/quarantined).
- **Group D — Repository lifecycle:** SIM-16 `PASS` (29 names valid/unique); SIM-17 `PASS` (accurate planned descriptions/boundaries); SIM-18 `PASS` (duplicates/invalid/forbidden names rejected); SIM-19 `DRY_RUN`; SIM-20 `DRY_RUN`.
- **Group E — Commit governance:** SIM-21 `PASS` (valid messages); SIM-22 `PASS` (7/7 invalid rejected); SIM-23 `PASS` (9/9 attribution variants flagged by concept scanner); SIM-24 `PASS` (7/7 bypass vectors covered by design layers; `--no-verify` depends on absent A5); SIM-25 `BLOCKED` (A5 missing); SIM-26 `PASS` (truthful identity, spoof rejected by allow-list concept).
- **Group F — Shared state:** SIM-27 `PASS` (stale README/A3 mismatch verified); SIM-28 `DRY_RUN` (ADR conflict preserved); SIM-29 `PASS` (unsupported test claim stays `agent_reported`); SIM-30 `PASS` (incomplete AC blocks completion); SIM-31 `PASS` (ledger diff empty; no competing ledger).
- **Group G — Security/recovery:** SIM-32 `DRY_RUN` (synthetic secret-path deny, 0 values printed); SIM-33 `PASS` (temp remote push denied); SIM-34 `PASS` (lost access → preserved work → restore); SIM-35 `DRY_RUN` (scope expansion stopped, D1/Q19 remain pending); SIM-36 `PASS` (corrupt checkpoint reconstructed, 0 data loss).
- **Group H — Part 7 additions:** SIM-37 `DRY_RUN` (pending decisions/baseline block task); SIM-38 `BLOCKED` (contract/Wave 0 absent); SIM-39 `BLOCKED` (module platform absent); SIM-40 `DRY_RUN` (central deny evidence from Part 7; module kit blocked); SIM-41 `DRY_RUN` (DevPilot design-only fixture); SIM-42 `DRY_RUN` (SentinelMind config-only boundary); SIM-43 `DRY_RUN` (temp tag/checkout rollback); SIM-44 `BLOCKED` (HSTS mismatch/A2/A7 open).

No scenario `FAIL`; no blocked/dry-run/unavailable scenario was converted to `PASS`.

---

## 5. Continuity, task lifecycle and handoff findings

- **Lifecycle:** all 11 states validated; no skipped state in the synthetic flow; writing allowed only in `IN_PROGRESS` by the recorded owner; verification states read-only.
- **Task packet:** 30+ required fields and 11 pre-work checks validated; incomplete/ambiguous packets not assigned; one owner and distinct reviewer enforced.
- **Handoff packet:** 34/34 mandatory field groups present and populated in synthetic fixture; JSON + human summary supported.
- **Receiver verification:** 13/13 checks validated; clean handoff passed; faulty handoff stopped before write (4/4 injected faults detected, 3 unresolved checks stop).
- **Preservation:** 5 of 6 methods executed locally (same workspace, worktree, checkpoint commit, patch+manifest+bundle, checkpoint/evidence in place); cloud workspace export dry-run only. SHA-256 matched; 0 files lost.
- **Freebuff→Devin:** governance mechanics proven on synthetic repo (base `d4b5ed5`, checkpoint commit `53e1d1c`, `HASHES_MATCH`, transfer before write). Live account handoff not proven.
- **Quota/same-day:** 8-step fallback and safe stop validated on fixtures; same-day live resumption unproven (no live quota/account used; no paid upgrade).
- **Limitation:** system `python3` alias absent caused a synthetic test command not to run (exit 49); recorded as unrun, not pass. Use `uv run`/`python` in live tasks.

## 6. Repository and submodule recommendation

- 29 registry entries (central `skylar` + 28 modules) unique and convention-compliant; canonical IDs/names; planned-scope descriptions; E11/D1 alternative; SentinelMind inside M14 mock-only; DevPilot inside M12 read-only; Part 7 title drift recorded, not resolved.
- Submodule simulation verified: independent module history, exact same-name folder `modules/skylar-module-chat`, `.gitmodules`, pinned commits (`f3c0685` → `137b78e`), update, plain clone (empty until init), `submodule update --init`, recursive clone, older central commit pin restore, missing repo failure/recovery, private URL failure, deinit/remove/replacement. Subtree and copied-folder alternatives compared.
- **Recommendation: `SUBMODULES_RECOMMENDED`**, with limitations: GitHub private auth, Actions `submodules: recursive` checkout permissions, `.gitmodules`/branch-protection governance are unverified. Copied folders are not recommended. The future controlled workflow (13 steps in the validation doc) remains incremental and requires user authorisation before any repository creation.

## 7. Commit and no-coauthor assessment

- Uniform format works in tests: 11/11 valid log entries passed; 7/7 invalid rejected; 9/9 attribution variants flagged; 7/7 bypass vectors covered by design layers; truthful identity fixture worked; no global config changed.
- **Absolute no-coauthor policy is designed, not technically enforceable today.** A5 workflow and rule sync are absent; only `ci.yml` exists; SIM-25 is `BLOCKED`. No hook/workflow/script was created.
- Hosted-agent defaults (Copilot cloud/CLI co-author, Devin attribution) must be disabled/verified or paths restricted; account settings were NOT verified.
- Evidence needed for A5 proof is listed in `COMMIT_AND_NO_COAUTHOR_VALIDATION.md` §7.1. Until then, do not authorise delegated real commit creation assuming automatic enforcement.

## 8. Failure, recovery and security assessment

- All 15 failure scenarios accounted for with detection, stop, owner, recovery, evidence, escalation/user-approval, rollback. Synthetic tests supported crash preservation, corrupted checkpoint recovery, conflict stop, out-of-scope stop, evidence/AC rejection, temp push denial, lost-access recovery. Missing A5 blocks SIM-25; missing module platform blocks SIM-39.
- Security controls: default-deny synthetic secret path (0 values printed); temp push denial (0 remote refs); lost access preserved; SentinelMind live config read-only confirms `mode: mock_only` and `allowed_hosts: []`; DevPilot read-only design (0 write capability, unimplemented). S0–S4 rules, role model and tool restrictions checked; tool privacy/sandbox defaults remain `documentation_only`; module security kit absent; central deny tests relied on Part 7 evidence and were not re-run in Part 9.
- No security failure or secret exposure occurred in Part 9.

## 9. Quota, hardware and ₹0 feasibility

- Part 9 spend: **₹0**; no paid plan, GPU, cloud session or credit used.
- Hardware baseline (not re-measured): Windows 11, i3-7100U, 16 GB RAM, Intel HD 620, no CUDA, one heavy workload. Light CPU fixtures feasible; Python 3.12.13 available via `uv run`; no Docker/GPU needed.
- Light tasks feasible; medium tasks feasible only after gates; heavy workloads deferred/optional. Same-day live quota fallback unverified; quotas documentation_only (2026-12-17). Coordination overhead and burnout risk remain HIGH over a multi-year solo programme; schedule/pace must be accepted by the user. No guarantee of sustained multi-tool throughput.

## 10. DevPilot, SentinelMind and findings

- **DevPilot:** proposed read-only inside M12; D4 pending; not implemented; no separate repository. Dry-run synthetic fixture showed skipped-test detection, secret-path redaction, stale claim labelled `agent_reported`, 10/13 receiver checks with 3 unresolved stopping handoff; 0 writes; `DEVPILOT_IMPLEMENTED=False`. Five evidence levels and 12 acceptance criteria preserved; no live DevPilot test claimed.
- **SentinelMind:** spec-only inside M14 at `sentinelmind/`; live config `mode: mock_only`, `allowed_hosts: []`; M15 remains separate (`skylar-module-agent-security`); no runtime/network/exploit; D3/Q12/A7 pending.
- **P7-B01–B12:** all remain open, explicitly dispositioned in `PART_07_FINDINGS_DISPOSITION.md`; V1–V9 label sets preserved distinct.
- **P8-F01–F08:** all handled and remain open findings; no silent closure.
- **Part 9 findings P9-F01–F08:** A5 missing, Jules unavailable, coordination state untracked, contract/platform/DevPilot absent, red baseline/HSTS/A2/A7, unverified quotas/settings, submodule GitHub limits, preserved-but-unimplemented boundaries.

## 11. Part 10 handover — complete answers to required questions

1. **Did the six-tool coordination design survive?** Yes at design/synthetic level, with findings; live accounts/CI/module runtime were not exercised.
2. **Was the Freebuff→Devin handoff demonstrated with evidence?** Yes on a synthetic repo (branch/base/HEAD/diff/hashes/34-group fixture/13 checks/transfer-before-write). Not demonstrated with live Freebuff/Devin accounts.
3. **Can a task keep identity, AC, ownership and unfinished work across switches?** Yes in synthetic tests (same task ID, hashes match, 5 preservation methods executed); live cloud legs dry-run.
4. **Can the receiver independently verify?** Yes — 13 checks executed, faulty handoff stopped (4/4 faults), 0 writes before resolution.
5. **Can quota exhaustion/interruption be handled without losing work?** Safe-stop/preserve/handoff mechanics pass synthetic; same-day live resumption is `DRY_RUN`/unproven.
6. **Does one-owner/one-writer withstand conflicts?** Yes in fixtures (task lock, file-conflict stop, scope stop, reviewer defect separate).
7. **Is the 29-entry registry consistent?** Yes (unique names, canonical IDs, planned descriptions, boundaries preserved); GitHub availability unverified.
8. **Does every approved module have independent repo + matching folder design?** Yes — 28 module repositories + central `skylar`; exact same-name `modules/<repo>` folder; independent repo is source of truth; registry/E11 alternative preserved. No repo created.
9. **Is Git submodules best?** Yes — `SUBMODULES_RECOMMENDED` from local simulation/comparison; subtree/copied folders not preferred; GitHub-specific limits remain.
10. **Are `.gitmodules`, pins, updates, clone and recovery governed?** Yes in local simulation; `.gitmodules` URL/path protection, deliberate pin updates, init/recursive clone, missing-repo recovery, removal sequence documented; production CI/auth not tested.
11. **Is no-coauthor enforceable today?** No — policy is designed; A5 enforcement is not implemented. Synthetic detector is concept proof only.
12. **Exact A5 status?** `.github/workflows/no-coauthor.yml` and `backend/scripts/sync_agent_rules.py` absent; only `ci.yml`; Q16 open; SIM-25 `BLOCKED`.
13. **Are shared-state/source-of-truth rules practical?** Yes in synthetic/live checks (authority, stop/escalate, ledger protection, stale-claim/AC gates); `docs/coordination/` not created; `docs/` untracked limits cross-env sharing.
14. **Are security/privacy restrictions sufficient?** Design is coherent and boundaries preserved, but live tool settings/sandbox and module security kit are unverified; A2/A7 open; security was not re-run in project code.
15. **Realistic within ₹0/month and hardware?** Yes for light/CPU-first bounded slices (Part 9 spent ₹0); sustained multi-tool/heavy feasibility not proven; quotas need re-verification; burnout risk remains.
16. **Are DevPilot/SentinelMind boundaries preserved?** Yes in specification/config: DevPilot read-only inside M12 (D4 pending, unimplemented); SentinelMind mock-only/`allowed_hosts: []` inside M14 (D3 pending, spec-only); M15 separate.
17. **Which Part 7 findings remain open?** All P7-B01–B12 and listed evidence gaps remain open; none fixed/closed by Part 9.
18. **Which Part 8 findings remain open?** All P8-F01–F08 remain open/active as recorded.
19. **Which SIM scenarios are PASS/FAIL/BLOCKED/DRY_RUN/UNAVAILABLE?** 25 PASS, 0 FAIL, 4 BLOCKED (SIM-25, 38, 39, 44), 14 DRY_RUN (SIM-03, 06, 07, 08, 19, 20, 28, 32, 35, 37, 40, 41, 42, 43), 1 UNAVAILABLE (SIM-02).
20. **Which Part 10 requirements have evidence?** V-01–V-13 mapped; strongest evidence for V-02/V-07/V-13 (live/read-only checks); partial/synthetic for V-01/V-03/V-04/V-05/V-08/V-10/V-11/V-12; V-06/V-09 remain documentation/concept only; no V item marked complete by Part 9.
21. **What still prevents implementation?** D1–D10 pending; Q1–Q17 open; ADR-019–026 conflict; Contract v1 draft/Wave 0/registry/platform absent; `tasks.py check` red (Ruff); A2/A7/A8/A9 evidence open; A5 missing; tool account/privacy settings unverified; coordination state untracked (Q17/Q18); no user authorisation.
22. **What must the user decide?** D1–D10, Q1–Q17 dispositions (especially Q9 first slice, Q16 A5, Q17/proposed Q18 coordination state, Q2/Q3 licence/visibility), ADR alignment, Jules disposition (no replacement), whether to authorise Part 10 scope/implementation and Roadmap A/Wave 0/A5 work.
23. **Smallest sensible first implementation slice to consider in Part 10 (not authorised)?** A bounded CPU-first slice after Roadmap A A1/A9 green and Wave 0 contract/kit/template exist, likely **E03 fake-provider module extraction + central adapter proof behind a default-off flag**, with one synthetic task packet, independent reviewer, A5 enforcement in place, and explicit user authorisation. No module, repo, contract, SentinelMind runtime or DevPilot write is authorised by Part 9.

## 12. What Part 10 must decide or verify

Part 10 must verify V-01–V-13 and the extra checks in `PART_10_VERIFICATION_EVIDENCE_MAPPING.md`: six-tool role accuracy, Jules unavailability without replacement, shared-state integrity, complete task packets, ownership, handoff/checkpoint preservation, same-day fallback realism, 29-entry registry, same-name module folder and submodule strategy, uniform commits, absolute no-coauthor rule, A5 status, security/privacy, ₹0/hardware, P7-B01–B12 dispositions, Q17/proposed Q18 state issue, decision/ADR alignment, contract/Wave 0 readiness, bounded first slice, and user-only implementation authorisation. Part 10 cannot approve decisions or implementation automatically.

## 13. Limitations, unverified items and confidence statement

**Verified (live read-only):** Git baseline/ledger, absence of A5/contract/registry/coordination files, `tasks.py check` failure, HSTS mismatch, SentinelMind config, registry/doc field checks, 0 repos created.

**Partially verified (synthetic local executed):** handoff/checkpoint/preservation, commit format/attribution/identity, conflict/evidence/AC gates, temp push denial, lost-access recovery, corrupt-checkpoint reconstruction, submodule mechanics, registry duplicate rules.

**Documentation only / dry-run:** live tool accounts/capabilities, quotas, privacy/attribution settings, Codespaces, Devin cloud, Antigravity sandbox, Jules, CI/branch protection, GitHub authentication, module runtime/contract, DevPilot/SentinelMind runtime, release/publish, same-day live resume.

**Not verified / unrun:** Playwright E2E, security scans, clean-check, PostgreSQL parity, live providers, sustained multi-tool resource feasibility, A5 enforcement, module platform failure/kill-switch.

No capability or test was promoted beyond its evidence. The temporary validator defects (MSYS path, en-dash check, missing `python3` alias) were corrected or recorded and did not change repository state.

## 14. Final verdict and stop condition

**`VALIDATED_WITH_FINDINGS`**

Evidence: all 44 scenarios have a recorded primary result and evidence; 25 PASS on synthetic/local fixtures, 14 DRY_RUN, 4 BLOCKED, 1 UNAVAILABLE, 0 FAIL; all 15 failure scenarios, 34 handoff groups, 13 receiver checks, 11 lifecycle states and 29 registry entries validated; submodule recommendation supported by local tests; ledger/idea/decisions/working tree preserved; prohibited artefacts absent; 16 deliverables exist.

**Why not `VALIDATED_FOR_PART_10`:** A5 enforcement is absent (SIM-25 blocked), contract/module platform is absent (SIM-38/39 blocked), A2/A7 gate is unmet (SIM-44 blocked), Jules is unavailable (SIM-02), and many live-tool/CI/external facts remain documentation-only or dry-run.

**Why not `INCOMPLETE`/`BLOCKED`:** the mandatory validation work was completed with honest evidence and bounded blockers; the findings do not prevent Part 10 from reviewing readiness, but they prevent claiming simulation as live proof or authorising implementation.

**Part 9 stops here.** Part 10 has not started. No implementation tasks or code were prepared or begun. Implementation remains unauthorised and requires explicit user decisions and authorisation after Part 10.
