# Critical path and preconditions

**Status:** Part 7 preconditions analysis. **No precondition is marked satisfied by this document.** Implementation remains unauthorised.
**Date:** 2026-12-17
**Canonical inputs:** [`DEPENDENCY_AND_CRITICAL_PATH.md`](../part-04/DEPENDENCY_AND_CRITICAL_PATH.md), [`DEVELOPMENT_WAVES_AND_MILESTONES.md`](../part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md), [`ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`](../part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md), [`EXISTING_SKYLAR_STABILISATION_ROADMAP.md`](../part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md), [`MODULE_DEVELOPMENT_LIFECYCLE.md`](../part-05/MODULE_DEVELOPMENT_LIFECYCLE.md).

---

## 1. Planning critical path (proposed, not approved)

```mermaid
flowchart TB
  D["D1-D10 and Q dispositions<br/>plus ADR status alignment"] --> RA["Roadmap A gates:<br/>A1/A9 green; A2/A7/A8 as applicable"]
  D --> W0["Wave 0:<br/>Contract v1 schemas, fixtures, kit,<br/>templates, registry/token design"]
  RA --> E03["E03 standalone<br/>Stage C + D"]
  W0 --> E03
  E03 --> C1["Central C1:<br/>ModuleClient, registry,<br/>scoped token, adapter proof"]
  W0 --> M12["M12 DevPilot MVP<br/>only if D4 approved"]
  W0 --> E08["E08 fake mode<br/>only after A1/Q1"]
  W0 --> E11["E11 wrapper<br/>only if D1 + A3 resolved"]
  C1 --> W2["Wave 1B then Wave 2:<br/>stateful extraction after A8"]
  W2 --> W3["Wave 3:<br/>E09 helpers, E10 ports,<br/>M01/M09/M03/M13/M14 base"]
  W3 --> W4["Wave 4:<br/>heavy/domain modules"]
  W3 --> A7["A7 Phase 12 Gate"]
  A7 --> SM["SentinelMind S1-S6<br/>mock-only inside M14"]
```

**Current path position:** before `D` and `RA`/`W0`. No stage after those gates is authorised.

## 2. Preconditions register

| ID | Precondition | Evidence required | Blocks | Current status | Owner / future part |
|---|---|---|---|---|---|
| **P1** | D1–D10 decisions recorded | User decisions in canonical register, with wording/date and consequences | All repo creation, Wave 0, implementation | **Not met** — all pending | User / Part 10 |
| **P2** | Q1–Q17 dispositioned enough for chosen slice | Recorded answers or deferrals; at minimum Q1, Q9, Q13–Q17 | Specific modules/stages | **Not met** — all open | User |
| **P3** | ADR-019–026 status aligned with decisions | `idea/part-10` ADR status and D register agree; user-approved commit decision (Q17/Q18) | Final authorisation; reliable agent instructions | **Not met** — uncommitted ADR additions conflict with pending status | User / Part 10 |
| **P4** | Roadmap A A1 passes | Preserved scripts/data; `cd backend && uv run python scripts/tasks.py check` exit 0 | All E01–E11 extraction; Wave 0 CI template | **Not met** — exit 1 at Ruff | Roadmap A / user |
| **P5** | Roadmap A A9 passes | Clean security/E2E/check evidence after A1–A4 | Wave 1 extraction PRs | **Not met** — not run after uncommitted changes; Part 7 did not run Playwright/security scans | Roadmap A / user |
| **P6** | Contract v1 frozen | D5/D6/D9 approval; `contracts/modules/v1/` JSON Schemas, fixtures and contract-test kit; reference implementation passes kit | Wave 0 exit; all HTTP module coding; central adapters | **Not met** — draft only; no schema/kit files | Central owner / user / Part 8 |
| **P7** | Repo/CI templates and naming frozen | D7/D10 approval; repository template, CI workflow template, Stage C report template, port/data conventions (Q4) | Any repo creation and Stage B | **Not met** — proposed only | Central owner / user |
| **P8** | Policy/audit interface ownership assigned | Named Wave 0/C1 owner and schema for E09 audit/policy and egress rules used by E07/E11 | E07/E11 Stage D/E; E09 extraction sequencing | **Not met** — P7-B07 | Central owner / E09 & E07 owners |
| **P9** | Acceptance criteria quantified for M01/M03/M07/M17 | Written metrics, fixture, baseline and pass/fail threshold | Stage A for those modules | **Not met** — P7-B08 | Module owners / user |
| **P10** | Safety and security gates for specific modules | A2/Q14 (HSTS/key), A7 (Phase 12/Gate 12), A8 (PostgreSQL), D3 (SentinelMind), D4 (DevPilot) as applicable | E09/remote exposure, E10/Wave 2, SentinelMind runtime, M12 MVP | **Not met** | User / Roadmap A / module owners |
| **P11** | Docs/Git baseline deliberately handled | Q17/Q18 decision; docs and required artifacts committed or explicitly ignored/retained; pre-existing work preserved | Branches, multi-tool handoff, reproducible audits | **Not met** — `docs/` untracked; pre-existing uncommitted files remain | User |
| **P12** | Multi-tool automation ready | A5 `no-coauthor.yml` + rule sync; Part 8 orchestration; Part 9 simulation | Delegation to multiple coding tools | **Not met** — A5 files absent; Parts 8–9 not started | Roadmap A / Parts 8–9 |
| **P13** | Explicit implementation authorisation | Part 10 authorisation record naming exact scope, and evidence that P1–P12 relevant items are satisfied | Every implementation action | **Not met** — Part 10 not started | User / Part 10 |

