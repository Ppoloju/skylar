# Engineering Foundation and Contract Plan (Wave 0)

**Status:** Proposed Wave 0 prerequisites (Part 4). **None of these artifacts has been created or frozen yet.**

---

## 1. Wave 0 Deliverables Inventory (20 Items) & Approval Matrix

| # | Foundation Item | Purpose & Key Contents | Requires User Approval? | Can Be Specified Without Approval? | Where It Will Live (Once Approved) |
|---:|---|---|---|---|---|
| 1 | **API Contract v1 Specification** | Freeze `/health`, `/capabilities`, `/v1/execute`, `/v1/status/{task_id}`, `/v1/tasks/{task_id}/cancel` (D5). | **Yes (D5)** | Draft ready in Part 2/3 | `skylar/contracts/modules/v1/CONTRACT.md` |
| 2 | **Contract JSON Schemas** | Machine-readable JSON Schema / OpenAPI 3.1 definitions for all 5 endpoints + capability metadata. | **Yes (D5)** | Yes (draft schemas) | `skylar/contracts/modules/v1/schemas/*.json` |
| 3 | **Contract-Test Fixtures & Kit** | Reusable pytest contract suite verifying health, capabilities, auth 401/403, sync/async, cancel, unknown-field 400, idempotency 409, no-leak errors. | **Yes (D5)** | Yes (draft test suite) | `skylar/contracts/modules/v1/contract_tests/` |
| 4 | **Uniform Error Model** | Standard `{"error": {"code", "message", "request_id", "details"}}` mapping HTTP 400/401/403/404/409/413/422/429/500/503/504 with `Retry-After`. | **Yes (D5)** | Yes (already matches `skylar_api/errors.py`) | `skylar/contracts/modules/v1/schemas/error.schema.json` |
| 5 | **Streaming Event Model (SSE)** | Freeze SSE frames for `E01/E03/E06`: `started` (`run_id`/`task_id`), `delta`, `done`, `error`, `stopped` (preserving partial-save contract). | **Yes (D5)** | Yes (aligns with `main.py` & Appendix D) | `skylar/contracts/modules/v1/schemas/stream_event.schema.json` |
| 6 | **Async Task Model** | States `queued -> running -> cancelling -> cancelled | succeeded | failed`, `progress`, `ttl_s >= 3600`, `restart_safe` flag, bounded outputs. | **Yes (D5)** | Yes | `skylar/contracts/modules/v1/schemas/task_status.schema.json` |
| 7 | **Idempotency Model** | Mandatory `Idempotency-Key` for `write`/`external`/`destructive` calls; 24h default window; `409 idempotency_conflict` on payload mismatch. | **Yes (D5)** | Yes | `skylar/contracts/modules/v1/schemas/execute.schema.json` |
| 8 | **Authentication Model** | Gateway keeps user master/device tokens; integrated modules require bearer auth even on `127.0.0.1`; constant-time compare. | **Yes (D6)** | Yes | `docs/architecture/MODULE_SECURITY_STANDARD.md` + contract |
| 9 | **Scoped-Token Design** | Per-module bearer tokens, SHA-256 hashed centrally, capability scopes (`namespace.verb`), rotation/revocation, separate module-to-module tokens. | **Yes (D6)** | Yes | `skylar/config/` + `skylar_api/modules/tokens.py` spec |
| 10 | **Egress Policy Standard** | Default `allowed_hosts: []`; block loopback/private/link-local/cloud metadata unless explicitly allow-listed; hop-by-hop redirect + size/time caps. | **Yes (D6 / D1)** | Yes | `skylar/contracts/modules/v1/egress_policy.md` |
| 11 | **Evidence & Provenance Model** | Preserve `UntrustedText` (`untrusted: true`), `origin` (`typed|voice`), `data_classification`, `X-SKYLAR-Trace-ID`, and DevPilot's 5 verification levels (`verified`..`unverified`). | **Yes (D4 / D5)** | Yes | `skylar/contracts/modules/v1/schemas/provenance.schema.json` |
| 12 | **Repository Structure Standard** | Exact `skylar-module-<short-name>` layout (`src/`, `tests/{unit,integration,contract,fixtures}`, `docs/`, `scripts/demo.*`, `contracts/`). | **Yes (D10)** | Yes (defined in Part 3) | `docs/research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md` |
| 13 | **Module README Standard** | Mandatory identity block declaring `experimental|verified|integrated|deprecated`, contract `1.x`, standalone guarantee, canonical ownership. | **Yes (D10)** | Yes | Module template `README.md` |
| 14 | **CI Workflow Template** | Pinned-SHA GitHub Actions (`uv sync --frozen`, `ruff check`, `ruff format --check`, `mypy`, `pytest` offline, contract tests, `gitleaks`, `pip-audit`, `.env`/data ignore check, `no-coauthor` check). | No (operationalizes `CONTRIBUTING.md` + `ci.yml`) | **Yes** | Template `.github/workflows/ci.yml` |
| 15 | **Security Checklist** | Pre-release & integration security gate (threat flow, auth 401/403, egress deny, secret scan, dep audit, error non-leakage, untrusted fence, mock-only guard). | No (extends existing security policy) | **Yes** | `docs/roadmap/part-04/SECURITY_AND_QUALITY_GATES.md` |
| 16 | **Testing Standard** | Mandatory offline unit + fake-provider + failure-path + contract + read-only/egress tests; no model downloads in CI; coverage ≥80% target. | No (extends Part 6 DoD) | **Yes** | Template `docs/testing.md` |
| 17 | **Stage C Completion-Report Template** | Standardized evidence report (repo URL, commit SHA, OS/Python/uv versions, exact commands + exit codes, demo RAM/runtime, contract version, gaps). | No | **Yes** | Section 2 below |
| 18 | **Module Release & Compatibility Policy** | SemVer `MAJOR.MINOR.PATCH`, immutable `v*` tags, `VERSION` + `CHANGELOG.md`, central pin upgrade/rollback procedure, 30-day/1-minor deprecation rule. | **Yes (D5/D10)** | Yes (defined in Part 2) | `docs/architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md` |
| 19 | **Central Registry Design** | `config/modules.yaml` schema, port allocation table (Q4: e.g., `8801–8828` on `127.0.0.1`), `SKYLAR_HOME/modules/<id>`, `heavy` slot flags. | **Yes (D2 / Q4)** | Yes | `CENTRAL_SKYLAR_PLATFORM_ROADMAP.md` |
| 20 | **Integration-Adapter Design** | Central `ModuleClient` interface, thin per-module translator pattern, feature-flag switching (`USE_MODULE_<ID>`), down-module fallback contract. | No (internal central design once D5/D6 approved) | **Yes** | `STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md` |

