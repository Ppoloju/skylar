# Part 8 decision and requirement traceability

**Status:** Part 8 traceability record. **No decision or open question was approved, closed, renumbered, added or removed.** Canonical register: [`APPROVAL_DECISION_REGISTER.md`](../part-04/APPROVAL_DECISION_REGISTER.md).
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Related:** [`PART_08_FINAL_REPORT.md`](../../archive/reports/part-08/PART_08_FINAL_REPORT.md), [`TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md`](TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md), [`PART_10_FINAL_VERIFICATION_MAPPING.md`](PART_10_FINAL_VERIFICATION_MAPPING.md)

---

## 1. Source authority and numbering

The source-of-truth hierarchy in [`SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](../part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md) governs. Authoritative requirements and decision status come from `idea/` and the canonical Part 4 register. This Part 8 document maps to them and does not replace them.

Canonical numbering follows the Part 4 register as verified in Part 7 (`PART_07_FINAL_REPORT.md` §22). Note: the Part 6 reconciliation's Q index merges Q7/Q8 and shifts later numbers (P7-B09); this document uses the canonical register numbering.

**All D1–D10 are pending. All Q1–Q17 are open.** Proposed Q18–Q20 remain outside the official register and unapproved.

---

## 2. Part 7 findings and blockers mapped to Part 8

| Part 7 ID | Finding (from Part 7 report/blockers) | Part 8 response | Status after Part 8 |
|---|---|---|---|
| **P7-B01** | D1–D10 pending; Q1–Q17 open; no implementation authorisation | Decision gates embedded in task packets (§3), ownership transfer must not bypass pending decisions, full D/Q mapping here; no approval given | Open; unchanged |
| **P7-B02** | Contract v1 draft; no frozen schemas, fixtures, contract-test kit, module token/registry/`ModuleClient` | Orchestration architecture uses Contract v1 as a future dependency; task packets require contract/gate status; Part 9 includes contract+adapter proof scenario (SIM-38); no schema/kit created | Open; design mapped |
| **P7-B03** | `tasks.py check` exits 1 at Ruff (6 errors; 2 untracked eval scripts); A1/Q1 | Pre-work checks and completion evidence require a valid baseline; E08 naming registry flags blocked by A1/Q1/P7-B03; SIM-28/SIM-31-type checks; Part 10 verifies baseline; no fix made | Open; flagged in registry and Part 9 |
| **P7-B04** | ADR-019–026 status conflict: `idea/part-10-appendices-g-m.md:529-577` written as decisions, uncommitted, vs pending D1–D10 | Explicit conflict section (§6); agents stop and escalate when a task depends on ADR-019–026 architecture; no ADR/register edit | Open; preserved as HIGH governance issue |
| **P7-B05** | P6-04/A3: README claims web research works; no route/UI; E11 not wired | E11 registry entry records "package exists in monolith, not wired to API/UI; A3/Q13"; Q13 mapping; E11 blocked pending D1 | Open; documented |
| **P7-B06** | HSTS claim false in docs/code; unused `ANTHROPIC_API_KEY`; A2/Q14 | E09 registry entry flags blocked by A2/Q14; Q14 mapping; DevPilot/security docs preserve no weakening; no code change | Open; documented |
| **P7-B07** | E09 policy/audit/egress interface ownership gap blocks E07/E11 | Registry and orchestration architecture identify E09 policy/audit adapter dependency for E07/E11; D-mapping flags interface owner as precondition; SIM-38/SIM-40-type handoff includes it | Open; mapped |
| **P7-B08** | Threshold gaps: M01/M03 lack numeric margins; M06/M07/M09/M17 need explicit acceptance thresholds | Task packet acceptance criteria must be measurable with check method/evidence; registry notes flag these; Task assignment check #7 stops ambiguous criteria; Part 9 SIM-30 covers incomplete AC | Open; governance control added |
| **P7-B09** | Part 6 Q-index mismatch (merged Q7/Q8, shifted Q8–Q17) | This document uses canonical Part 4 numbering; noted in §1; no Part 6 file edited | Open; use canonical register |
| **P7-B10** | `docs/` untracked; uncommitted benchmark/ADR/eval work; preservation risk | Finding P8-F02; shared-state doc covers Git visibility and user-mediated bundle fallback; Q17/proposed Q18 mapping; Part 8 did not commit/stage/move | Open; preserved |
| **P7-B11** | A5 `.github/workflows/no-coauthor.yml` and `backend/scripts/sync_agent_rules.py` missing | Finding P8-F05; full enforcement design and A5 acceptance criteria in [`GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md`](GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md); no files implemented | Open; **design complete, enforcement not implemented** |
| **P7-B12** | Roadmap A gates open: A2 HSTS/key, A7 Phase 12/Gate 12, A8 PostgreSQL, A9 clean security/E2E/check | Decision/dependency mapping; registry flags; Part 10 verification list; no gate executed or waived | Open |

Additional findings carried from the Part 8 brief and verified/recorded in this package: **P8-F01** (Jules unavailable — wind-down 2026-12-31, read-only since 2026-11-11), **P8-F02** (coordination state untracked), **P8-F03** (hosted-agent co-author defaults), **P8-F04** (Part 7 module-title drift vs canonical catalogs), **P8-F05** (A5 missing), **P8-F06** (quota facts point-in-time/unpublished), **P8-F07** (training/data defaults differ), **P8-F08** (Part 6/7 governance issues open). See [`README.md`](README.md) §5.

---

## 3. D1–D10 — pending decisions

For each item: effect on agent coordination, whether it blocks a specific tool integration, whether it blocks a specific repository workflow, and whether a provisional design can be documented without approval. All are **PENDING**; none is approved by Part 8.

| ID | Subject (canonical) | Status | Effect on agent coordination | Blocks a tool integration? | Blocks a repository workflow? | Provisional design allowed? | Exact approval needed before implementation |
|---|---|---|---|---|---|---|---|
| **D1** | E11 research boundary | Pending | E11 tasks cannot be assigned; E05/E07 boundaries with research remain conditional; multi-tool handoff for E11 unavailable | No tool directly; blocks E11 work by any tool | Yes — E11 repo creation/scope (28 vs 27); E11 desktop/cloud handoff | Yes — registry documents proposed `skylar-module-research` and the no-E11 fallback (proposed Q19) | User approves E11 scope/repository or rejects it with an explicit fallback; register updated |
| **D2** | 28 module repositories + central = 29, staged/just-in-time creation | Pending | Determines where agents work; without it no module repository may be created or handed off | Indirect — tool access to module repos assumes D2 repo model | Yes — all module repo creation and the repository-creation workflow (registry §7 step 1) | Yes — registry + incremental creation workflow proposed, not executed | User approves repository count and staged/just-in-time model; D10 names |
| **D3** | SentinelMind inside M14, mock-only | Pending | SentinelMind tasks blocked; no agent may run it live; mock-only guard required in handoffs | No (not a coding tool), but SentinelMind cannot be delegated | Yes — M14 layout/integration readiness; no separate SentinelMind repo | Yes — registry keeps SentinelMind inside `sentinelmind/`, mock-only, `allowed_hosts: []` | User confirms placement and mock-only/live gates; Q12 timing; A7 before any live work |
| **D4** | DevPilot read-only inside M12 | Pending | M12/DevPilot tasks blocked; DevPilot cannot be assigned or used as verifier of record until approved | No — DevPilot is not a seventh tool; blocks M12 repo/MVP | Yes — M12 start/scope; no separate DevPilot repo | Yes — [`DEVPILOT_ORCHESTRATION_AND_VERIFICATION.md`](DEVPILOT_ORCHESTRATION_AND_VERIFICATION.md) preserves read-only proposal | User approves read-only placement/scope (Option B); any write access needs separate explicit decision + accepted evidence |
| **D5** | HTTP contract v1 + additive additions; Wave 0 freeze | Pending | Agents cannot integrate modules; task packets must record draft contract status; handoffs across module/central boundary blocked | Indirect — tool work on Contract v1/adapters requires it | Yes — Wave 0 contract freeze, module Stage C/D/E, integration | Yes — orchestration references Contract v1 as future pin; no schema created | User approves contract scope/additional fields and authorises freeze after kit/tests pass |
| **D6** | Scoped per-module bearer tokens | Pending | Central↔module auth for multi-tool work; token handling rules unchanged (no secrets to agents) | No direct tool integration; blocks module integration | Yes — central C1 registry/token/adapter workflow | Yes — architecture assumes scoped tokens when approved; security doc defines least privilege | User approves token model (issuance/hashing/rotation/revocation/401/403 tests) |
| **D7** | Technology defaults (Python/FastAPI/Pydantic/uv/pytest; SQLite/JSONL first; CPU-first; etc.) | Pending | Agents cannot rely on defaults as approved; provisional work only if task explicitly permits; cloud/sandbox permissions default deny | Yes — free/paid plan and cloud/sandbox use; any tool requiring unapproved tech/cloud is restricted | Yes — templates, dependencies, licences before repo creation | Yes — documents label defaults as proposed; Part 8 uses CPU/fake/₹0 baseline | User approves technology/cloud defaults and licence implications |
| **D8** | Waves 0–4 / Wave 1A / E09/E10 timing | Pending | Determines task order, repo cohort, which tool is assigned first; no queue/dispatch enforcement yet | Indirect — tools available per wave/approval | Yes — wave gates, repository creation order, first slice | Yes — Part 9 scenarios use dry-run/simulated wave gates | User approves wave baseline/timing and task selection |
| **D9** | MCP optional, off by default | Pending | Agents must not assume MCP integration; HTTP primary; no MCP tool exposure | Yes — would restrict any MCP-based tool integration; no MCP in baseline | Yes — `/capabilities` MCP flag semantics and security review | Yes — architecture assumes HTTP primary and MCP off | User approves MCP optional/off; security review before any enablement |
| **D10** | Canonical repository names/layout/profiles | Pending | Repo names/descriptions are proposed; handoff records them as proposed; no repo creation/rename | Indirect — tools work only in approved repos | Yes — repository naming/creation, layouts, profiles, templates | Yes — full registry in [`REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`](REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) as proposal | User approves exact names, layout and profile timing (with D2, Q11) |

### 3.1 Effect on tool integration

- No coding-tool integration with a module repository is authorised before the relevant decisions above and user authorisation. Freebuff/Devin/Antigravity/Copilot can be used for planning/documentation only if the user explicitly authorises that bounded work; Part 8 itself authorises none.
- Jules integration is additionally blocked by unavailability (P8-F01), independent of decisions.
- Any tool whose default attribution settings cannot be made compliant is restricted from commit-authorised work (P8-F03; commit policy §3.1).

---

## 4. Q1–Q17 — open questions (canonical numbering)

All are **OPEN**. "Provisional design allowed?" means Part 8 may document the coordination approach without deciding the question; implementation needs the approval listed.

| ID | Subject (canonical) | Status | Effect on agent coordination | Blocks a tool integration? | Blocks a repository workflow? | Provisional design allowed? | Approval needed before implementation |
|---|---|---|---|---|---|---|---|
| **Q1** | Fix baseline lint/format in untracked eval scripts (`tasks.py check` red) | Open | E08/extraction tasks blocked; agents must not build on red baseline; E08 repo naming entry flags blocked | No direct; restricts tool assignment for extraction | Yes — A1 gate before extraction/repo template validation | Yes — flagged in registry/task checks | User approves fix/track/relocate preserving data; A1 evidence |
| **Q2** | Default licence for new module repositories | Open | Agents need licence file/heading in templates; no legal choice implied | No | Yes — repo creation step 5/9; template | Yes — registry uses "MIT default pending Q2" only as proposal | User approves default licence |
| **Q3** | Repository visibility | Open | Determines whether cloud agents/Codespaces can access a repo and training/egress risk | Yes — cloud tools restricted on public/private rules | Yes — repo creation/visibility and data-class permissions | Yes — private-first proposed, not approved | User approves visibility policy |
| **Q4** | Port allocation / data directory convention | Open | Affects Codespaces/local workspace and module config handoffs | Indirect (environment access) | Yes — Wave 0 templates/config and module runtime | Yes — orchestration avoids fixed ports; security doc uses scoped environment rule | User approves convention before templates/module work |
| **Q5** | Optional Phoenix trace UI | Open | No effect on core coordination; M02 optional tooling only | No | No for core; affects M02 optional scope | Yes — not assumed | User decides when M02 Stage A is considered |
| **Q6** | Semgrep/Trivy required or optional? | Open | Affects M12/M13/M14 security scope and optional tool adapters; licences | No — no tool integration dependency | Affects M12/M13/M14 repo scope/acceptance | Yes — security doc assumes optional adapters; no scanners installed | User approves required/optional + licence review |
| **Q7** | Confirm Corsair identity | Open | None (study-only citation); no implementation impact | No | No | Yes — not used in orchestration | User confirms citation identity |
| **Q8** | Confirm Hindsight owner/URL | Open | None (study-only citation) | No | No | Yes — not used in orchestration | User confirms citation |
| **Q9** | First slice: full Wave 1A or smaller subset | Open | Determines first task packets, repo cohort and which tool is assigned first | Indirect — assignment order only | Yes — first repo creation/selection | Yes — Part 9 simulates both full and subset paths | User selects first slice (with D8/Part 10 authorisation) |
| **Q10** | Oracle Always Free ARM VM for Java (optional) | Open | None required; if used, would be a cloud environment requiring security/data review | Indirect — could affect SentinelMind environment, not a required tool | No for baseline; optional environment | Yes — baseline ₹0 local-first; not required | User decides separately; no paid commitment |
| **Q11** | Repository profiles now or at repo creation | Open | Agents need consistent repo identity/description; profiles absent now | No | Yes — repo creation/template (no `docs/architecture/repositories/` created) | Yes — registry holds proposed names/descriptions; profiles deferred | User approves timing and profile content at creation |
| **Q12** | Include SentinelMind immediately or after M14 base/Phase 12 | Open | SentinelMind tasks remain blocked/deferred; no agent assignment | No | Yes — M14/SentinelMind work order | Yes — mock-only spec preserved; no runtime | User approves timing after D3/A7 |
| **Q13** | Resolve A3 research README vs route/UI | Open | E11 integration claims/handoffs must mark research not wired; agents must not claim it works | Indirect — E11 tool work blocked | Yes — E11 Stage D/E and README honesty | Yes — registry/README mismatch documented | User chooses doc correction first or separately approved wiring |
| **Q14** | Resolve A2 HSTS vs docs + unused key | Open | E09/remote tasks blocked; security docs not trusted for HSTS claim until fixed | Indirect — remote/cloud exposure tool use | Yes — E09/remote/Phase 12 gates | Yes — no weakening; flagged in registry | User chooses conditional HSTS with tests or doc correction + key cleanup |
| **Q15** | Close A6 Phase 6B (Figma/real mic) or defer | Open | E06 Stage E claims limited; voice task handoffs must record deferral | Indirect — affects E06 acceptance/claims | Yes — E06 Stage E/gate | Yes — E06 registry flags Q15/A6 | User closes or defers with recorded consequence |
| **Q16** | Implement A5 no-coauthor workflow/rule sync | Open | Multi-tool delegation needs automated enforcement; policy designed, not enforced | Yes — commit-authorised tool use without CI enforcement is restricted/risky | Yes — repository template/CI per repo; delegation gate P12 | Yes — full design + A5 acceptance criteria in commit policy | User authorises A5 implementation (later stage, not Part 8) with tests |
| **Q17** | Disposition of uncommitted benchmark/ADR/eval work | Open | Shared state visibility/handoff baseline; agents cannot see uncommitted files in another environment | Indirect — all cloud/isolated tool handoffs | Yes — Git baseline before branches/repos | Yes — preservation rules; user-mediated bundle fallback documented | User decides commit/preserve/disposition; deliberate Git action only |

---

## 5. Proposed Q18–Q20 (outside the official register; unapproved)

| Proposed ID | Subject | Status / handling | Part 8 reference |
|---|---|---|---|
| **Q18 (proposed)** | Commit `docs/` tree / structure | Outside official register; not promoted; `docs/` remains untracked; related to Q17 | Shared-state doc §7; finding P8-F02 |
| **Q19 (proposed)** | E11 fallback if D1 is rejected (no permanent home) | Outside official register; gap remains open; registry shows the alternative (no E11 repo, 27 module repos, research stays central pending a home) | Registry E11; D1 mapping |
| **Q20 (proposed)** | Blueprint re-baseline policy | Outside official register; blueprint unchanged | No blueprint edits by Part 8 |

Part 8 did **not** add Q18–Q20 to the official register. If the user wants them official, that is an explicit user action on the canonical register.

---

## 6. ADR-019–026 status conflict

**Verified conflict (P7-B04):** `idea/part-10-appendices-g-m.md:529-577` contains ADR-019–026 written as accepted decisions (central orchestrator, 28 boundaries, mock-only SentinelMind, scoped tokens and related architecture). The file is uncommitted pre-existing work and D1–D10 remain pending. `idea/` outranks derived docs, so the conflict cannot be resolved by choosing the preferred document.

**Part 8 position:**

- Preserve the conflict explicitly; do not rewrite ADRs, do not mark them accepted/superseded, do not approve D1–D10 on their behalf.
- Do not silently resolve it in the registry, task packets or architecture. Where Part 8 proposes something that matches ADR content (for example central orchestrator, 28 repos, SentinelMind inside M14 mock-only, scoped tokens), it is still marked **proposed/pending**.
- **Agent escalation path:** if a task packet, acceptance criterion, dependency or implementation step depends on an ADR-019–026 architecture decision (or any ADR conflicting with the register), the agent must stop, record `BLOCKED — ADR/decision conflict`, cite the specific ADR and pending D/Q, and escalate to the coordinator → user. It must not cite the ADR as approved authority to proceed.
- Before final implementation authorisation, the user must align ADR status with the decision register (Part 10 verification item). Until then, affected tasks remain blocked; unaffected documentation/simulation work may proceed as explicitly authorised.

---

## 7. Existing standards and documents mapped

| Part 8 topic | Existing canonical input preserved | How Part 8 relates |
|---|---|---|
| No AI attribution trailers / commit only when asked | [`CONTRIBUTING.md`](../../../CONTRIBUTING.md) | Extended into uniform `type(scope): short description` convention, truthful identity modes, tool-default controls and enforcement design; nothing weakened |
| Coordination workflow / task packet | [`AI_TOOL_COORDINATION_WORKFLOW.md`](../part-05/AI_TOOL_COORDINATION_WORKFLOW.md), [`AI_DEVELOPMENT_TOOL_ALLOCATION.md`](../part-04/AI_DEVELOPMENT_TOOL_ALLOCATION.md) | Detailed into machine-readable task packet, lifecycle, single-owner lock, reviewer and DevPilot verification; no competing state |
| Module development lifecycle (19 stages) | [`MODULE_DEVELOPMENT_LIFECYCLE.md`](../part-05/MODULE_DEVELOPMENT_LIFECYCLE.md) | Task lifecycle complements it; ledger updated only by authorised process at stage 19 |
| PR / release workflow | [`PULL_REQUEST_AND_RELEASE_WORKFLOW.md`](../part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md) | Branch protection, PR checklist, no agent push/merge/deploy, no AI trailers in branch/PR/merge |
| Source of truth | [`SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](../part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md) | Shared-state authority matrix and conflict handling reference it |
| Decision register | [`APPROVAL_DECISION_REGISTER.md`](../part-04/APPROVAL_DECISION_REGISTER.md) | Canonical D/Q mapping; register unchanged |
| Ledger | [`idea/part-06-implementation-plan.md`](../../01-idea-and-vision/idea/part-06-implementation-plan.md) | Only implementation-status ledger; coordination state never overrides; unchanged |
| Module/repository plan | [`MODULE_REPOSITORY_PLAN.md`](../../architecture/MODULE_REPOSITORY_PLAN.md), catalogs, blueprint | Registry uses canonical names/repos and flags Part 7 title drift (P8-F04) |
| DevPilot | [`DEVPILOT_REQUIREMENTS.md`](../../research/devpilot/DEVPILOT_REQUIREMENTS.md) | Five evidence levels, 18 capabilities, 12 acceptance criteria and read-only scope preserved; D4 pending |
| Security gates | Part 5/Part 7 security audits | Least-privilege model, data classes, no weakening, SentinelMind/DevPilot boundaries preserved |
| Roadmap A / Wave 0 | [`EXISTING_SKYLAR_STABILISATION_ROADMAP.md`](../part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md), [`ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`](../part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md) | A1/A2/A3/A5/A6/A7/A8/A9 remain open; Part 9 adds handover scenarios; no gate executed |

