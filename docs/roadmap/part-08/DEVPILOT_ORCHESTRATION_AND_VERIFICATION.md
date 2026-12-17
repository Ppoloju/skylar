# DevPilot orchestration and verification

**Status:** Part 8 proposed design. **DevPilot is not implemented. D4 is pending. No code, schema, script or write capability was created.** Read-only default is absolute until D4 and separate acceptance evidence exist.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Canonical requirements:** [`DEVPILOT_REQUIREMENTS.md`](../../research/devpilot/DEVPILOT_REQUIREMENTS.md) (preserved; not modified)
**Related:** [`TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md`](TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md), [`CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md`](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md), [`SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md`](SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md), [`PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md`](PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md)

---

## 1. Position and boundary

- DevPilot is a planned **read-only engineering intelligence** subsystem inside **M12 `skylar-module-software-engineering`** (`skylar-module-software-engineering` proposed).
- It is **not** a separate repository, not an 18th module, not an autonomous coding agent and not a seventh AI development tool. No `skylar-module-devpilot` repository is proposed.
- **D4** ("DevPilot read-only inside M12") is **pending**. Part 8 does not approve placement or scope; it preserves the existing proposal. Write access is not approved under any circumstance without the D4 decision and separately verified acceptance criteria.
- DevPilot has **no code, no running service, no write API** today. All capability statements below are proposed requirements (`documentation_only`), not delivered features.
- DevPilot never owns a task, never becomes an implementation owner, never approves a task/recommendation, and never replaces the independent reviewer or the user's approval authority. It produces evidence-backed analysis; humans and the task reviewer decide.

---

## 2. Five evidence classifications (preserved)

Every DevPilot finding, status, claim evaluation and recommendation carries exactly one of these levels:

| Level | Meaning | Minimum evidence required |
|---|---|---|
| `verified` | Checked by DevPilot (or an independent verifier) and passed on the current commit | Commit ID, command, exit code, timestamp, file paths and line numbers or test result |
| `partially_verified` | Some claims/checks passed; others missing or out of scope | List of passed evidence and list of missing/out-of-scope evidence |
| `documentation_only` | A document or README claims it; no code/test proof found | Document path, section or line, and the missing evidence type |
| `agent_reported` | A coding-agent session report says it; not independently checked | Session report path, quoted statement, agent/session ID where available |
| `unverified` | No reliable evidence found or check could not run | Reason the check was skipped or failed |

Rules:

1. A finding cannot be upgraded without new evidence. Documentation and agent statements never become `verified` by wording alone.
2. Tests count only if they ran **after the last relevant file change** and the output is captured. Stale passes are `agent_reported` or `unverified`.
3. DevPilot checks test-file changes for deleted, skipped, emptied or weakened tests; it compares test diffs and reports them.
4. Every finding records: repository, commit/working-tree state, file path(s), line numbers where possible, evidence type, command/tool, timestamp and confidence.
5. "Unknown" is valid and stays visible.
6. Secrets and private content are redacted before storage or report output; secret values never appear.
7. An agent's completion statement is **never** independent verification. Only independent checking (human reviewer, different fixed tool, or approved DevPilot read-only verification) can support `verified`.

---

## 3. The 18 capabilities (preserved scope)

Priority labels "MVP", "Wave 1" and "Wave 2" are relative DevPilot delivery increments inside M12, not calendar promises.

