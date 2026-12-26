# Documentation governance

**Status:** Proposed documentation standard for the whole repository — how `docs/`, `idea/`, `setup/` and module docs are organised, named, linked and kept honest.
**Source documents:** Part 5 tasking, [`docs/roadmap/part-05/DOCUMENTATION_CONSOLIDATION_PLAN.md`](DOCUMENTATION_CONSOLIDATION_PLAN.md) (inventory/registers), existing `docs/` conventions, `CONTRIBUTING.md`.
**Date:** 2026-12-16

---

## 1. Documentation map and canonical locations

| Location | Holds | Authority |
|---|---|---|
| `idea/` | Original specification (10 parts), benchmarks, ADR log, **sole implementation ledger** | Authoritative — never rewritten by derived docs |
| `docs/architecture/` | Master architecture, module catalogs, contracts, security/standards, integration | Canonical working architecture |
| `docs/research/` | Technical research, OSS intelligence, benchmarks index, decisions/open questions, risks, sources | Canonical research |
| `docs/reports/` | Final reports: every part in `part-NN/` subdirs (`part-01` … `part-10`); index at `docs/reports/README.md` | Canonical reports — one copy each |
| `docs/roadmap/` | `part-04/` roadmap set; `part-05/` workflow/standards set; future parts likewise | Canonical planning |
| `setup/` | Machine/environment notes (environment.md, free-gpu.md, agentic-ai.md, searxng.md) | Reference |
| `modules/sentinelmind/` | SentinelMind spec + research notes | Spec home (mock-only) |
| `reference/` | Read-only third-party references — git-ignored, never imported/linted/copied | Restricted |
| Module repos `docs/` | Per-module docs per structure standard | Module-canonical |

`docs/standards/` was **not** created: engineering standards live in `docs/architecture/` alongside the architecture they standardise — a separate folder would split related content without benefit.

## 2. File conventions

- **Naming:** `SCREAMING_SNAKE_CASE.md` for canonical docs (existing convention); lowercase for folder indexes where already established.
- **Required header block** on every canonical doc:

```markdown
# Title
**Status:** proposed | accepted | implemented | historical
**Source documents:** links to idea/ sections and upstream docs
**Related documents:** sibling canonical docs
**Date:** YYYY-MM-DD
```

- **Status vocabulary:** `proposed` (not approved), `accepted` (approved, not built), `implemented` (verified in code), `historical` (superseded, kept for record). Never label proposed work as implemented.
- **Evidence labels** for claims: `verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`.
- **Module IDs:** E01–E11 (existing boundaries), M01–M17 (specialised); SentinelMind internal components keep Appendix A names inside M14. State which namespace is meant.
- **Decision references:** cite D1–D10 / Q1–Q17 / ADR-nnn when a doc depends on a pending decision.

## 3. Linking rules

- Relative Markdown links between docs; links into `idea/` use `../../idea/...` style relative paths.
- Link to the **canonical** document, not copies; if a duplicate is ever created, link to canonical and record it in the overlap register.
- Every research claim links to `SOURCE_REGISTER.md` entries or the original `idea/` section.
- Benchmark data is linked, not copied: `docs/research/BENCHMARK_INVENTORY.md` → `idea/benchmarks/*.json`.
- Broken links are discrepancies — fix or record in the discrepancy register.

## 4. Content rules

1. `idea/` is authoritative for scope; derived docs link back and never silently override it. Conflicts are recorded with the authoritative source named.
2. Distinguish **existing** (code present), **proposed** (design target), **research recommendation**, and **approved decision** — always.
3. A document's existence is not approval; pending decisions stay pending until the user approves.
4. Preserve unique information when consolidating; prefer merging into canonical docs over deleting.
5. Update the relevant index (`docs/architecture/README.md`, `docs/research/README.md`, `docs/roadmap/part-NN/README.md`) when adding/removing docs.
6. Final reports have exactly one canonical copy.

## 5. Change management for docs

- Docs changes follow the same PR rules as code (`PULL_REQUEST_AND_RELEASE_WORKFLOW.md`) but may use the docs-only evidence tier.
- Moving/renaming a canonical doc requires updating all incoming links and recording the move in the consolidation manifest.
- Deleting a doc requires proving: true duplicate, obsolete generated artifact with no unique info, or content preserved in canonical doc + references updated. Otherwise retain and flag for user review.
- `idea/` files are never moved, renamed or edited by documentation work.

## 6. Validation

After doc changes, run link/existence checks (script or manual): all internal Markdown links resolve, `idea/` links resolve, canonical docs exist, no duplicate report copies, benchmark files untouched, ledger untouched. Results are recorded in the Part final report with commands and exit codes.
