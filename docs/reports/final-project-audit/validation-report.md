# F — Validation report

## Checks performed this audit

| Check | Command / method | Result | Evidence |
|---|---|---|---|
| Branch/HEAD/history/tags | `git rev-parse`, `git log`, `git tag -l` | `main` @ `899e97b`; `v0.1-prototype` present; Part 10 commit `e55c1e4` in history | `verified` |
| Working tree | `git status --short` | Clean at start; only audit doc edits after | `verified` |
| Ledger integrity | `git diff e55c1e4..HEAD -- idea/part-06-implementation-plan.md` | Only appended readiness note; no status flips | `verified` |
| `idea/` scope diff | `git diff e55c1e4..HEAD -- idea/` | Scope/governance sections appended; benchmarks committed | `verified` |
| Backend task check | `cd backend && uv run python scripts/tasks.py check` | **PASS** — ruff clean, format 183 files, mypy 63 files, pytest 725 passed / 1 skipped (114s) | `verified` |
| Markdown links | Python scan, repo-wide | 232 md files, 876 relative links, **0 broken** | `verified` |
| Reference register | Extraction + grep | 103 unique repos; 8 starred; `100_days_100_web_project` absent from catalogue | `verified` |
| Capability matrix | Row count + path existence | 79 rows; all 37 source paths exist | `verified` |
| Module repos/submodules | `ls`, `.gitmodules` | None exist | `verified` |
| A5 artifacts | `ls .github/workflows`, `find` | `no-coauthor.yml`/`sync_agent_rules.py` absent | `verified` |
| SentinelMind state | `module.yaml` read | `mock_only`, `allowed_hosts: []` | `verified` |
| Decision registers | Read | D1–D10 pending, Q1–Q17 open, ADR-019–026 present | `verified` |
| Commit trailers | `git log --format="%(trailers)"` | None in recent history | `verified` |

## Checks not performed / limitations

- Frontend Vitest/Playwright not re-run (no frontend changes; prior results `agent_reported`).
- Live provider, voice, phone, PostgreSQL parity and GitHub-side checks remain unverified (documented gaps, Roadmap A7/A8).
- Licence/maintenance freshness of the 103 reference repos not re-verified live — register itself marks unverified entries.
- Historical test claims inside part reports not re-executed beyond `tasks.py check`.
- `idea/README.md` stale status line left for Roadmap A4 (spec-file edits user-gated).

## Commit

Recorded post-commit in repository-and-git-audit.md and the user-facing summary.
