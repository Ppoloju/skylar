# Archive and Historical Records

This folder explains how SKYLAR preserves historical records. It is for historical traceability, not active documentation.

## What is historical

| Record group | Location | Date / purpose |
|---|---|---|
| Original specification | [`docs/01-idea-and-vision/idea/`](../01-idea-and-vision/idea/README.md) | Project conception to specification; preserved read-only |
| Part 1–10 final reports | [`archive/reports/part-01/`](../archive/reports/part-01/PART_01_FINAL_REPORT.md) … [`archive/reports/part-10/`](../archive/reports/part-10/PART_10_FINAL_REPORT.md) | Dated audit and planning evidence |
| Final project audit package | [`archive/reports/final-project-audit/`](../archive/reports/final-project-audit/README.md) | 2026-12-17 snapshot |
| Post-Part-10 records | [`archive/reports/post-part-10/`](../archive/reports/post-part-10/README.md) | 2026-12-17 cleanup, reference catalogue, scope reconciliation |
| Complete repository audit | [`reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md`](../reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md) | 2026-12-26 to 2026-12-27 current audit |
| Knowledge centralization report | [`reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md`](../reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md) | 2026-12-27 restructuring record |
| Part 4–10 roadmap packages | [`roadmap/part-04/`](../roadmap/part-04/README.md) … [`roadmap/part-10/`](../roadmap/part-10/README.md) | Planning and workflow records; Part 4 and Part 10 still hold active plans |
| Earlier audit package `part-11/` | Removed 2026-12-27; recoverable from Git history at commit `1b9c319` | Repeated `final-project-audit/`; unique facts moved to the 2026-12-26 audit |

## Preservation rules

- Historical reports keep their original dates and statements; they describe the repository at that date.
- Do not rewrite original records (`idea/`, dated reports) to match current code.
- Do not delete historical records merely to tidy folders.
- Use the [migration register](../MIGRATION_REGISTER.md) to see the disposition of every document.
- The physical files of the existing `docs/architecture/`, `docs/research/`, `docs/roadmap/` and `docs/reports/` trees were retained in place during the 2026-12-27 centralization to avoid breaking existing references. They are now reachable through the lifecycle index (`docs/README.md`) and are classified in the migration register as canonical detail, supporting or historical.
