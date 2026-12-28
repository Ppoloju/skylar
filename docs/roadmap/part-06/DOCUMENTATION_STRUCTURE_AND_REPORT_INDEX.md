# Documentation structure and report index

**Status:** Part 6 record of the report-folder standardisation and the resulting index.
**Date:** 2026-12-16

---

## 1. Canonical report structure (now in force)

```text
docs/reports/
├── README.md                      ← index (created by Part 6)
├── part-01/PART_01_FINAL_REPORT.md
├── part-02/PART_02_FINAL_REPORT.md
├── part-03/PART_03_FINAL_REPORT.md
├── part-04/PART_04_FINAL_REPORT.md
├── part-05/PART_05_FINAL_REPORT.md
└── part-06/PART_06_FINAL_REPORT.md
```

Parts 7–10 will follow the same pattern (`part-07/` … `part-10/`). **No placeholder reports were created.**

## 2. What was moved and why

| File | From | To | Reason |
|---|---|---|---|
| `PART_01_FINAL_REPORT.md` | `docs/reports/` (flat) | `docs/archive/reports/part-01/` | Part 6 §14 standardisation; matches Part 4/5 convention and Part 3's own anticipated layout |
| `PART_02_FINAL_REPORT.md` | `docs/reports/` (flat) | `docs/archive/reports/part-02/` | Same |
| `PART_03_FINAL_REPORT.md` | `docs/reports/` (flat) | `docs/archive/reports/part-03/` | Same; Part 3's file table already referenced `docs/archive/reports/part-03/` |

Content preserved byte-for-byte (move only, no rewrites of conclusions). Part 4 and Part 5 reports were already correctly located — verified, not moved.

## 3. References updated

Incoming links to the three moved reports were updated in:

- `docs/research/README.md` (2 references)
- `docs/roadmap/part-04/CURRENT_PROJECT_BASELINE.md` (3 references)
- `docs/archive/reports/part-04/PART_04_FINAL_REPORT.md` (1 reference)
- `docs/roadmap/part-04/README.md` (1 reference)
- `docs/roadmap/part-05/README.md` (1 reference)
- `docs/roadmap/part-05/DOCUMENTATION_GOVERNANCE.md` (1 reference)
- `docs/roadmap/part-05/DOCUMENTATION_CONSOLIDATION_PLAN.md` (references)

Internal links *inside* the moved reports: checked — the three reports use relative links to `../` targets where needed; post-move depth changed by one level, so relative links were verified and corrected where required (see final report §27 for the link-check command and result). Any residual broken link is listed in the final report's validation section — none knowingly left.

## 4. Documentation tree after Part 6

```text
docs/
├── SKYLAR_MASTER_BLUEPRINT.md          ← new consolidated overview
├── architecture/    (14 Part-2 docs + 5 Part-5 standards + README)
├── research/        (~24 docs: profiles, matrices, registers, devpilot/, cybersecurity/, cloud-and-devops/, benchmarks index)
├── roadmap/
│   ├── part-04/     (18 roadmap docs)
│   ├── part-05/     (11 workflow/governance docs)
│   └── part-06/     (13 Part-6 docs — this package)
└── reports/         (README index + part-01..part-06)
```

## 5. Rules going forward

1. One final report per part, in `docs/reports/part-NN/` — never flat, never duplicated.
2. Historical reports are immutable except link-path corrections (annotated).
3. `docs/` categories fixed by Part 5 governance: architecture / research / roadmap / reports + the single blueprint at `docs/` root.
4. The blueprint links to canonical docs; it does not host detail specs.
5. New topics get a home in the existing categories or a justified new one — no redundant categories.
