# Requirement traceability audit

**Status:** Part 6 audit of `idea/` requirements and phases against the derived `docs/` documentation set.
**Date:** 2026-12-16
**Method:** Read `idea/README.md`, `part-01` (R01–R38 register), `part-05` §15.2/15.7, `part-06` §16, and cross-checked against all `docs/` deliverables and the five part reports.

---

## 1. Requirements coverage (R01–R38)

The requirements register lives in `idea/part-01-vision.md` §2 (authoritative). Derived docs cover the *modular-evolution* implications of these requirements, not the requirements themselves — correctly, since `idea/` remains scope truth.

| Requirement cluster | `idea/` source | Derived-doc coverage | Status |
|---|---|---|---|
| R01–R09 conversation/voice/models/privacy/safety | parts 1, 3, 4, 9 App. F | Module boundaries E01/E03/E06/E09 + security standards | Covered as architecture; runtime unchanged |
| R10–R14 free/local/private/no-containers | parts 1, 3; ADR-009/013/017 | ₹0 constraint throughout docs; hardware/resource matrices | Covered |
| R15–R17 tutor/apps/agents/Paperclip+OpenJarvis | parts 3, 4, 10 App. M | E02 agent orchestration; reference notes preserved in App. M | Covered |
| R18/R31 monorepo splittable | part-05 §15.1/15.5 | `REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md`; split rules preserved | Covered |
| R19 no containers | part-01 table; ADR-017 | All module plans assume native processes; Codespaces only for verification | Covered |
| R22–R24 avatar/agents/memory | parts 1, 4, 9 App. I/H | Avatar stays central UI; E02/E04 boundaries defined | Covered |
| R25–R27 Freebuff/repo/ledger rules | part-05 §19; part-06 | Commit rules in `PULL_REQUEST_AND_RELEASE_WORKFLOW.md`; ledger untouched | Covered |
| R28 original vision (19 modules, 3 modes) | part-09 App. B | Preserved in spec; modular proposal is additive, not a replacement | Covered |
| R33 coding tools | part-01 R33 lists "Freebuff, Cursor, VS Code, Devin, Antigravity" | Master Development uses a **different fixed six** (adds Copilot, Codespaces, Jules; drops Cursor, VS Code-as-agent) — see Finding P6-09 | Informational — different scopes |
| R35 databases | part-07 §18 | SQLite-first; adoption schedule preserved; no premature adoption in module plans | Covered |
| R38 time estimates | part-08 §21 | Part 4 effort estimates are separate, labelled `documentation_only` | Covered — see Roadmap reconciliation |

**No requirement was found missing from `idea/` or contradicted by derived docs.** No scope expansion was found inside `idea/` itself (untouched).

## 2. Phase/ledger traceability

`idea/part-06-implementation-plan.md` §16 is the sole ledger — verified unmodified (`git status` shows only the two pre-existing modifications: benchmark JSON + ADR additions).

| Ledger area | Docs state | Consistent? |
|---|---|---|
| Phases 0–11 complete with gaps | Part 1 report + baseline | Yes |
| Phase 12.1–12.4 done; 12.5–12.8 + Gate 12 open | Roadmap A7 | Yes |
| Phase 6B Figma 6B.1–6B.7 + real-mic open | Roadmap A6, Q15 | Yes |
| Phase 8 research runtime gap (package exists, not wired) | A3, Q13; E11 proposal | Yes — honestly recorded |
| Follow-up table rows 5 (egress audit) & 11 (placeholder avatar) contradict detailed checkboxes | A4 doc-drift task | **Known internal contradiction — recorded, not fixed** (ledger edit prohibited) |

## 3. Findings register (Part 6)

Severity: Critical / High / Medium / Low / Informational. Status: Open / Recorded / Resolved.