## 3. Required sequencing by scope

| Scope | Mandatory order | Must not start until |
|---|---|---|
| Documentation/planning (Part 8) | Part 8 orchestration and governance design | Nothing beyond user instruction to continue; no implementation authorisation |
| Wave 0 foundation | Approve D2/D5/D6/D7/D8/D9/D10; define schemas, fixtures, kit, templates, token/registry design, policy interface | P1, P2, P3, P6, P7, P8 |
| E03 first extraction | A1/A9 green; Wave 0 frozen; Stage A approved | P4, P5, P6, P7, P13 |
| M12 DevPilot MVP | D4 approved; Wave 0 evidence schema/contract; read-only tests defined; no write scope | P1, P6, P7, P13 |
| E08 | A1 fixed (Q1); Wave 0 report schema | P4, P6, P13 |
| E11 | D1 approved; A3/Q13 resolved; egress policy defined | P1, P6, P8, P13 |
| Wave 1B | Wave 1A Stage C/D/E evidence and wave gate review | P6, P7, P13 plus Wave 1A |
| Wave 2 / E04/E05/E01/E07/E02 | Wave 1B; A8 PostgreSQL parity; E03 contract stable; E09 audit/policy interface | P8, P10, P13; upstream Stage C |
| E09 helpers / remote exposure | A2 + A7; central enforcement regression suite | P10, P13 |
| E10 storage ports | A8; Wave 2 domain splits; central vault retained | P10, P13 |
| SentinelMind runtime | D3 confirmed; M14 base complete; A7 Phase 12 Gate; mock-only guard | P1, P10, P13 |
| Central integration of any module | Stage C + Stage D evidence; contract pin; scoped token; feature flag; Stage E regression ON/OFF | P6, P7, P8, P13 and module evidence |

## 4. Critical-path findings

1. **The true first gate is authorisation, not coding.** D1–D10, Q dispositions and ADR alignment block even Wave 0.
2. **Wave 0 cannot start in its current form.** D5/D6/D9 are pending and no contract schemas/fixtures/kit exist.
3. **A1/A9 are the gate for every existing-module extraction.** Running extraction on a red baseline would propagate the defect into new repos.
4. **E03 is the smallest contract adapter proof.** M12 MVP is high value but depends on D4; E08 depends on A1; E11 depends on D1/A3.
5. **E09 sequencing is a real gap.** E07 and E11 need E09 policy/audit/egress interfaces, but E09 helper extraction is later. Assign the interface in Wave 0 to avoid a hidden dependency.
6. **A8 and A7 remain relevant later, not first.** PostgreSQL parity blocks E10/Wave 2; Phase 12 blocks SentinelMind and remote exposure.
7. **No step in this document is approved or started by Part 7.**

## 5. What can happen now

Only Part 8 planning/governance work may proceed on user instruction. Also permitted, when the user explicitly asks, are documentation corrections and decision recording. No code change, repo creation, contract build, extraction or module implementation is authorised.
