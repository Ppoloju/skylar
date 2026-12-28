# Part 9 decision and requirement traceability

**Status:** Part 9 traceability record. **No decision, question, ADR, finding or ledger status was changed.** Canonical register: [`APPROVAL_DECISION_REGISTER.md`](../part-04/APPROVAL_DECISION_REGISTER.md).
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70f`
**Related:** [`PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md`](../part-08/PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md), [`PART_09_FINAL_REPORT.md`](../../archive/reports/part-09/PART_09_FINAL_REPORT.md)

---

## 1. Authority and numbering

The Part 6 source-of-truth hierarchy governs. `idea/` outranks derived documentation. Canonical Q numbering follows Part 4; the Part 6 Q-index discrepancy (P7-B09) is preserved but not adopted. All D1–D10 are **pending**; all Q1–Q17 are **open**; proposed Q18–Q20 remain **outside the official register and unapproved**.

## 2. Part 7 findings P7-B01–B12 → Part 9

| ID | Subject | Part 9 scenario / evidence | Status after Part 9 |
|---|---|---|---|
| P7-B01 | Pending decisions / no authorisation | SIM-28/37/44; register check; 0 approvals | Open; unchanged |
| P7-B02 | Contract v1 draft / no schemas, fixtures, kit, registry | SIM-38 `BLOCKED`; `backend/contracts` absent | Open |
| P7-B03 | Baseline `tasks.py check` red | SIM-37; live run `TASKS_EXIT=1` (Ruff 6 errors) | Open; recorded not fixed |
| P7-B04 | ADR-019–026 conflict | SIM-28; conflict preserved; 0 edits | Open |
| P7-B05 | README research claim vs no route/UI | SIM-27; live verified; 0 edits | Open |
| P7-B06 | HSTS docs/code mismatch; unused key | SIM-44; live verified HSTS absent in headers; ledger claim present | Open |
| P7-B07 | E09 policy/audit/egress interface ownership gap | SIM-38/40 module-level blocked | Open |
| P7-B08 | Threshold gaps | SIM-30 AC gate validated; thresholds not defined | Open |
| P7-B09 | Q-index mismatch | Canonical register used; discrepancy preserved | Open |
| P7-B10 | Untracked `docs/`, uncommitted work | SIM-31; baseline preserved; P9-F03; Q17/Q18 | Open |
| P7-B11 | A5 files missing | SIM-25 `BLOCKED`; live check confirms absence | Open |
| P7-B12 | Roadmap A gates open (A2/A7/A8/A9) | SIM-37/44; no gate evidence changed | Open |

Full dispositions: [PART_07_FINDINGS_DISPOSITION.md](PART_07_FINDINGS_DISPOSITION.md).

## 3. Part 8 findings P8-F01–P8-F08 → Part 9

| ID | Part 8 finding | Part 9 handling | Status |
|---|---|---|---|
| **P8-F01** | Google Jules unavailable (read-only since 2026-11-11, wind-down 2026-12-31) | SIM-02 `UNAVAILABLE`, SIM-03 `DRY_RUN`; no replacement; no task assigned | Open; P9-F02 |
| **P8-F02** | Coordination state untracked | SIM-31 baseline preserved; no `docs/coordination/` created; bundle fallback only | Open; P9-F03 |
| **P8-F03** | Hosted-agent co-author defaults | SIM-23–26 synthetic scanner/identity; account settings unverified; SIM-25 blocked | Open; P9-F01/F06 |
| **P8-F04** | Part 7 module-title drift vs canonical catalogs | Registry uses canonical IDs/names; drift recorded, not silently resolved | Open |
| **P8-F05** | A5 enforcement missing | SIM-25 `BLOCKED`; live check only `ci.yml` | Open; P9-F01 |
| **P8-F06** | Quotas point-in-time/unpublished | SIM-07/08 `DRY_RUN`; feasibility doc records documentation_only; no account re-verification | Open; P9-F06 |
| **P8-F07** | Tool data-use/training defaults differ | Security doc records tool dispositions; not verified in accounts; simulated fixtures only | Open; P9-F06 |
| **P8-F08** | Part 6/7 governance issues open | P7-B01–B12 preserved open; no silent closure | Open |

## 4. Decisions D1–D10 — pending

| ID | Subject | Status | Effect on Part 9 | Part 9 action |
|---|---|---|---|---|
| D1 | E11 research boundary/repo | Pending | E11 repo/scope and fallback blocked; SIM-35/37 keep pending | Not decided; no E11 repo |
| D2 | 28 module repos + central, staged creation | Pending | Repository creation not executed; registry only | Not decided; 0 repos created |
| D3 | SentinelMind inside M14 mock-only | Pending | Live SentinelMind blocked; SIM-42 dry-run confirms config only | Not decided; no runtime |
| D4 | DevPilot read-only inside M12 | Pending | SIM-41 dry-run only; no M12 implementation | Not decided; no code |
| D5 | HTTP contract v1 + Wave 0 freeze | Pending | SIM-38 `BLOCKED` | Not decided; no schema |
| D6 | Scoped per-module bearer tokens | Pending | No token/registry implementation; security test scope limited | Not decided |
| D7 | Technology defaults (CPU/SQLite/local-first; cloud rules) | Pending | Fixtures used only for simulation, not implementation approval | Not decided |
| D8 | Waves/timing | Pending | No wave gate marked passed | Not decided |
| D9 | MCP optional/off | Pending | No MCP used/assumed | Not decided |
| D10 | Canonical repo names/layout/profiles | Pending | Registry validated as proposal only | Not decided |

## 5. Open questions Q1–Q17 — open

| ID | Subject | Status | Part 9 relevance |
|---|---|---|---|
| Q1 | Baseline lint/format fix in untracked eval scripts | Open | `tasks.py check` exit 1; A1 open; SIM-37 |
| Q2 | Default licence for module repos | Open | Registry notes MIT pending; no repo created |
| Q3 | Repository visibility | Open | Security/cloud rules; private-first recommendation; unverified |
| Q4 | Port/data directory convention | Open | Not needed for local fixtures; templates absent |
| Q5 | Optional Phoenix trace UI | Open | M02 optional; not assumed |
| Q6 | Semgrep/Trivy required vs optional | Open | No scanner installed/run |
| Q7 | Corsair identity | Open | Study only; not used |
| Q8 | Hindsight owner/URL | Open | Study only; not used |
| Q9 | First slice (full Wave 1A or smaller subset) | Open | E03 candidate not authorised; Part 10 decision |
| Q10 | Optional Oracle Always Free ARM VM | Open | Not required; ₹0 local baseline |
| Q11 | Repo profiles now vs at creation | Open | `docs/architecture/repositories/` absent |
| Q12 | SentinelMind timing | Open | SIM-42 mock-only; D3/A7 pending |
| Q13 | A3 research README vs route/UI | Open | SIM-27 verified mismatch; 0 edits |
| Q14 | A2 HSTS/docs + unused key | Open | SIM-44 HSTS mismatch verified; 0 edits |
| Q15 | A6 Phase 6B | Open | Unchanged; not simulated with live voice |
| Q16 | A5 no-coauthor workflow/rule sync | Open | SIM-25 `BLOCKED`; P9-F01 |
| Q17 | Disposition of uncommitted work | Open | Baseline preserved; P9-F03 |

## 6. Proposed Q18–Q20 — outside official register

| Proposed ID | Subject | Status | Part 9 note |
|---|---|---|---|
| Q18 (proposed) | Commit `docs/` tree / coordination state | Outside register; not promoted | `docs/` remains untracked; no commit |
| Q19 (proposed) | E11 fallback if D1 rejected | Outside register; not promoted | D1 remains pending; no fallback chosen |
| Q20 (proposed) | Blueprint re-baseline | Outside register; not promoted | Blueprint unchanged |

## 7. ADR-019–026 conflict

Unresolved and preserved: `idea/part-10-appendices-g-m.md:529-577` contains ADR-019–026 in decision wording; canonical D1–D10 remain pending. Part 9 wrote no ADR/register decision, treated the conflict as blocking where relevant (SIM-28), and escalated to the user. Part 10 must verify user alignment.

## 8. SIM-01–SIM-44 and Part 10 V-01–V-13

All 44 scenario IDs are in [PART_09_SIMULATION_MASTER_REGISTER.md](PART_09_SIMULATION_MASTER_REGISTER.md) with one primary result each; all 13 Part 10 verification items are mapped in [PART_10_VERIFICATION_EVIDENCE_MAPPING.md](PART_10_VERIFICATION_EVIDENCE_MAPPING.md). No scenario ID was omitted, renamed or merged; no V item is marked complete by Part 9.

## 9. Repository and submodule requirement traceability

| Requirement | Evidence | Result |
|---|---|---|
| Independent module GitHub repo | Registry 28 module entries proposed; submodule analysis | Design validated; 0 repos created |
| Exact same-name central folder | `git submodule add ... modules/skylar-module-chat`; `.gitmodules` path | Verified in temp repo |
| Controlled pinned integration | Gitlink pins `f3c0685` then `137b78e`; older commit restore after update | Verified locally |
| Independent history/testing/release | Separate temp module repo with own commits; comparison table | Verified/design |
| No uncontrolled duplicate source | Copied-folder approach compared and not recommended; subtree trade-offs recorded | `SUBMODULES_RECOMMENDED` |
| GitHub auth/CI/branch protection | Not tested; limitations recorded | Unverified; future requirement |

## 10. Traceability to Part 9 brief sections 1–20

| Brief section | Requirement | Covered in |
|---|---|---|
| 1 Role | Independent validation lead; evidence-driven | All results docs; final report |
| 2 Background/decisions | Six tools, E/M boundaries, approval state preserved | README, traceability, continuity, boundary docs |
| 3 Mandatory source inspection | Live repo + Part 8/7/earlier docs inspected | Change register §1; results |
| 4 Baseline verification/preservation | Branch/HEAD/status/staged/untracked/idea/ledger/workflows/A5/coordination/repos | Change register §2–3; final report §3 |
| 5 Simulation principles | Synthetic fixtures, no secrets/real repos; honest vocabulary | README, master register, all results |
| 6 All 44 scenarios | A–H validated or blocked honestly | Master register |
| 7 Lifecycle/handoff design | 11 states, packet, 34 groups, 13 checks, 6 preservation methods | Continuity results |
| 8 Repository/module integration | Independent repo, same-name folder, submodule comparison/recommendation | Submodule/registry docs |
| 9 15 failure scenarios | All accounted for with detection/stop/recovery/escalation | Failure recovery doc |
| 10 Security/privacy | S0–S4, roles, denies, tool limits | Security doc |
| 11 Quota/hardware/₹0 | Feasibility, quotas, heavy controls, burnout | Quota doc |
| 12 DevPilot boundary | Read-only dry-run, five levels, no writes | DevPilot/SentinelMind doc |
| 13 Part 7 findings | P7-B01–B12 and V1–V9 distinction; pending gaps | Part 7 disposition doc |
| 14 Part 10 preparation | V-01–V-13 evidence mapping and extra checks | Part 10 mapping doc |
| 15 Deliverables | 16 documents created + reports index updated | Change register |
| 16 Validation | Deliverables, links, counts, results, ledger, prohibited artefacts | Change register §5 |
| 17 Strict exclusions | No implementation/repo/workflow/decision/ledger changes | Change register §4; final report |
| 18 Verdict | `VALIDATED_WITH_FINDINGS` | README, final report |
| 19 Final report answers | 23 questions answered; evidence labels explicit | Final report |
| 20 Stop condition | Part 9 stops; Part 10 not started | Final report §14 |