| # | Capability | Required inputs | Output / evidence | Priority |
|---:|---|---|---|---|
| 1 | Repository scanner | Local repo paths, Git metadata, ignore rules | Repo inventory, languages, manifests, size, branch/commit, uncommitted changes; file paths only | MVP |
| 2 | Git change and commit analyser | Git log, diff, status, branch/tag refs | Changed files, diff hunks, author/date, commit IDs, uncommitted work, scope vs claimed changes, commit-message checks | MVP |
| 3 | Source-code and AST analyser | Source files, tree-sitter grammars | Symbols, imports, definitions, references, file/line evidence, syntax-error list | MVP |
| 4 | Dependency and call-graph analyser | AST symbols, manifests/lock files, optional import resolver | Internal call graph, module dependency graph, third-party dependency list, unresolved edges marked; no code execution | MVP |
| 5 | Architecture discovery and diagram generation | Graph, directories, config, docs | Component/package graph, entry points, Mermaid diagrams, proposed-vs-actual differences | MVP |
| 6 | Code quality analyser | Static metrics and optional installed tools (ruff/mypy/ESLint) | Complexity, lint/type findings, dead-code/duplicate signals, command/version/exit code | MVP |
| 7 | Static security analyser | Source, manifests, Git diff; optional Semgrep/Gitleaks/Trivy adapters | Findings with rule ID, severity, file/line, tool version; secret values never stored | Wave 1 |
| 8 | Test discovery and test-impact analysis | Test files, AST, changed files, optional run request | Test list, affected tests, last-run evidence, test diff, skipped/deleted/weakened test flags | MVP |
| 9 | Documentation consistency checker | README/docs, code graph, API routes/config | Claimed vs found features, missing docs, stale paths/commands/status, line references | MVP |
| 10 | Coding-agent session report analyser | Exported session/report files selected by user | Claimed actions, files touched, tests claimed vs observed, unverified claims, timestamps | Wave 1 |
| 11 | Module-wise development tracker | Module map, evidence store, ledger reference (read-only) | Per-module status with evidence level, gaps, blocked checks, last verified commit | MVP |
| 12 | Cross-repository dependency analyser | Multiple repos, manifests, API/event/schema descriptors | Cross-repo edges with exact/ambiguous/unknown confidence; no forced links | Wave 2 |
| 13 | Integration readiness checker | Contract schemas, `/capabilities` snapshots, registry config, tests | Pass/fail checklist for Stage C/D readiness, missing contract fields, incompatible versions | Wave 2 |
| 14 | Open-source reference intelligence | Curated reference register/cache (no live network by default) | Licence, maintenance snapshot, pattern/reuse verdict, source URL and access date; not a package installer | Wave 1 |
| 15 | Development history and decision tracking | ADRs, decisions, commits, reports | Decision timeline, superseded choices, links from decision to code/commit; read-only | Wave 2 |
| 16 | Regression detection | Baseline and current runs, tests, metrics, findings | New failures, new security findings, quality drops, changed public APIs, stale claims | Wave 2 |
| 17 | Next-task recommendation engine | Evidence gaps, dependency order, blocked items, roadmap, acceptance criteria | Ranked next tasks with reason, prerequisites, risk and evidence needed | Wave 2 |
| 18 | Report generation and evidence collection | All findings and commands | JSON + Markdown report, evidence index, exact commands/exit codes, timestamps, redacted paths | MVP |

---

## 4. Orchestration role: how DevPilot supports coordination

DevPilot reads the shared coordination state and repository state, then reports findings. It never changes code, ownership, decisions, packets or Git.

| Coordination need | DevPilot function | Output | Guardrail / limit |
|---|---|---|---|
| Inspect repository state | Capabilities 1–2, 11 | Inventory, branch/HEAD, dirty/untracked inventory, diff summary | Local paths only; no remote writes; redact sensitive paths |
| Understand architecture and module boundaries | Capabilities 3–5 | Symbol/import/call graphs, entry points, proposed-vs-actual module boundary differences | Static only; no repo script execution |
| Read task packets and ownership state | JSON readers + capability 11 | Parsed task/owner/reviewer/scope/status summary with validation errors | Read-only; no packet edits |
| Detect overlapping assignments | Compare `active-work.json` locks, task scopes, branches and file lists | Overlap report: same task two owners, overlapping file globs, unassigned lock, duplicate branch | Cannot resolve or reassign; escalates to coordinator/user |
| Identify duplicate work | Capabilities 2, 4, 12 + task registry | Similar/duplicate tasks or changes with evidence (files/commits/criteria) | Confidence labelled; no forced merge decision |
| Analyse agent completion reports | Capabilities 2, 8, 10 | Claimed vs observed table: files, tests, commands, exit codes; unverified claims | Never upgrades `agent_reported` without independent evidence |
| Verify test evidence | Capability 8 + evidence manifests | Whether tests ran after last edit; exit codes/counts/skips; missing logs; test-file deletion/skipping/weakening flags | Runs tests only when explicitly requested by user/approved task; otherwise static evidence analysis; no state mutation |
| Detect stale evidence | Timestamps, hashes, commit comparison | `stale` / `superseded` warnings with hashes and timestamps | Never rewrites or deletes evidence |
| Identify scope deviations | Capability 2 + task scope | Files changed outside permitted scope, prohibited-path touches, acceptance-criteria drift | Reports only; coordinator/user decides |
| Assess module readiness | Capabilities 4, 11, 13 | Stage C/D readiness checklist with evidence per item and gaps | Readiness label is advisory; gates remain human/authorised |
| Detect dependency conflicts | Capabilities 4, 12, 13 + dependency matrix | Version/contract conflicts, unresolved edges, missing upstream evidence, cycle warnings | Unknown edges stay unknown |
| Recommend next tasks | Capability 17 | Ranked suggestions with prerequisites, risk, evidence needed | Recommendations never self-approved and never auto-assigned; coordinator/user creates task packets |
| Produce cross-repository progress reports | Capabilities 11, 12, 16, 18 | Aggregated JSON/Markdown report: per-repo commit, evidence level, gaps, blockers, duplicates, overlaps | Read-only; no secrets/private content; no status approval |

