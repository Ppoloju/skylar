# Decision and approval blockers

**Status:** Part 7 audit of pending decisions and blockers. **This document does not change any decision or question status and is not a second decision register.**
**Date:** 2026-12-17
**Canonical register:** [`APPROVAL_DECISION_REGISTER.md`](../part-04/APPROVAL_DECISION_REGISTER.md)
**Research-side register:** [`RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md`](../../research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md)
**Part 6 reconciliation:** [`DECISION_AND_OPEN_QUESTION_RECONCILIATION.md`](../part-06/DECISION_AND_OPEN_QUESTION_RECONCILIATION.md)

---

## 1. Status rules applied

1. A recommendation is not an approval.
2. Only explicit user approval recorded in an authoritative decision record changes a status.
3. D1–D10 remain **pending**; Q1–Q17 remain **open**; proposed Q18–Q20 remain outside the official register.
4. Part 7 did not promote, approve or resolve any item.

**Register discrepancy recorded:** `docs/roadmap/part-06/DECISION_AND_OPEN_QUESTION_RECONCILIATION.md:30` lists Q7 as "Corsair/Hindsight identity" and shifts Q8–Q17 relative to the canonical Part 4 register (which has separate Q7 Corsair and Q8 Hindsight, Q9 Wave 1A, Q10 Oracle, Q11 profiles, Q12 M14 timing, Q13 research route, Q14 HSTS, Q15 Phase 6B, Q16 no-coauthor, Q17 uncommitted files). The canonical Part 4 register governs. This is a documentation defect, not a change of status.

---

## 2. D1–D10 — pending approval

| ID | Subject / current proposal | Status and evidence | Dependencies and impact if unresolved | What it blocks | Recommended action | Required user approval |
|---|---|---|---|---|---|---|
| **D1** | E11 `skylar-module-research` boundary | **Pending** — both registers; ADR-022 added uncommitted, not approved | Determines whether count is 28 or 27 module repos; affects E05/E07 ownership and E11 Wave 1A | E11 repo creation, E11 contract, E05/E07 boundary freeze | Approve E11 with separate egress/SSRF owner, or reject and use proposed Q19 fallback | Explicit yes/no + fallback decision |
| **D2** | 28 module repositories + central `skylar` = 29 total, staged creation | **Pending** | Sets target repo count and maintenance model; affects D10, naming, CI templates | All module repository creation and registry target catalog | Approve target count with just-in-time cohorts and wave gates | Explicit approval |
| **D3** | SentinelMind stays inside M14, mock-only, at `sentinelmind/` | **Pending** | Determines M14 layout, Java/Python resource model and SentinelMind gates | M14 final scope; SentinelMind runtime planning | Confirm mock-only placement inside M14; no separate repo | Explicit confirmation |
| **D4** | DevPilot is a read-only subsystem inside M12 (Option B) | **Pending** | Determines M12 scope and 18-capability delivery; affects Wave 1A M12 MVP | M12 MVP start and DevPilot scope/architecture | Approve Option B read-only scope; keep write actions excluded | Explicit approval |
| **D5** | HTTP contract v1 + Part 3 additions; freeze in Wave 0 | **Pending** — contract is `1.0-draft` | Affects every module API, SSE, idempotency, provenance, evidence and contract tests | Wave 0 and every Stage A/C HTTP module | Approve scope and authorise Wave 0 schema/fixture freeze; freeze before module coding | Explicit approval |
| **D6** | Scoped per-module bearer tokens on loopback, hashed at rest, rotation/revocation | **Pending** | Sets central auth and module-to-module security; existing system has user/device auth only | Wave 0 security design and central `ModuleClient` | Approve token model with explicit note it is least privilege, not an OS sandbox | Explicit approval |
| **D7** | Per-module technology defaults (Python 3.12 / FastAPI / Pydantic / `uv` / pytest; SQLite/JSONL first; optional heavy libs; Java only SentinelMind) | **Pending** | Determines toolchain, dependencies, licence checks and resource profile | Wave 0 templates, Stage B scaffolding, dependency selection | Approve defaults; require per-module licence review before heavy additions | Explicit approval |
| **D8** | Waves 0–4 order, Wave 1A first slice, E09/E10 stay central longer | **Pending** | Determines repo creation order and critical path | Roadmap B start, task assignment, repo cohorts | Approve wave baseline with review at each gate; note E09 interface issue in P7-B07 | Explicit approval |
| **D9** | MCP optional and off by default; HTTP primary | **Pending** | Determines `/capabilities` MCP flag semantics and attack surface | Contract freeze and future MCP adapter decisions | Approve optional/off; require security review before any MCP adapter | Explicit approval |
| **D10** | Canonical names `skylar-module-<name>`, `skylar`; docs layout; profiles created at repo creation | **Pending** | Determines names, registry schema, documentation structure and templates | Repository template, registry config and repo creation | Approve exact names/layout; create profiles just-in-time when repos are approved | Explicit approval |