| ID | Sev | Category | Finding | Sources | Evidence | Impact | Resolution | Approval needed? | Status |
|---|---|---|---|---|---|---|---|---|---|
| P6-01 | Medium | Doc structure | Part 1–3 reports flat in `docs/reports/` while Parts 4–5 used `part-NN/` subfolders; Part 3's own file table and `REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md` already assumed `part-03/` | Part 5 report §7; live tree | `verified` | Broken/misleading links; inconsistent canonical location | **Resolved this part**: moved to `part-01/02/03/`, links updated, verified | No (documentation standardisation authorised by Part 6 task) | Resolved |
| P6-02 | Medium | Doc drift | `idea/README.md` status (257 tests, Phase 8 next) and `part-05` §15.7 lag reality (726 tests, Phase 12 in progress) | Part 1 §H.5; Part 4 baseline | `verified` (files read) | Readers misjudge progress | Owned by Roadmap A4/Q13–Q15; **not fixed** (idea/ edits prohibited) | Yes (spec edit) | Open — recorded |
| P6-03 | Medium | Doc drift | HSTS claimed in Phase 11.5 but absent from `headers.py`; `ANTHROPIC_API_KEY` loaded but unused | Part 1 §D/H; Part 4 A2 | `agent_reported` (code inspected in Part 1/4) | Security-doc inaccuracy | Roadmap A2/Q14 | Yes | Open — recorded |
| P6-04 | High | Functional/doc mismatch | README claims web research works end-to-end; `packages/research` not wired to API/UI | Part 1 §A/C/H; Part 4 A3 | `agent_reported` | False capability claim | Roadmap A3/Q13 — doc fix or wiring, user decides | Yes | Open — recorded |
| P6-05 | Low | Ledger internal | Part 6 follow-up table rows 5 & 11 contradict their detailed checkboxes | Part 1 §H.6 | `verified` (read) | Ledger readability | Roadmap A4 | Yes (ledger edit) | Open — recorded |
| P6-06 | Low | Namespace | SentinelMind internal M01–M10 (App. A) vs specialised M01–M17 | Part 5 register O7/D-3 | `verified` | Visual collision only | Documented; no rename (would edit spec) | No | Recorded |
| P6-07 | Low | Counting | Part 1 counted `headers.py` as 5 headers; Part 4 counted 6 — neither includes HSTS | Part 1 §D.3 vs Part 4 §C | `agent_reported` | Minor inconsistency in reports | Noted; actual file governs (6 headers, no HSTS) | No | Recorded |
| P6-08 | Informational | Estimates | Part 3 "16–26 months" (module work only) vs Part 4 "~19–25 / ~22–30 months" (incl. Roadmap A, integration, maintenance, SentinelMind) | Part 3 report §H; Part 4 report §H | `documentation_only` | Apparent discrepancy | **Reconciled**: Part 4 explicitly evaluated and extended Part 3's arithmetic — see `ROADMAP_AND_DEPENDENCY_RECONCILIATION.md` | No | Resolved (as documentation) |
| P6-09 | Informational | Scope | Spec R33 tool list (Freebuff, Cursor, VS Code, Devin, Antigravity) vs Master Development fixed six (Freebuff, Devin, Copilot, Codespaces, Antigravity, Jules) | `idea/part-01` R33; Part 4/5 tool docs | `verified` | Different scopes: product spec vs dev-process governance | Documented in blueprint §23; no change | No | Recorded |
| P6-10 | Informational | Git state | Entire `docs/` tree untracked; two benchmark files uncommitted/modified | `git status` (live) | `verified` | Work exists only in working tree | User decides commit timing (Q17 related) | Yes (commit decision) | Open — recorded |
| P6-11 | Medium | Authority | Blueprint is a new consolidated doc — risk of becoming a competing spec/ledger | This part's design | n/a | Duplication/drift risk | Mitigated: blueprint defers to canonical docs, carries document-control block, is indexed as overview-only | No | Mitigated |

No Critical or High *contradiction* between authoritative sources was found beyond P6-04 (a known, already-registered functional/doc gap owned by Roadmap A). All other items are recorded drift, namespace notes, or resolved structure issues.
