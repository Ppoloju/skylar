# Stage C Verification Report — <skylar-module-name>

- **Module ID:** <E0x | Mxx>
- **Repository & Commit:** <repo-url> @ <full-40-char-sha> (tag: <vX.Y.Z or none>)
- **Contract Version Tested:** <1.0.0>
- **Environment:** OS=<Windows 11 | Ubuntu 24.04>, Python=<3.12.x>, uv=<0.11.x>
- **Clean-Clone Verification Date (UTC):** <YYYY-MM-DDTHH:MM:SSZ>

## Checks Executed (Post-Final-Edit)

| Check | Command | Exit Code | Counts / Result | Timestamp (UTC) |
|---|---|---|---|---|
| Dependency sync | `uv sync --frozen` | <0> | <Clean> | <...> |
| Lint & format | `uv run ruff check . && uv run ruff format --check .` | <0> | <0 issues> | <...> |
| Type check | `uv run mypy` | <0> | <Clean> | <...> |
| Unit + contract + security tests | `uv run pytest` | <0> | <X passed, 0 failed, Y skipped (reason)> | <...> |
| Secret scan | `bash scripts/gitleaks.sh git --redact --verbose` | <0> | <0 leaks> | <...> |
| Dependency audit | `uv run --with pip-audit pip-audit` | <0> | <0 advisories> | <...> |
| Standalone CPU demo | `uv run python scripts/demo.py` | <0> | <Completed in Xs, peak RAM ~Y MB> | <...> |

## Contract Endpoints Verified

- `GET /health` -> 200 (<1s, no heavy model load)
- `GET /capabilities` -> matches `contracts/modules/v1/`
- `POST /v1/execute` (sync & async) + `GET /v1/status/{id}` + `POST /v1/tasks/{id}/cancel` -> verified
- Auth failure (401/403), unknown field (400), idempotency conflict (409) -> verified
- Shared contract kit: `<ran checks, e.g. health, capabilities, auth, ...>`

## Known Limitations, Skips & Licences

- Licence review (`docs/licence-assessment.md`): <pass / conditions>
- Skipped optional live/GPU tests: <explicit list>

## Evidence Label

<verified | partially_verified | documentation_only | agent_reported | unverified> — <why>
