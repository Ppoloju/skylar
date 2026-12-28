# SKYLAR repository cleanup register

**Date:** 2026-12-28

**Purpose:** record the physical migration and cleanup performed in Phase 2, per the safe-deletion workflow. Links to [`MIGRATION_REGISTER.md`](MIGRATION_REGISTER.md) for the full source-to-destination map.

## Summary

- The original `idea/` directory was physically moved into the lifecycle structure: `idea/` → `docs/01-idea-and-vision/idea/`. All 13 files (10 parts, README, 7 benchmark files) retained with content unchanged.
- All 95 Markdown links that pointed at `idea/` were rewritten to the new location. Link check after migration: 1,599 relative links, 9 broken, all 9 are pre-existing false positives (PowerShell code text and a searxng template syntax) unrelated to this change.
- Untracked, gitignored generated artefacts were removed locally: `dist/`, `backend/.pytest_cache/`, `backend/.mypy_cache/`, `backend/.ruff_cache/`, `backend/workspace/`, and temporary `.tools/skylar-*` folders. These are not part of version control.
- No tracked source, test, configuration, API, contract, or nested-repository file was changed. The nested repositories `modules/skylar-module-llm/` and `modules/skylar-module-software-engineering/` remain untracked and untouched.
- No tracked documentation file was deleted. Historical reports, roadmap packages and research references were retained as historical evidence, per the preservation rules in `docs/archive/README.md`.

## Actions taken

| # | Original path | Category | Classification | Action | Destination | Verification |
|---:|---|---|---|---|---|---|
| 1 | `idea/` (whole directory) | Original specification | Moved | `git mv` into lifecycle stage 1 | `docs/01-idea-and-vision/idea/` | Content unchanged; `git status` shows rename |
| 2 | 95 Markdown links to `idea/` | Documentation references | Updated | Rewritten to new relative path | (in place) | Link check run |
| 3 | `docs/01-idea-and-vision/idea/README.md` (4 setup links) | Documentation references | Updated | `../setup/` → `../../../setup/` | (in place) | Link check run |
| 4 | `dist/` | Generated build output | Removed (local, gitignored) | Deleted | — | Not tracked |
| 5 | `backend/.pytest_cache/` | Tool cache | Removed (local, gitignored) | Deleted | — | Not tracked |
| 6 | `backend/.mypy_cache/` | Tool cache | Removed (local, gitignored) | Deleted | — | Not tracked |
| 7 | `backend/.ruff_cache/` | Tool cache | Removed (local, gitignored) | Deleted | — | Not tracked |
| 8 | `backend/workspace/` | Empty local folder | Removed (local, gitignored) | Deleted | — | Not tracked |
| 9 | `.tools/skylar-stop-*`, `.tools/skylar-cold-*` | Temporary tool output | Removed (local, gitignored) | Deleted | — | Not tracked |
| 10 | `docs/01-idea-and-vision/README.md` | Stage index | Updated | Links normalized to `idea/...` | (in place) | Link check run |
| 11 | `docs/PROJECT_KNOWLEDGE.md`, `docs/MIGRATION_REGISTER.md`, `docs/README.md`, `docs/archive/README.md`, `docs/decisions/README.md`, `docs/07-implementation/README.md`, `CONTRIBUTING.md`, `README.md` | Central navigation | Updated | Paths updated to new idea location | (in place) | Link check run |

## Additional action: historical report archival (2026-12-28)

The following historical report folders were moved from `docs/reports/` into `docs/archive/reports/` to reduce clutter in the active documentation navigation. The two current audit reports (`2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md`, `2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md`) remain in `docs/reports/`.

Folders moved: `final-project-audit/`, `part-01/` … `part-10/`, `post-part-10/`.
All internal links were rewritten; link check remains clean (only pre-existing false positives).

## Retained (historical, not removed)

- `docs/reports/` (Part 1–10, final-project-audit, post-part-10, dated audits) — retained as historical evidence per `docs/archive/README.md`.
- `docs/roadmap/part-05/` … `part-10/` — retained as dated planning records.
- `docs/architecture/`, `docs/research/` — retained in place to preserve 1,300+ internal links.
- `modules/sentinelmind/` — specification only, unchanged.
- `templates/`, `setup/`, `scripts/install_hooks.ps1`, `config/` — active supporting files.

## Uncertain / requires approval

- Registration of E03 and M12 as Git submodules — awaits owner approval; not done.
- Deletion of any tracked historical report — not done; retained as evidence. If later approved, migrate unique facts first and record in this register.

## Verification

- Markdown link check: 1,599 relative links; 9 broken, all pre-existing false positives (PowerShell `'$_.Size/1GB'` style text in `part-02-machine-and-tokens.md`, and searxng template syntax in downloaded `backend/data/searxng/`).
- `git diff --check`: to be run before commit.
- Protected files: no application source, tests, config, API, contract, or nested repository changed.
- Nested repositories: `modules/skylar-module-llm/` and `modules/skylar-module-software-engineering/` remain untracked and unmodified.

## Related

- [`MIGRATION_REGISTER.md`](MIGRATION_REGISTER.md) — full source-to-destination map.
- [`docs/PROJECT_KNOWLEDGE.md`](PROJECT_KNOWLEDGE.md) — central knowledge map.
- [`docs/archive/README.md`](archive/README.md) — historical record guide.

## Codebase audit (2026-12-28)

Audit of backend, frontend and supporting directories for unused files, dead code, stale env examples, empty directories and generated artifacts.

Categories checked:
- Empty directories: none found (all tracked dirs contain files).
- Tracked build/dist/cache/test-results/playwright-report artifacts: none.
- Files with stale/backup-like names: none (only `backend/scripts/backup.py`, a legitimate tool).
- Stale environment examples: `backend/.env.example` reviewed; all variables are read or explicitly reserved (ANTHROPIC_API_KEY is documented as reserved for a future provider). No removal.
- Templates: `templates/stage-c-report.md` and `templates/module-repo/` are referenced by docs and used as scaffolds; retained.
- Scripts: all files under `backend/scripts/` and `scripts/` are referenced by docs, tasks or CI; retained.
- Duplicate config: none found; single `config/modules.yaml.example`.
- Frontend: no obviously unused tracked source files; full dead-code detection requires a bundler/typecheck, which was not run in this pass.

Result: no tracked files were removed in this audit. The repository already had no committed generated artifacts, and all source/config files appear active. CRLF line endings across tracked text files were normalized to LF in the working tree (`.ps1`/`.bat`/`.cmd` keep CRLF per `.gitattributes`); no content change resulted because the index already stored LF.

### Deeper pass (2026-12-28)

- Backend: every tracked `.py` under `backend/` is referenced or is a pytest entry point; no removal.
- Frontend: all components referenced; only `schema.d.ts` appeared unreferenced by name, but it is a committed generated OpenAPI type file verified by CI and tests; retained.
- Empty directories: none.
- Conclusion: no additional files removed. Repository remains clean.

### Deeper dead-code audit (2026-12-28)

- Frontend: `tsconfig.json` has `noUnusedLocals` and `noUnusedParameters` enabled; `npm run build` (tsc --noEmit) passed, so no unused locals/params. No file-level unused exports found by component reference check.
- Backend: ruff selects `F` (pyflakes), covering F401 (unused imports) and F841 (unused locals); `tasks.py check` passed. Import-reference heuristic found no unused source files (only test entry points, which are not imported).
- Conclusion: no dead code or unused imports remain under the enforced rules. No files removed.
