# Documentation cleanup register

Status: **post-Part-10 documentation maintenance**. No application code, tests, dependencies, configuration, user data, benchmark data or `idea/` content was changed.

## Summary

| Action | Count |
|---|---:|
| Files audited | 165 Markdown files under `docs/` |
| Files deleted | 0 |
| Files moved | 0 |
| Files merged | 0 |
| Files archived | 0 |
| Files retained | 165 |
| New reference-catalogue files created | 14 |
| New report files created | 7 |

## Findings

- No exact duplicate Markdown file was found by content hash.
- No empty placeholder documentation file was found.
- No broken internal Markdown link was found in the `docs/` tree.
- Files with overlapping subjects were retained because they serve different purposes. Examples:
  - `docs/research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md` records the Part 3 baseline and research naming proposal.
  - `docs/architecture/REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md` records the Part 5 normative module repository layout.
  - `docs/research/MODULE_RESOURCE_FEASIBILITY.md` records the research feasibility matrix.
  - `docs/architecture/MODULE_HARDWARE_FEASIBILITY.md` records contract-facing resource classes.
- Historical Part 1–10 reports and part-specific roadmap files are preserved as evidence.

## Classification summary

| Classification | Count |
|---|---:|
| CANONICAL | 36 |
| SUPPORTING | 23 |
| HISTORICAL | 106 |
| DUPLICATE | 0 |
| OUTDATED | 0 |
| ORPHANED | 0 |
| TEMPORARY | 0 |
| UNRESOLVED | 0 |

## Deliberate exclusions

The following pre-existing items were not staged or changed:

- `idea/benchmarks/agent_eval_llama3.2_1b.json`
- `idea/part-10-appendices-g-m.md`
- `backend/logs/`
- `backend/scripts/eval/memories.json`
- `backend/scripts/eval_memory.py`
- `backend/scripts/model_compare.py`
- `idea/benchmarks/model_compare.json`

These are user work, benchmark evidence, logs or scripts. They remain untouched.

## New files created

See `PART_10_CHANGE_REGISTER.md`-style evidence in `PART_10_COMMIT_VERIFICATION.md` for the Part 10 commit. The post-Part-10 additions are listed in the final validation report.