---

## 3. Q1–Q17 — open questions (canonical numbering)

| ID | Question | Current lean / recommendation | Needed before | Status | Impact if unresolved | Required action |
|---|---|---|---|---|---|---|
| **Q1** | Fix baseline lint/format failures in untracked `eval_memory.py` and `model_compare.py`? | Fix formatting/lint and preserve benchmark data; do not discard scripts | Any E-module extraction; A1 | Open | `tasks.py check` stays red; blocks extraction and template adoption | User authorises A1 disposition (fix/track/relocate) |
| **Q2** | Default licence for new module repos? | MIT unless dependency requires different; record third-party notices | Repository creation | Open | Cannot publish/licence module repos cleanly | Approve licence policy |
| **Q3** | Repository visibility? | Private first; publish after secret/privacy/licence review | Repository creation | Open | Affects Actions quota and exposure | Approve visibility policy |
| **Q4** | Port allocation and data directory per module? | `127.0.0.1:8801–8828`; `8710/8711` reserved for SentinelMind; `${SKYLAR_HOME}/modules/<id>` | Wave 0 config/template | Open | Registry/config and demos cannot freeze | Approve port/data convention |
| **Q5** | Adopt optional Phoenix trace UI for M02? | Defer; start with SQLite/OTel-compatible spans; review ELv2 if used | M02 build | Open | No effect on core M02 CPU demo; affects optional adapter | Decide at M02 Stage A |
| **Q6** | Are Semgrep/Trivy required or optional adapters? | Optional adapters; Gitleaks mandatory; absent scanner is `unverified` | M12/M13/M14 build | Open | Affects security scanner scope and CI runtime | Approve optional status/licence review |
| **Q7** | Confirm Corsair identity `corsairdev/corsair`? | Study only; no dependency | Future reference update | Open | Non-blocking; citation ambiguity only | Confirm only if cited or adopted |
| **Q8** | Confirm canonical Hindsight owner/URL (`vectorize-io/hindsight` vs `hindsightai/hindsight`)? | Study only; verify before citing | Future reference update | Open | Non-blocking; citation ambiguity only | Confirm only if cited or adopted |
| **Q9** | First coding slice: Wave 1A (M12 MVP + E03 + E08 + E11 if approved) or smaller subset? | Smaller subset: E03 + adapter proof first; add M12 if D4; E08 after A1; E11 after D1/A3 | Wave 1 start | Open | Determines first task packets and repo cohort | Approve slice after reading `FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md` |
| **Q10** | Oracle Always Free ARM VM for Java/demo hosting? | Not required; architecture must not depend on it | SentinelMind hosting decision | Open | No blocker; keep architecture laptop/CI-first | Decide if Java demo hosting is wanted |
| **Q11** | Generate `docs/architecture/repositories/` profiles in Part 4 or at repo creation? | Just-in-time at repo creation | Repo creation | Open | Avoids premature files; affects template timing | Approve just-in-time profile rule |
| **Q12** | Include SentinelMind immediately in M14 or only after M14 base + Phase 12? | M14 base first; SentinelMind later after A7 | M14 Wave 3 | Open | Prevents premature heavy Java/Python scope | Confirm deferral rule |
| **Q13** | How to resolve A3: missing `/api/research` & UI vs README claim? | Update README/Phase 8 notes to library-only now (A3a); wire route/UI only as separate approved feature | A3 / E11 integration | Open | User-facing claim stays false; E11 Stage E blocked | User chooses doc correction vs wiring |
| **Q14** | How to resolve A2: absent HSTS claimed in Phase 11.5 and unused `ANTHROPIC_API_KEY`? | Emit HSTS only when TLS is active, or correct docs; document/remove unused key | A2 / E09 / Phase 12 Gate | Open | Security-doc inaccuracy; blocks E09/remote gate | User chooses conditional HSTS or doc correction |
| **Q15** | How to close A6: Phase 6B Figma art and real-mic proof? | Complete them, or formally accept code-drawn avatar as prototype substitute | Phase 6B / E06 Stage E | Open | Gate 6B stays open; affects avatar/voice claims | User chooses closure/deferral |
| **Q16** | Implement missing `.github/workflows/no-coauthor.yml` and `sync_agent_rules.py` before multi-tool delegation? | Yes; verify rule sync (A5) | Multi-tool delegation | Open | No enforced commit-hygiene check across tools | Approve A5 implementation |
| **Q17** | How to handle uncommitted benchmark/adr files and eval artifacts in Git? | Review diffs with user; make deliberate separate commits after approval; preserve work | Before branches/extraction | Open | Work exists only in working tree; risk of loss/confusion | User decides commits and ignore/retention rules |

