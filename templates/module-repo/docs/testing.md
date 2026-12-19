# Testing

<Module name> follows the SKYLAR testing standard: offline by default, contract
first, honest evidence.

## Layers and where they live

| Layer | Folder | Notes |
|---|---|---|
| Unit and component | `tests/unit/` | Pure logic and fakes; no network |
| API | `tests/api/` | Route shapes and errors through `TestClient` |
| Contract | `tests/contract/` | Runs `contracts/modules/v1/contract_tests/` with this module's profile |
| Security | `tests/security/` | Auth denial, egress deny, redaction, path and untrusted-input checks |
| Integration | `tests/integration/` | Module-local flows with local stores |
| Fixtures | `tests/fixtures/` | Small synthetic or public data only |

## Gates

- Every pull request: lint, format, mypy, offline tests, contract kit, secret scan,
  dependency audit, ignore-file check (`SECURITY_AND_QUALITY_GATES.md` G-CODE).
- Stage C: clean clone, `uv sync --frozen`, full offline suite, standalone CPU demo
  and a filled `docs/stage-c-report.md`.
- Stage D: threat model, security tests, licence assessment.

## Coverage and evidence

Coverage targets are set for this module in `docs/testing.md` with a reason; there
is no blanket percentage. A skipped or unrun test is reported as such, never as a pass.
