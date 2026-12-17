# Source-of-truth and document authority

**Status:** Proposed authority policy established by Part 6, consistent with Part 5's [`DOCUMENTATION_GOVERNANCE.md`](../part-05/DOCUMENTATION_GOVERNANCE.md). A document's existence is not approval; `idea/` outranks all derived documents.
**Date:** 2026-12-16

---

## 1. Authority hierarchy

```text
idea/  (scope, requirements, ADRs, ledger)          — AUTHORITATIVE, never rewritten by derived docs
   │
   ├── setup/          machine/environment reference
   ├── modules/sentinelmind/   SentinelMind spec home (mock-only)
   │
   └── docs/           derived documentation (links back to idea/)
         ├── architecture/   canonical working architecture + engineering standards
         ├── research/       canonical research evidence, matrices, registers
         ├── roadmap/        canonical plans and workflow (part-NN packages)
         ├── reports/        historical part reports — one copy each, never rewritten
         └── SKYLAR_MASTER_BLUEPRINT.md   consolidated overview ONLY (not a spec, not a ledger)
```

## 2. Subject → authoritative source matrix

| Subject | Authoritative source | Notes |
|---|---|---|
| Original scope and requirements | `idea/` (all ten parts; index `idea/README.md`) | R01–R38 register in `idea/part-01`; nothing outside `idea/` defines scope |
| Implementation task status / ledger | `idea/part-06-implementation-plan.md` §16 | Sole ledger; `[X]` only after a task's own check passes; **untouched by Parts 1–6** |
| Architecture of record (existing app) | `idea/part-09` Appendix D; `idea/part-10` Appendix K | The built monolith's design |
| Proposed modular architecture | `docs/architecture/` (14 Part 2 docs + 5 Part 5 standards) | Proposed, pending D1–D10 |
| Module boundary detail (E01–E11) | `docs/architecture/EXISTING_MODULE_CATALOG.md` + `docs/research/module-research/EXISTING_MODULE_RESEARCH.md` + `docs/roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md` | Catalog = boundary design; research = evidence profiles; roadmap = execution fields |
| Module detail (M01–M17) | `docs/architecture/SPECIALISED_MODULE_CATALOG.md` + `docs/research/module-research/SPECIALISED_MODULE_RESEARCH.md` + `docs/roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md` | Same three-way split |
| Research evidence and recommendations | `docs/research/` (`SOURCE_REGISTER.md` for citations) | Point-in-time, access date 2026-12-16 |
| Benchmark raw data | `idea/benchmarks/*.json` + `idea/benchmarks/README.md` | Original data — never edited |
| Benchmark index/interpretation | `docs/research/BENCHMARK_INVENTORY.md` | Links to raw data; records limitations |
| Published benchmark numbers | `idea/part-10` Appendix L | Curated citable figures |
| Roadmap (stabilisation + waves) | `docs/roadmap/part-04/` | Roadmap A (A1–A9) + Roadmap B (Waves 0–4); proposed |
| Engineering workflow/lifecycle | `docs/roadmap/part-05/` + `docs/architecture/*STANDARD*.md` | 19-stage lifecycle; Stage A–F gates |
| Six-tool governance | `docs/roadmap/part-05/AI_TOOL_COORDINATION_WORKFLOW.md` (workflow) + `docs/roadmap/part-04/AI_DEVELOPMENT_TOOL_ALLOCATION.md` (allocation) | Part 8 owns deeper orchestration spec |
| Pending decisions/questions | `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md` (D1–D10, Q1–Q17) | All pending; research register `docs/research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md` |
| ADR log | `idea/part-10-appendices-g-m.md` (ADR-001..026) | ADR-019..026 added by Part 2 (uncommitted modification preserved) |
| Historical part results | `docs/reports/part-NN/PART_NN_FINAL_REPORT.md` | One canonical copy each; content preserved historically |
| Consolidated overview | `docs/SKYLAR_MASTER_BLUEPRINT.md` | Navigation + summary only; defers to canonical docs |
| Machine constraints | `setup/environment.md`, `setup/free-gpu.md`, `setup/agentic-ai.md` | Measured hardware; free-GPU research |
| SentinelMind spec | `modules/sentinelmind/` + `idea/part-09` Appendix A | Mock-only; specified not built |

## 3. Conflict-resolution rules

1. `idea/` beats any derived document. Conflicts are recorded in the discrepancy register, not silently resolved.
2. Later-dated, more specific canonical docs control detail; the blueprint never overrides them.
3. Historical reports are evidence of what was found *at that time* — they are not updated to match newer decisions (link-path corrections excepted, always annotated).
4. A "recommendation" in research is not an "approval"; only explicit user decisions recorded in the approval register change D/Q status.
5. Where two canonical docs cover the same subject (registered overlaps O1–O7 in the Part 5 consolidation plan), both are retained and cross-linked; neither silently replaces the other.

## 4. What this policy does not do

- Does not create a second implementation ledger (explicitly prohibited).
- Does not move, rename or edit any `idea/` file.
- Does not approve any pending decision.
- Does not make the blueprint authoritative over the documents it indexes.