---

## 4. Proposed Q18–Q20 — not official

These were proposed by Part 6 and remain outside the official register until the user approves incorporating them.

| Proposed ID | Question | Origin | Status and handling |
|---|---|---|---|
| Q18 (proposed) | Should `docs/` (Parts 2–7 output, untracked) be committed, and in what commit structure? | P6-10; relates to Q17 | **Proposed only**; not promoted. Part 7 left `docs/` untracked. |
| Q19 (proposed) | If D1 is rejected, where do `packages/research` functions permanently live — monolith, central platform, or dropped? | P6-M3 | **Proposed only**; not promoted. E11 fallback remains unresolved. |
| Q20 (proposed) | Should the blueprint be re-baselined after each subsequent part, or remain a Part-6 snapshot? | P6-11 | **Proposed only**; not promoted. Part 7 did not edit the blueprint. |

---

## 5. Blocker register

Severity: `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFORMATIONAL`. No Critical blocker was found. Pending decisions are not automatically Critical.

| ID | Category | Severity | Description and evidence | Affected modules / workstreams | Impact | Required resolution | Dependencies | Owner / future part | Required approval | Verification criteria |
|---|---|---|---|---|---|---|---|---|---|---|
| **P7-B01** | Project-wide / governance | **HIGH** | D1–D10 pending; Q1–Q17 open; no implementation authorisation. Evidence: Part 4 register; Part 6 reconciliation; live search. | All modules, central platform, repos, waves | No module repo or implementation can start | User records decisions or explicit deferrals with consequences; Part 10 later authorises a bounded scope | User availability; Part 8–10 preparation | User / Part 10 | Explicit user approval | Dated decisions in canonical register; Q dispositions; explicit scope authorisation |
| **P7-B02** | Project-wide / contract | **HIGH** | Contract v1 is draft; no frozen JSON Schemas, fixtures or contract-test kit; D5/D6/D9 pending. Evidence: `API_AND_CONTRACT_ENGINEERING_STANDARD.md` §1; `backend/contracts` absent (`test -d` exit 1). | All HTTP modules; Wave 0; central adapters | Contract-dependent coding cannot start; drift risk | Approve D5/D6/D9 and build/freeze schemas, fixtures and kit in authorised Wave 0 | D5, D6, D9; user authorisation | Central owner / user | D5/D6/D9 approval + Wave 0 authorisation | Schema files present; reference implementation passes kit; contract labelled 1.0 |
| **P7-B03** | Project-wide / baseline | **HIGH** | Prescribed check fails at Ruff on untracked scripts (`tasks.py check` exit 1; 6 Ruff errors, 2 unformatted files). Evidence: live run 2026-12-17. | E01–E11 extraction; Wave 0 CI template; all new repos inheriting standard | Standards assume green baseline; extraction unsafe | Preserve data and fix lint/format or relocate scripts with user approval (A1/Q1) | Q1 | Roadmap A / user | Approval to edit/move scripts | `cd backend && uv run python scripts/tasks.py check` exit 0 |
| **P7-B04** | Project-wide / authority | **HIGH** | ADR-019–026 in `idea/part-10:529-577` are written as decisions but are uncommitted Part 2 additions while D1–D10 are pending. `idea/` outranks derived docs. | All architecture, approvals, agents reading `idea/` | Risk of treating unapproved architecture as authoritative; final authorisation conflict | User approves/rejects decisions and aligns ADR status; deliberate commit decision | D1–D10; Q17/Q18 | User / Part 10 | Explicit approval of ADR status | ADR log and decision register agree; commit state intentional |
| **P7-B05** | Project-wide / functional honesty | **HIGH** | README claims web research works (`README.md:11,33`); `main.py:61` imports only `PageFetcher`; no `/api/research`, Research UI or pipeline route found (grep exit 1). | E11, product docs, Phase 8 claim, user trust | False user-facing capability claim; E11 integration/honesty gate | Correct README/status (A3a) or wire route/UI as separately approved feature (A3b) | Q13/A3; D1 for E11 | User / Roadmap A | Approve doc correction or feature wiring | README matches runtime, or route+UI+egress tests pass |
| **P7-B06** | Module-specific / security | **MEDIUM** | HSTS is claimed in `idea/part-06-implementation-plan.md:395` but absent from `headers.py` (6 headers defined, no HSTS). | E09, remote/TLS exposure, Phase 12 Gate | Security-doc inaccuracy; remote hardening cannot be signed off | Approve A2/Q14: conditional HSTS on TLS or correct docs; document unused `ANTHROPIC_API_KEY` | Q14/A2 | User / Roadmap A / E09 | Approval to change code or docs | Header test or corrected doc matches `headers.py` |
| **P7-B07** | Integration / dependency | **MEDIUM** | E07 (Wave 2) needs an E09 audit/policy port and E11 (Wave 1A) needs E09 egress rules, while E09 helper extraction is Wave 3; no Wave 0 owner/schema is named. | E07, E11, E09, central integration | Stage D/E blocked for E07/E11 until interface ownership exists | Define Wave 0/C1 policy/audit schema and owner; update dependency plan | D6/D8; Wave 0 design | Central owner / E09/E07 owners | D8 approval + interface review | Approved Wave 0 interface + owner; dependency docs updated |
| **P7-B08** | Module-specific / acceptance | **MEDIUM** | Some module acceptance criteria are not fully measurable: M01 and M03 lack numeric non-inferiority margins; M06, M07, M09 and M17 need explicit metric/baseline/pass thresholds. | M01, M03, M06, M07, M09, M17 | Stage A cannot objectively verify those modules | Fix metrics, fixtures and pass/fail thresholds before Stage A | Module owner; D8 wave gate | User / module owners | Approval at Stage A | Written metric, fixture and threshold per criterion |
| **P7-B09** | Administrative / documentation | **MEDIUM** | Part 6 decision reconciliation index merges Q7/Q8 and shifts Q8–Q17 (`DECISION_AND_OPEN_QUESTION_RECONCILIATION.md:30`) relative to canonical Part 4 register. | Approval navigation; Part 8–10 | Wrong Q number can be approved or deferred | Record correction in Part 6 index (or in next doc pass) without changing statuses | None | Part 7/8 documentation owner | Docs-only approval if historical file edited | Index matches canonical Q1–Q17 wording/numbering |
| **P7-B10** | Administrative / Git | **MEDIUM** | Entire `docs/` tree is untracked; benchmark/ADR/eval files uncommitted; pre-existing work preserved only in working tree. | Documentation, branches, multi-tool handoff | Risk of loss or divergent baselines; tools may not see untracked work unless shared | User decides Q17/Q18 commit/retention structure; make deliberate commits | Q17/Q18 | User | Explicit commit decision | Clean or deliberately committed baseline; diffs preserved |
| **P7-B11** | Multi-tool / governance | **MEDIUM** | `.github/workflows/no-coauthor.yml` and `backend/scripts/sync_agent_rules.py` referenced by A5 are absent (`test -f` exit 1). | Six-tool delegation; Part 8/9 | Commit-hygiene rule is not enforced automatically | Complete A5 before delegation | Q16/A5 | Roadmap A / Part 8 | Approval to implement A5 | Workflow exists and fails on AI attribution trailers; rule sync verified |
| **P7-B12** | Release / module gates | **MEDIUM** | Roadmap A gates remain open: A2 (HSTS/key), A7 (Phase 12/Gate 12), A8 (PostgreSQL), A9 (clean security/E2E/check). | E09, E10, E01/E02/E04/E05 Stage E, remote exposure, SentinelMind | Blocks specific release/integration stages | Execute each gate under separate authorisation; do not treat as done | D8; user authorisation | Roadmap A owners | Approval per A-task | Each A-task's stated acceptance check passes |

