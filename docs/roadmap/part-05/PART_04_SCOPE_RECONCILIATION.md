# Part 4 scope reconciliation

**Status:** Resolution of the scope conflict between the original ten-part process and the Part 4 handover suggestion.
**Date:** 2026-12-16

---

## 1. The conflict

The original ten-part process defines:

| Part | Scope |
|---|---|
| 4 | Implementation roadmap |
| 5 | Engineering standards and development workflow |
| 6 | Master blueprint consolidation |
| 7 | Implementation readiness audit |
| 8 | AI development-tool orchestration |
| 9 | Workflow simulation |
| 10 | Final plan and implementation authorisation |

The Part 4 final report (`docs/archive/reports/part-04/PART_04_FINAL_REPORT.md` §M) additionally suggests that "Part 5" could:

1. Record user approvals for D1–D10.
2. Execute approved Roadmap A stabilisation tasks (A1–A5, A9) — including fixing `tasks.py check`, doc drift, `no-coauthor.yml`, rule-sync.
3. Build the Wave 0 frozen foundation in central `skylar` (contract schemas, contract-test kit, repo/CI templates, Stage C template, `config/modules.yaml` design).
4. Prepare Wave 1A task packets.

## 2. Analysis

Items 1–4 are **implementation and approval work**, not documentation work:

- Recording approvals requires the **user** to decide D1–D10/Q1–Q17 — an agent cannot approve on the user's behalf.
- A1–A5/A9 modify application code, scripts, workflows and docs drift in the repo — code changes.
- Wave 0 foundation creates contract schemas, templates and central config — code/repo artefacts.
- Wave 1A task packets are planning, but detailed enough to border on implementation prep.

The user's Part 5 tasking explicitly authorises **documentation consolidation and engineering-standard documents only**, and prohibits: application code changes, test/dependency/config/migration changes, ledger edits, repository creation, module implementation, SentinelMind runtime, DevPilot implementation, and treating D1–D10/Q1–Q17 as approved.

## 3. Resolution

**The original ten-part sequence is preserved.** Part 5 = documentation consolidation + engineering standards + development workflow. The Part 4 handover items are reclassified:

| Part 4 handover item | Correct home | Status |
|---|---|---|
| Record user approvals (D1–D10) | User decision — any time; formally gates Wave 0 | Pending user |
| Roadmap A A1–A5, A9 (stabilisation) | Implementation work — may run **in parallel** with Parts 5–10 documentation, but is not Part 5 scope | Pending; requires code-change authorisation |
| Wave 0 frozen foundation | Implementation work — belongs after approvals, likely early Part 7/8 or a dedicated implementation part | Not started |
| Wave 1A task packets | Planning detail — Part 8 (tool orchestration) / Part 9 (simulation) territory, or on-demand per module | Partially covered by lifecycle + task-packet format in AI_TOOL_COORDINATION_WORKFLOW |

**Recommendation (not approval):**

1. Keep Parts 5–10 as documentation/planning parts in sequence; do not merge implementation into them.
2. If the user wants Roadmap A stabilisation now, authorise it as a **separate implementation task** (it fixes real defects: failing `tasks.py check`, doc drift) — it does not need to wait for Part 10, but it does need explicit approval since it changes code.
3. Wave 0 foundation should wait until D1–D10 (at minimum D5/D6/D7/D8/D10) are approved, then can be executed as its own work package — it is the natural first implementation block.
4. Ledger (`idea/part-06`) updates happen only inside implementation work with verification — never inside documentation parts.

## 4. What Part 5 did instead

- Produced the documentation system (`DOCUMENTATION_CONSOLIDATION_PLAN.md` and registers).
- Produced engineering standards (`docs/architecture/*STANDARD*.md`) describing the **proposed** target — each labelled with pending-decision dependencies.
- Produced the development workflow (`docs/roadmap/part-05/`) that implementation work will follow once authorised.

No code, config, tests, migrations, ledger entries, repositories or approval statuses were changed.
