# Part 10 final verification mapping

**Status:** Part 8 proposed verification contract. **Part 10 has not started. Part 10 verification has not been performed. Only the user can authorise the development programme.**
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Related:** [`PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md`](PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md), [`PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md`](PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md), [`PART_08_FINAL_REPORT.md`](../../archive/reports/part-08/PART_08_FINAL_REPORT.md)

---

## 1. Purpose and boundary

Part 10 (Final Master Plan and Implementation Authorization) must independently verify the orchestration and governance design against evidence before presenting a bounded first implementation scope for **user authorisation**.

Part 10:

- may verify that designs, registers, simulations, decisions and evidence meet the requirements;
- must record open findings, unresolved decisions and accepted limitations;
- **cannot** approve D1–D10/Q dispositions, approve implementation, create repositories, implement workflows or authorise itself;
- **only the user** can approve the actual development programme, bounded scope, budget and start date.

No statement in Part 8 or Part 9 is proof that tools are integrated, handoffs occurred, enforcement is running or modules exist. Part 10 verifies **evidence**; missing or unrun evidence stays `unverified`.

---

## 2. Verification requirements matrix

Each item defines: what Part 10 must establish, evidence required, pass criteria, and current status at the end of Part 8.

| ID | What Part 10 must verify | Required evidence | Pass criteria | Status after Part 8 |
|---|---|---|---|---|
| **V-01** | All six fixed tools have clearly defined roles and permissions; no seventh tool; Codespaces is an environment, not an autonomous agent; user override and unavailability handling documented | [`AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md`](AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md), [`ORCHESTRATION_ARCHITECTURE.md`](ORCHESTRATION_ARCHITECTURE.md), updated Part 9 results | All six tools appear consistently in role/action/permission matrices; Codespaces classified as environment only; Jules unavailability handled without replacement; tool-default conflicts (co-author, data use, quotas) recorded with mitigations | Design present; **not independently verified**; tools not integrated/tested |
| **V-02** | Shared project state is tool-independent; source-of-truth hierarchy and conflict handling defined; no competing ledger | [`SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md`](SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md), [`SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](../part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md), ledger diff (`git diff -- idea/part-06-implementation-plan.md` empty) | State records live in Git/coordination docs, not agent memory; authority matrix covers all domains; conflict handling requires stop/escalate; only official ledger for implementation status; Part 9 SIM-27/28/31 results | Design present; coordination files not created; Git visibility untracked (P8-F02, Q17/Q18); ledger unchanged |
| **V-03** | Task packets are complete, machine-readable and contain all mandatory fields; acceptance criteria measurable and tied to evidence | TASK_PACKET spec, Part 9 results, future schema/sample validation | Every mandatory field defined; JSON valid and consistent with schema version; scope/owner/reviewer/approvals/stop conditions present; no vague AC; task IDs unique; no task assigned incomplete | Spec + synthetic example only; schema not built; **simulation pending** |
| **V-04** | Ownership is unambiguous: one implementation owner, one writer per file, independent reviewer, recorded transfer before writes, task splitting rules | TASK_PACKET lifecycle, CROSS_AGENT_HANDOFF, Part 9 SIM-01–06, SIM-12–15, SIM-30 | Lifecycle states/transitions clear and tested in simulation; lock/ownership transfer before first write; reviewer never second writer; conflicts/escalation demonstrated | Design present; **no real tool run**; Part 9 pending |
| **V-05** | Handoffs preserve work and evidence across agents/tools/environments; receiving agent verifies; interrupted/corrupt/stale cases stop safely | Handoff packet (all 34 field groups), checkpoints, preservation methods, SIM-01–11, SIM-36 | Same task ID throughout; mandatory fields complete; uncommitted work preserved by hashes/patch/bundle or worktree; receiver re-verifies repo/diff/tests; inconsistent handoff stops; ownership transfer recorded | Design present; **handoffs not proven**; no packets created in real repo |
| **V-06** | Quota fallback is practical, same-day, free-tier aware, and does not assume permanent limits or paid plans | [`QUOTA_AND_RESOURCE_FALLBACK_STRATEGY.md`](QUOTA_AND_RESOURCE_FALLBACK_STRATEGY.md), date-stamped tool registry, SIM-07–08, SIM-10 | Same-day switch path from Freebuff to an eligible free tool or pause; checkpoints at safe points; date-stamped/re-verified quotas; no paid commitment; Jules unavailability handled | Strategy + snapshot only; user-region/plan quotas **unverified**; tool registry not created; simulation pending |
| **V-07** | Repository names and descriptions are registered consistently for central `skylar` + all 28 module boundaries, unique, accurate, properly scoped; E11/D1, SentinelMind/M14, DevPilot/M12 rules preserved | [`REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`](REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md), Part 9 SIM-16–20, validation output | 29 unique names match convention; descriptions claim only planned scope; no duplicate/overlap ownership; E11 shows D1 alternative; SentinelMind inside M14; DevPilot read-only inside M12; creation workflow requires user authorisation; **no repo created** | Registry validated at documentation level; GitHub availability unverified; names/D10 pending; **no repos created** |
| **V-08** | Commit convention is uniform and short across all repositories; examples consistent; truthful identity policy defined | [`GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md`](GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md), SIM-21/22/26 | One `type(scope): short description` rule; approved types; ≤72-char subject; valid/invalid examples; identity modes truthful, no spoofing; one logical change per commit | Policy designed; not enforced by hooks/CI yet; simulation pending |
| **V-09** | Absolute no-coauthor policy is mandatory for every repository/tool/branch/phase and enforceable; violations block acceptance; A5 design complete; tool defaults handled | Commit policy, A5 acceptance criteria, SIM-23–25, future `.github/workflows/no-coauthor.yml` + rule-sync + tests, tool settings evidence | Policy explicit and non-exemptible; forbidden trailer/pattern scan blocks PR/commit; identity allow-list check; PR/hook/periodic layers; tool defaults (Copilot cloud/CLI, Devin) addressed or path restricted; A5 artefacts exist and tests pass **only in a later authorised stage**; rule included in module template | **Enforcement not implemented** (A5 missing, Q16 open); enforcement design complete; simulations pending; Part 10 must not mark enforceable until A5 evidence exists |
| **V-10** | Security and privacy controls are adequate: least privilege, secrets/private data prohibited, local/cloud rules, tool outputs, backups/retention, SentinelMind mock-only/`allowed_hosts: []`, DevPilot read-only, no control weakened | [`SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md`](SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md), Part 7 security audit, SIM-32–36, D7/D3/D4 evidence | Data classes and permission model cover all listed areas; no unrestricted agent access; secret-exposure path stops/rotates; cloud use blocked absent approval; SentinelMind/DevPilot restrictions explicit and preserved; existing controls unchanged | Design present; tool data settings **unverified in accounts**; security controls not tested for orchestration; simulation pending |
| **V-11** | Part 9 simulations passed (36 required + 8 Part 7-derived) or findings are formally accepted by the user with recorded rationale and residual risk | Part 9 report + evidence per SIM-01–SIM-44, user acceptance record for any accepted failure | Each scenario has preconditions, actors, steps, expected result, failure conditions, evidence, pass/fail criteria, synthetic/safety note; pass criteria measurable; failures/findings explicitly accepted or blocking; no simulation marked passed without evidence | **Part 9 not started**; plan only. Part 10 cannot pass this item until Part 9 runs |
| **V-12** | Resource use remains feasible within ₹0/month target and recorded hardware; CPU-first, one heavy workload, free-tier awareness; no mandatory paid/GPU/cloud | [`QUOTA_AND_RESOURCE_FALLBACK_STRATEGY.md`](QUOTA_AND_RESOURCE_FALLBACK_STRATEGY.md), Part 7 resource readiness, re-verified hardware/quotas when used, task weight/effort estimates | Plan assumes CPU/fake/SQLite/local loopback; cloud/GPU optional only; one heavy workload at a time; quotas re-verified/date-stamped; no mandatory paid plan/credit; schedule/burnout risk recorded | Part 7 hardware baseline carried forward (not re-measured); quotas point-in-time; feasible for bounded slices, not guaranteed for sustained multi-tool work; Part 10 must recheck before authorisation |
| **V-13** | Outstanding decisions and approval requirements are explicit; no decision silently approved/resolved; ADR conflict preserved; proposed Q18–Q20 outside register; ledger/idea unchanged; scope restrictions respected | [`PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md`](PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md), canonical register, ADR text, ledger diff, git status/diff, [`PART_08_CHANGE_REGISTER.md`](PART_08_CHANGE_REGISTER.md) | D1–D10 pending, Q1–Q17 open, Q18–Q20 separate; ADR-019–026 conflict explicit; no new official decisions; exact approval needed for each; ledger unchanged; no implementation/repo/commit/idea edits; pre-existing working tree preserved | Part 8 preserved everything; D/Q/ADR still open; Part 10 must re-verify live |

---

## 3. Additional Part 10 checks for the final implementation recommendation

Before presenting an implementation scope for user authorisation, Part 10 must also verify:

1. **Truthful status language:** no module described as implemented/integrated where it is not (0/28 module repos, no contract kit, no registry, DevPilot/SentinelMind unimplemented).
2. **Part 7 blockers:** P7-B01–B12 dispositions recorded (even if "remains open/blocked"), including E09 policy/audit interface owner (P7-B07), threshold gaps (P7-B08), red baseline (P7-B03/A1), and A5 (P7-B11).
3. **A5 evidence:** `.github/workflows/no-coauthor.yml` and rule-sync exist with passing tests on a synthetic repo and are included in the module template, or the programme explicitly excludes agent commit authoring until they do. Part 8 did not create them.
4. **Part 9 finding disposition:** every failed/blocked simulation is either fixed or explicitly accepted by the user with residual risk; Jules-dependent scenarios are marked unavailable/dry-run and not counted as passed end-to-end.
5. **Tool settings evidence:** screenshots/records (no secrets) or account confirmations that Devin `attribution: false`, Copilot co-author settings/cloud-agent restrictions and Antigravity/Copilot data-use settings meet SKYLAR policy; if not, restricted role recorded.
6. **Coordination-state Git decision:** Q17 and proposed Q18 decided so state is visible to the receiving tool/environment (committed or bundle path), otherwise Part 10 records that cross-environment handoff is limited to the user-mediated bundle and cannot be proven automated.
7. **Decision alignment:** user has recorded dispositions in the canonical register; ADR-019–026 status aligned; no remaining pending D/Q affects the proposed first scope unless explicitly deferred with recorded consequence.
8. **First-slice scope:** bounded task packets, approvals, dependencies (Wave 0, A1/A9, E03/D7 etc.) and repo creation authorisations are explicit; no repository creation before authorisation.
9. **Contract and environment gates:** Contract v1 freeze evidence, baseline check (`cd backend && uv run python scripts/tasks.py check` exit 0), A9 checks, and any required A2/A7/A8/A5 evidence are attached or the affected scope is excluded.
10. **User authorisation boundary:** the final decision is the user's; Part 10 provides a recommendation and evidence, not approval. Implementation begins only after explicit user authorisation with dated scope.

---

## 4. Part 10 required evidence bundle

- Live Git baseline: branch, commit, working-tree status, diff; ledger and `idea/` unchanged since Part 8 except user-approved changes.
- Updated docs/reports index and complete Part 9 report with per-scenario evidence; Part 8 package and validation evidence; any A5/tool-setting/decision records.
- D1–D10 and Q1–Q17 register status snapshot; ADR alignment record; proposed Q18–Q20 handling.
- Tool quota register with verification dates; hardware/resource note; cost statement (₹0/month baseline).
- Repository registry check output (29 names unique, pattern, E11/D1, SentinelMind M14, DevPilot M12) and confirmation that no repository was created without authorisation.
- No-secret confirmation: Part 10 evidence contains no tokens, keys, private chats or private data.

---

## 5. Decision rule for Part 10 recommendation

| Condition | Part 10 may recommend |
|---|---|
| All V-01–V-13 pass with evidence; Part 9 passed or findings accepted; all relevant decisions approved/deferred; blockers resolved; user approves | A bounded first implementation scope for **user authorisation** (not automatic approval) |
| Design/planning adequate but one or more evidence items missing (for example Part 9 not run, A5 not implemented, decisions pending) | A conditional recommendation with explicit prerequisites and excluded scope; **implementation not authorised** |
| A critical safety/governance defect, unresolved conflict, ledger/authority violation or absent user approval | **Blocked**; return to earlier work; no implementation recommendation |

Part 10 must not claim that tools are integrated, cross-agent handoffs proven, enforcement active, or any module implemented unless that evidence exists. Part 8 does not predict the Part 10 outcome.

---

## 6. What Part 10 must not do

- Approve D1–D10, close Q1–Q17, promote proposed Q18–Q20, rewrite or approve ADRs, or alter `idea/`/ledger without the user's explicit action.
- Start implementation, create repositories, implement A5/no-coauthor files or install/configure tools.
- Treat Part 8 designs or Part 9 synthetic simulations as production proof.
- Authorise the development programme on the user's behalf; only the user can do that.