### 4.1 Ownership and approval boundary

- A DevPilot report is an input to the **independent reviewer**, coordinator or user. It does not mark a task `COMPLETED`, approve an acceptance criterion, approve a PR, close a decision (D/Q), create repositories or release work.
- DevPilot cannot be the implementation owner or a second owner; it has no write ownership.
- A user may use DevPilot to verify completion claims, but the verification record still names the reviewer/evidence source. DevPilot's own findings must meet the same evidence-level rules.
- No write access (code edits, commits, branches, merges, pushes, deployments, repo-script execution, secret access) is enabled without the D4 decision and a separately approved, acceptance-tested change with security review. Part 8 does not request or design write access.

---

## 5. Read-only and non-functional guardrails (preserved)

- **Read-only default:** enforced in code and tested; no write/commit/merge/deploy methods in the default profile; no Git write commands.
- **Portable:** Windows 11 + Python 3.12 + `uv`; no Docker or GPU required.
- **Deterministic static path:** same commit + config + tool versions produce the same findings, except timestamps.
- **Offline by default:** no outbound network. Reference intelligence uses a local curated register. Optional network lookup must be explicit and allow-listed.
- **Safe parsing:** untrusted repo files are data. Never execute repository scripts, build hooks, package installs or notebook cells during analysis.
- **Secret-safe:** skip or redact secret-like files; never put credential values in logs/findings/reports. Redaction is tested with synthetic secret fixtures.
- **Bounded:** per-repo file count/size limits, scan timeouts, ignore rules, no symlink escape or path traversal.
- **Traceable:** every finding links to source evidence and carries a verification level.
- **Extensible:** parser/tool adapters with clear interfaces and failure isolation.
- **Local-first:** source stays on the machine; optional LLM use sends only selected, redacted context and requires explicit configuration (and cloud use remains subject to D7).
- **No secrets/vault/DB:** DevPilot does not access the vault, central DB, `.env`, API keys or private user content beyond the approved repository/task/evidence inputs.

---

## 6. Standard report sections (preserved)

Every DevPilot report contains: (1) scope — repos, commits, branch, uncommitted state, time window, config/tool versions; (2) what changed — files, commits, diffs, untracked files redacted; (3) claimed vs observed; (4) tests — commands, exit codes, counts, skipped/failed, last-run vs last-edit, test-file diff; (5) quality — lint/type/metric deltas; (6) security — static findings/secret-scan result without values; (7) architecture and dependencies — diagrams, new/changed/unresolved edges; (8) contract/integration readiness; (9) verification table with one of the five levels per capability/claim; (10) risks and limitations — checks not run and why; (11) recommended next tasks — ordered, with prerequisites and evidence needed; (12) evidence appendix — file paths, line numbers, redacted outputs, commit IDs, timestamps.

---

## 7. Acceptance criteria (preserved; not yet met)

DevPilot passes its first verification only when **all** are true (checkboxes stay unticked until evidence exists):

