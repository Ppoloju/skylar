# C — Documentation consistency

Corrections performed by this audit (all in `docs/`; no `idea/` or code touched) and discrepancies that remain.

## Corrections performed (FINAL_AUDIT_CHANGE)

| # | File | Problem | Correction |
|---|---|---|---|
| 1 | `docs/SKYLAR_MASTER_BLUEPRINT.md` | Stale claims: "docs/ entirely untracked", "tasks.py check fails at ruff", "two benchmark files uncommitted", baseline `72edc70`, missing v1.1 history row | Updated in place to v1.2: clean tree @ `899e97b`, `tasks.py check` verified passing (725 tests), benchmarks committed in `8b8920c`, A1/Q17 factual notes; change-history rows for v1.1/v1.2 added. Sections rewritten, not appended |
| 2 | `docs/archive/reports/post-part-10/idea-scope-reconciliation/scope-reconciliation-matrix.md` | Trailing shell heredoc garbage (`EOF`, `echo written`) committed into the markdown | Removed the two artifact lines; table content unchanged |
| 3 | `docs/reports/README.md` | Duplicate "Part 10 — Not started" row left over from before Parts 7–10 completed; part-11/post-part-10/final-audit packages unindexed | Removed stale row; added audit-package links |

## Discrepancies found and preserved (not corrected)

| Finding | Sources | Status |
|---|---|---|
| `idea/README.md` status line says "257 Python tests … Phase 8 is next" — actual: 725 backend tests passing, Phase 12 in progress | `idea/README.md` vs live `tasks.py check` | **Open** — owned by Roadmap A4/Q13–Q15; `idea/` spec edits remain user-gated, so recorded not fixed |
| Spec brief said "73 capabilities"; matrix actually has 79 rows | Task brief vs `scope-reconciliation-matrix.md` | Resolved as documentation — reports already say 79 |
| HSTS claimed in Phase 11.5 but absent from `headers.py`; unused `ANTHROPIC_API_KEY` | Part 1/4 findings, re-confirmed not fixed | Open — Roadmap A2/Q14 |
| README claims web research works; `packages/research` not wired to API/UI | Part 1/4 findings | Open — Roadmap A3/Q13 |
| Ledger follow-up table rows 5/11 contradict detailed checkboxes | Part 1 §H.6 | Open — Roadmap A4 |
| Ledger gained an appended readiness note post-`e55c1e4` referencing "Part 11 FINALIZED_WITH_FINDINGS_AND_COMMITTED" | `git diff` | Acceptable — no status flips; noted for traceability |
| Jules availability ending 2026-12-31 | part-08 tool matrix | Recorded risk, not a defect |

## Historical accuracy

Historical part reports (part-01…part-11, post-part-10, roadmap packages) were not rewritten. Where their claims are now stale (e.g. part-11's ruff-failure claim, Part 6's uncommitted-files claims), the canonical blueprint carries the corrected current state and this report records the difference — reports remain evidence of what was true when written.