---

## 2. Standard Stage C Verification Report Format

Every module completion claim must emit a verified report matching this schema (stored in the module's verification artifacts and consumed by DevPilot / human review):

```markdown
# Stage C Verification Report — <skylar-module-name>

- **Module ID:** <E0x | Mxx>
- **Repository & Commit:** <repo-url> @ <full-40-char-sha> (tag: <vX.Y.Z or none>)
- **Contract Version Tested:** <1.0>
- **Environment:** OS=<Windows 11 | Ubuntu 24.04>, Python=<3.12.x>, uv=<0.11.x>
- **Clean-Clone Verification Date (UTC):** <YYYY-MM-DDTHH:MM:SSZ>

## Checks Executed (Post-Final-Edit)
| Check | Command | Exit Code | Counts / Result | Timestamp (UTC) |
|---|---|---|---|---|
| Dependency sync | `uv sync --frozen` | 0 | Clean | ... |
| Lint & format | `uv run ruff check . && uv run ruff format --check .` | 0 | 0 issues | ... |
| Type check | `uv run mypy` | 0 | Clean | ... |
| Unit + contract + security tests | `uv run pytest` | 0 | X passed, 0 failed, Y skipped (reason) | ... |
| Secret scan | `gitleaks ...` | 0 | 0 leaks | ... |
| Dependency audit | `uv run --with pip-audit pip-audit` | 0 | 0 advisories | ... |
| Standalone CPU demo | `uv run python scripts/demo.py` | 0 | Completed in Xs, peak RAM ~Y MB | ... |

## Contract Endpoints Verified
- `GET /health` -> 200 (<1s, no heavy model load)
- `GET /capabilities` -> matches `contracts/modules/v1/`
- `POST /v1/execute` (sync & async) + `GET /v1/status/{id}` + `POST /v1/tasks/{id}/cancel` -> verified
- Auth failure (401/403), unknown field (400), idempotency conflict (409) -> verified

## Known Limitations, Skips & Licences
- Licence review (`docs/licence-assessment.md`): <pass / conditions>
- Skipped optional live/GPU tests: <explicit list>
```