- [ ] A bundled sample repository is scanned offline with no network and no GPU.
- [ ] Output includes repository inventory, Git changes, AST symbols, dependency graph, test discovery, docs consistency and a verification table.
- [ ] Every finding has file/line or command evidence and one of the five evidence levels.
- [ ] A synthetic stale test-pass report is correctly marked not verified.
- [ ] A deleted/skipped test is flagged.
- [ ] A synthetic secret fixture is redacted and no value appears in logs, JSON or Markdown.
- [ ] Static analysis does not execute repository code or install dependencies.
- [ ] Path traversal, symlink escape and oversized file cases fail safely.
- [ ] Two consecutive runs on the same clean commit produce matching static findings (except timestamps).
- [ ] Markdown and JSON reports are valid and reference the same evidence IDs.
- [ ] Read-only tests show no repository modification and no Git write command is called.
- [ ] Clean clone installs with `uv sync`, runs tests, and passes `/health`, `/capabilities` and one capability.

These 12 criteria are the acceptance baseline for any later authorised M12/DevPilot implementation task. Part 8 did not implement or test them. DevPilot's marker in Part 9 simulations is `not_implemented`.

---

## 8. Non-goals for the first delivery (preserved)

No automatic code edits, commits, merges, pushes or deployments; no autonomous coding agent; no remote code upload or cloud LLM by default; no full semantic code understanding in the first version (deterministic AST/graph evidence first); no vulnerability exploitation or live cloud inspection; no replacement of E08/M02/M11/E09/M14/M15.

---

## 9. Interim verification when DevPilot does not exist

Until DevPilot is approved and built, multi-tool work uses manual independent verification by a different fixed tool or the human reviewer:

1. Reviewer reads the task packet and acceptance criteria.
2. Reviewer inspects the actual repo/branch/commit/working tree and diff (**not** only the completion report).
3. Reviewer checks tests ran after the last edit; re-runs relevant commands where practical; records exit codes/counts/skips.
4. Reviewer maps each acceptance criterion to evidence and assigns one of the five levels; unsupported claims stay `agent_reported`/`unverified`.
5. Reviewer checks test diffs for deleted/skipped/weakened tests, scope deviations, prohibited paths, secrets and commit metadata (no AI trailers, identity mode).
6. Reviewer records discrepancies and a decision (accept/reject/block) in the review record. A second tool cannot be the owner of the same task simultaneously; a reviewer is read-only.

DevPilot (when approved) automates parts of this read-only verification; it does not replace independent review accountability or user approval. Part 8 only specifies this; Part 9 simulates it (for example SIM-41 and the review scenarios).

---

## 10. Part 9 validation and Part 10 verification hooks

Part 9 must include (see [`PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md`](PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md)):

- **SIM-41:** DevPilot read-only audit of a synthetic task completion — demonstrates the five evidence levels, stale-claim detection, scope-deviation detection and no write/approval; marked design/dry-run because DevPilot is not implemented.
- Review/ownership scenarios (SIM-14, SIM-29, SIM-30) must show that an agent completion claim alone never completes a task and that the independent reviewer catches false/incomplete claims.
- Security simulation SIM-32/SIM-33 must assert DevPilot cannot write, commit, push, access secrets or approve.

Part 10 must verify (see [`PART_10_FINAL_VERIFICATION_MAPPING.md`](PART_10_FINAL_VERIFICATION_MAPPING.md)): D4 decision recorded; DevPilot placement inside M12 preserved; all five evidence levels and minimum evidence rules present and consistent; read-only guardrails in the design/task packet; no write capability without D4 and accepted evidence; 12 acceptance criteria owned by an authorised M12 task; no separate DevPilot repository; no secret/vault access. Part 10 cannot approve write access or implementation; only the user can authorise.

---

## 11. Limits and open items

- D4 is pending; M12 is `BLOCKED` for implementation in Part 7 pending D4 and Wave 0 evidence schema. No DevPilot slice is authorised.
- DevPilot report/evidence schemas, the evidence store and the task-packet validation contract must be built under the relevant M12/Wave 0 tasks after approval; they are not created here.
- Optional static-analysis tool adapters (Semgrep/Trivy etc.) relate to Q6 and licence review; none are installed or approved.
- All DevPilot capability claims are `documentation_only`; Part 9 cannot mark a DevPilot capability `verified` because no implementation exists.
