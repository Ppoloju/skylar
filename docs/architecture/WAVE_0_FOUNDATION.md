# Wave 0 foundation record

**Status: established 19 December 2026.** D1–D10 and Q2–Q12, Q15 were resolved on
18 December 2026. This record lists where each of the 20 Wave 0 deliverables lives
and what proves it. It does not create a module repository and does not authorise
Wave 1A: the first module slice still needs the user's go-ahead.

## 1. Contract v1 freeze

- Contract version: `1.0.0`, frozen 19 December 2026.
- Normative copy: [`contracts/modules/v1/CONTRACT.md`](../../contracts/modules/v1/CONTRACT.md).
- JSON Schemas (Draft 2020-12): 9 files in `contracts/modules/v1/schemas/`.
- Fixtures: 19 valid and 5 invalid examples in `contracts/modules/v1/fixtures/`.
- Shared kit: `contracts/modules/v1/contract_tests/` (`contract_kit.py`,
  `reference_app.py`, `README.md`). It checks the nine items of
  `MODULE_API_STANDARD.md` section 15 plus schema shape and provenance.
- Proof: `backend/tests/test_module_contract_v1.py` (29 tests) checks that every
  schema is a valid Draft 2020-12 schema, validates every fixture, runs the kit
  against the reference module (all nine checks pass) and proves the kit rejects
  two broken copies (`fault="auth"` and `fault="error"`).
- Last full check after these changes: `cd backend && uv run python scripts/tasks.py check`
  passed with ruff and format clean, mypy clean on 65 files, **762 passed, 3 skipped**.
  The shared contract kit in `contracts/modules/v1/contract_tests/` is inside this
  check: `tasks.py` runs ruff and format over both folders, and mypy strict lists
  the kit in `backend/pyproject.toml`; CI and the pre-commit hooks use the same paths.
- Baseline rerun on 19 December 2026 (working tree, not committed):
  `tasks.py security` exited 0 (pip-audit and `npm audit --omit=dev`, 0 vulnerabilities);
  gitleaks directory scan found no leaks in `contracts/`, `templates/` and `config/`;
  frontend Vitest exited 0; Playwright passed **22 tests**.
- Clean-clone baseline (Roadmap A9): `scripts/clean_check.py` passed on
  19 December 2026 on commit `5b25f84` (clean checkout: OK — fresh export of HEAD,
  `uv sync --all-packages`, `npm ci` and `npm run build`, migrations on a fresh
  `DATABASE_URL`, page, data routes 401/200, `/api/settings` local-only, a
  streamed chat and its message after a restart). The run first failed because the
  script's own test token was 17 characters, below the 24-character minimum;
  commit `5b25f84` lengthened that token and the rerun passed.

## 2. The 20 deliverables

| # | Deliverable | Where it lives |
|---:|---|---|
| 1 | API contract v1 specification | `contracts/modules/v1/CONTRACT.md` |
| 2 | Contract JSON Schemas | `contracts/modules/v1/schemas/*.schema.json` |
| 3 | Contract-test fixtures and kit | `contracts/modules/v1/fixtures/`, `contracts/modules/v1/contract_tests/` |
| 4 | Uniform error model | `contracts/modules/v1/schemas/error.schema.json`, `CONTRACT.md` rule 7 |
| 5 | Streaming event model (SSE) | `contracts/modules/v1/schemas/stream_event.schema.json` |
| 6 | Async task model | `contracts/modules/v1/schemas/task_status.schema.json` |
| 7 | Idempotency model | `contracts/modules/v1/schemas/execute_request.schema.json`, `CONTRACT.md` rule 5 |
| 8 | Authentication model | `docs/architecture/MODULE_SECURITY_STANDARD.md` section 3, `CONTRACT.md` rule 2 |
| 9 | Scoped-token design | `docs/architecture/MODULE_TOKEN_DESIGN.md`, ADR-026 |
| 10 | Egress policy standard | `contracts/modules/v1/egress_policy.md` |
| 11 | Evidence and provenance model | `contracts/modules/v1/schemas/provenance.schema.json` (five evidence levels) |
| 12 | Repository structure standard | `docs/research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md` section 4, `docs/architecture/REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md` |
| 13 | Module README standard | `templates/module-repo/README.md`, standard section 5 |
| 14 | CI workflow template | `templates/module-repo/.github/workflows/ci.yml`, with `templates/module-repo/scripts/gitleaks.sh` |
| 15 | Security checklist | `docs/roadmap/part-05/SECURITY_AND_QUALITY_GATES.md` section 3, `templates/module-repo/docs/security.md` |
| 16 | Testing standard | `docs/roadmap/part-05/TESTING_AND_VERIFICATION_STRATEGY.md`, `templates/module-repo/docs/testing.md` |
| 17 | Stage C completion report template | `templates/stage-c-report.md` |
| 18 | Release and compatibility policy | `docs/architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md`, `CONTRACT.md` section 3 |
| 19 | Central registry design | `docs/architecture/MODULE_REGISTRY_ARCHITECTURE.md`, `config/modules.yaml.example`, `config/README.md` |
| 20 | Integration-adapter design | `docs/roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md` section 2, `docs/architecture/FINAL_INTEGRATION_STRATEGY.md` |