---

## 8. Requirement traceability (Part 8 brief → deliverables)

| Part 8 brief section | Requirement | Covered in |
|---|---|---|
| §1 Objective | Tool-independent continuity; switch at limits without restart | README, ORCHESTRATION_ARCHITECTURE, SHARED_PROJECT_STATE, CROSS_AGENT_HANDOFF, QUOTA |
| §3 Fixed ecosystem | Exactly six tools; Codespaces environment; research labels; roles/permissions; user override | AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX, ORCHESTRATION_ARCHITECTURE |
| §4 Shared state | Tool-independent source of truth, hierarchy, conflict handling, machine-readable Git-based state | SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH, ORCHESTRATION_ARCHITECTURE |
| §5 Continuity/handoff | Handoff example, complete handoff packet, receiver verification, uncommitted work, ownership transfer | CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION, ORCHESTRATION_ARCHITECTURE |
| §6 Task lifecycle | Task fields, assignment checks, one owner, reviewer, splitting | TASK_PACKET_AND_LIFECYCLE_SPECIFICATION |
| §7 Branch/repo/workspace isolation | Main protection, task branches/worktrees, Codespaces, resume, central integration authority | ORCHESTRATION_ARCHITECTURE, CROSS_AGENT_HANDOFF, SECURITY, GIT_COMMIT |
| §8 DevPilot | Read-only inside M12, five levels, 18 capabilities, 12 criteria, no write without D4 | DEVPILOT_ORCHESTRATION_AND_VERIFICATION |
| §9 Repository registry | Naming convention, 29 entries with all fields, E11/D1 alternative, incremental creation workflow | REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY |
| §10 Commit/no-coauthor | Uniform messages, truthful authorship, absolute no-coauthor, enforcement design, A5 criteria | GIT_COMMIT_AND_NO_COAUTHOR_POLICY |
| §11 Security/privacy | Least privilege, secrets, local/cloud, SentinelMind/DevPilot restrictions | SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE |
| §12 Quota/continuity | ₹0 target, hardware baseline, same-day fallback, resource allocation, monitoring | QUOTA_AND_RESOURCE_FALLBACK_STRATEGY, AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX |
| §13 Failure governance | 15 scenarios with detection/stop/owner/recovery/evidence/escalation/approval/rollback | FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE |
| §14 Decision governance | D1–D10/Q1–Q17 mapping, proposed Q18–Q20 separate, ADR conflict, escalation | This document; task-packet decision gates |
| §15 Part 9 simulation | Scenarios 1–36 + Part 7 additions with measurable criteria | PART_09_SIMULATION_AND_ACCEPTANCE_PLAN |
| §16 Part 10 verification | What Part 10 must verify; user-only authorisation | PART_10_FINAL_VERIFICATION_MAPPING |
| §17 Deliverables | 16 package docs + final report + report index | Package; PART_08_CHANGE_REGISTER |
| §18 Quality validation | Deliverable, link, registry, restrictions, validation evidence | PART_08_CHANGE_REGISTER; PART_08_FINAL_REPORT §validation |
| §19 Scope restrictions | No implementation, scripts, workflows, repos, commits, ledger/idea edits | All docs; PART_08_CHANGE_REGISTER; final report |
| §20 Verdict | One verdict with evidence | Final report (`COMPLETE_WITH_FINDINGS`); README |

---

## 9. Escalation for pending decisions during agent work

1. Agent encounters a pending D, open Q or unresolved ADR conflict that affects its task → stop writes, preserve state, record the exact ID(s) and why the task cannot proceed (`BLOCKED`).
2. Coordinator checks canonical status; the task is not "worked around" with a preferred interpretation.
3. User decides in the canonical register (or confirms a documented deferral with consequences); the coordinator records the reference in the task packet/handoff; work resumes only if the decision permits it.
4. Agents and Part 8 documents never change decision status, never promote proposed Q18–Q20, never approve ADRs and never treat a provisional design as approval.
5. If two authoritative sources conflict, agents stop and escalate per [`SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md`](SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md) §3; they do not choose the interpretation that suits the task.