### Blocker summary by type

- **Project-wide:** P7-B01, B02, B03, B04, B05.
- **Module-specific:** P7-B06 (E09/TLS), B08 (M01/M03/M07/M17), E08/A1 and E11/D1 in module matrix.
- **Integration:** P7-B07, B12.
- **Release:** P7-B12 and Stage A–F gates.
- **Administrative/documentation:** P7-B09, B10, B11.

---

## 6. User approval checklist (minimum before any implementation)

1. Record explicit decisions for **D1–D10** or explicit deferrals with consequences.
2. Decide the ADR-019–026 status conflict and whether/when to commit the `idea/` additions.
3. Disposition **Q1, Q9, Q13–Q17** first; then the remaining Q items before the modules/stages they affect.
4. Decide whether to incorporate proposed **Q18–Q20** into the official register.
5. Authorise Roadmap A tasks needed for the chosen slice (at minimum A1 and A9 before E-module extraction; A2/A7 before E09/remote; A8 before E10/Wave 2; A7 before SentinelMind).
6. Approve Wave 0 contract freeze, repo/CI templates and scoped-token design under D5/D6/D7/D9/D10.
7. Approve a bounded first slice and its acceptance evidence, or direct a different slice.
8. Do not authorise implementation until Part 8–10 preparation and the required user decisions are complete.