Template index: `templates/README.md`. The module repository template covers the
README identity block, `LICENSE`, `pyproject.toml`, `.env.example`, `.gitignore`,
`VERSION`, `CHANGELOG.md`, the CI workflow, the security, testing and licence pages,
and `docs/standalone-demo.md` (the standalone CPU demo with its commands and
expected output).

## 3. Ownership

- Single implementation owner for Wave 1A: the repository owner (solo author).
- E09 policy and audit interface ownership: with the central owner until the user
  names another owner. The interface stays in the central gateway; no module may
  weaken it (`MODULE_SECURITY_STANDARD.md`).

## 4. What this did not do at freeze

- At the 19 December 2026 freeze, no module repository existed; the 28-module
  target stayed a plan.
- At that date no central registry loader, token issuer or adapter existed yet.
- The real-phone check under Gate 12 is still open and needs a real phone.
- No Part 6 phase box changed; the implementation gate note points here.

**Status update (2026-12-26):** two independent repositories now exist:
`modules/skylar-module-software-engineering/` (M12) and
`modules/skylar-module-llm/` (E03). They are untracked nested Git repositories,
not registered Git submodules. The central repository now has a hash-only
registry loader, child process helper, startup/shutdown process wiring, token
rotation/revocation with audit, and thin M12 and E03 adapters. No live
`config/modules.yaml` exists yet. On-demand scheduling, health polling and
generic capability routing remain not built. Updated 2026-12-27: both adapters
use typed `Settings` and `backend/.env.example`; the gateway enforces
`auth.scopes` for enabled registry records; E03 health/stream routes write
central audit events; the E03 adapter moved to
`backend/api/skylar_api/adapters/llm.py`. See the
[complete audit](../reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md) and
submodule record in [`MODULE_REPOSITORY_PLAN.md`](MODULE_REPOSITORY_PLAN.md) §11.

**Status update (2027-01-02):** all three module repositories (E03, M12 and E11)
are now registered Git submodules in `.gitmodules`, pinned in the central index.
E11 `skylar-module-research` is a standalone module with Stage C passed and no
central adapter yet. The live
`config/modules.yaml`, health poller, on-demand scheduler, registry API and
generic `POST /api/modules/{module_id}/execute` and
`GET /api/modules/{module_id}/status/{task_id}` routes exist. Central chat uses
E03 through its HTTP adapter when `USE_MODULE_LLM=1` and
`SKYLAR_NETWORK_ALLOWED=1`, and falls back to central `packages/llm` otherwise.

## 5. Next step after this record

Wave 1A started in part: the M12 DevPilot MVP and the E03 LLM module exist in
independent repositories, with thin central adapters. E11 `skylar-module-research`
also exists as a standalone repository with Stage C passed, but it has no
central adapter or enabled registry record yet. The remaining Wave 1A items
(E08 extraction, E11 central adapter, full central adapter slice) wait for the
user's go-ahead. Gate 12's real-phone check stays open.
