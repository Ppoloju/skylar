# Scoped module token design

**Status: design frozen as part of Wave 0, 19 December 2026 (decision D6 of 18 December 2026).**
On 22 December 2026 the central rotation/revocation/audit path was implemented for the existing M12 and E03 LLM adapters: `module_tokens` stores only SHA-256 hashes, an ignored runtime token file (`SKYLAR_MODULE_TOKEN_DIR`, mode 0600) carries the active plain token, and `scripts/module_tokens.py` rotates, revokes, lists and audits. Central rotation and revocation also sync the hash-only `tokens.json` and `token-audit.jsonl` in the M12 and E03 LLM module data folders (`SKYLAR_MODULE_M12_DATA_DIR` / `SKYLAR_MODULE_LLM_DATA_DIR`, with the module's own `MODULE_*_DATA_DIR` as fallback), so one central command gives the module a new accepted token or a 401 for a revoked one without a restart. On 23 December 2026 the remaining Section 6 work was implemented: `skylar_api/modules/registry.py` loads `config/modules.yaml` and accepts only a 64-character lowercase SHA-256 `auth.token_hash` (unknown fields and plain tokens are refused without echoing values), and `skylar_api/modules/process.py` starts a module with `SKYLAR_MODULE_<ID>_TOKEN` injected only through the child environment while removing central secrets and other modules' token variables. A review pass on 23 December 2026 tightened the loader to refuse URL credentials, queries or fragments, plain HTTP off loopback, module paths outside `SKYLAR_HOME/modules/<id>`, non-finite limits and a boolean or non-integer version. It also made process start remove every central `SKYLAR_*` setting, provider keys, `DATABASE_URL` and inherited module token variables, and refuse a disabled module or a record without a token hash. A test proves no plain token or full hash appears in logs, API responses or error envelopes. On 23 December 2026 a master-token-only central API and the Modules view added list, rotate, revoke and audit controls for module tokens; the API returns only public metadata and a short fingerprint, never the plain token or full hash. On 23 December 2026 the app startup path was wired too: `create_app` loads the registry, starts enabled modules with a `start` block for the app lifetime and stops them on shutdown; on-demand scheduling and health polling remain future work. On 23 December 2026 central revocation was also tightened: it writes `bootstrap_revoked: true` into the module `tokens.json`, and M12/E03 auth stops accepting the environment bootstrap hash while other active or retiring rotated hashes stay valid; a later rotation keeps that flag.
Related: ADR-026, `MODULE_SECURITY_STANDARD.md` section 3, `MODULE_REGISTRY_ARCHITECTURE.md`
section 8.

## 1. Token shape

- One random bearer token per module, generated with a cryptographic random source (for
  example `secrets.token_urlsafe(32)`, 256 bits).
- Prefix `skylar-module-<id>-` for identification in logs; the prefix is never enough to
  authenticate.
- The plain token exists in exactly two places: the module process environment
  (`SKYLAR_MODULE_<ID>_TOKEN`) and the ignored runtime configuration that starts it.
- Only the SHA-256 hash is stored, in the registry record (`auth.token_hash`) or the central
  database. It is never printed, logged or returned by an API.

## 2. Scopes and checks

- Each token carries a scope list of dotted permissions (`namespace.verb`), for example
  `reference.read`, `reference.write`. The registry record lists them in `auth.scopes`.
- Two checks happen on every call. The central gateway checks the user's permission and
  policy before routing. The module checks its own bearer token in constant time and checks
  that the capability's declared `permissions` are inside the token's scopes.
- A valid token without the capability scope returns `403 forbidden`.
- A missing, wrong, revoked or rotated-out token returns `401 unauthorized`.
- **Central gateway implementation (27 December 2026):** `skylar_api/modules/authorization.py` checks the required capability scope from `auth.scopes` for the M12 and E03 adapter routes when `config/modules.yaml` has an enabled record. Missing scopes and disabled records return `403 forbidden` and write a denied central audit event. A module with no registry record keeps the legacy feature-flag path and has no central scope list yet.
- Capability `risk` is separate from scopes: a token can hold `write` scope, and a write
  call can still need human approval in central `skylar`. A module never approves its own
  action.

## 3. Rotation and revocation

- **Rotate:** generate a new token, write the new hash beside the old one for one overlap
  window (or replace it while the module restarts), inject the new plain token, remove the old
  hash. The module sees the new value at restart. A rotation is recorded in the audit log.
- **Revoke:** clear the hash and the scopes and stop the module process. The next call fails
  at registration or returns `401 unauthorized`. Revocation is immediate on the central side.
  In the M12 and E03 implementation, central revocation also sets `bootstrap_revoked: true`
  in the module `tokens.json`, so the module rejects its environment bootstrap hash too.
- Tokens are rotated on suspected compromise and when a module's major version changes.
  There is no expiry timestamp in v1; revocation replaces expiry.

## 4. Module-to-module calls

- Separate token per calling route, stored in the calling module's protected environment,
  listed in the call target's allow-list.
- The user's master token and device tokens never leave the central gateway and are never
  forwarded to a module.

## 5. Storage rules

- Never in Git, fixtures, prompts, error bodies or logs. Register the plain value with log
  redaction where a module logs (the central `core.logging` redactor does this at home).
- Loopback TLS is optional; a non-loopback bind requires TLS and is refused by default.
- Tests use fixed non-secret dummy tokens and prove missing, wrong, revoked and
  insufficient-scope behaviour.

## 6. What C1 must build

1. `skylar_api/modules/tokens.py`: generate, hash, verify in constant time, rotate, revoke.
2. A registry loader for `config/modules.yaml` that accepts only a hash.
3. Process start that injects `SKYLAR_MODULE_<ID>_TOKEN` through the child environment, not
   process arguments.
4. A test that no token or hash appears in logs, API responses or error envelopes.

## 7. Verification and coverage (23 December 2026)

- Central `backend` check: ruff, format check, mypy and pytest passed with 817 tests passed and 4 skipped. The 4 skips are the PostgreSQL tests in the default SQLite run and the live module test when the module checkout is absent.
- Central token API and Modules view: backend tests cover list, rotate, revoke and audit, master-token-only access, error statuses and hiding raw tokens and hashes. The frontend suite passed 60 tests, including the Modules view rotate, revoke and audit flow.
- PostgreSQL 16.2: `tests/test_postgres.py` and `tests/test_module_tokens.py` passed 11 tests against a real server, covering the `0007_module_tokens` migration (columns, primary key, indexes, unique constraint, downgrade and upgrade), rotation, revocation and audit. The CI `postgres` job runs the same two files on `postgres:16` with `SKYLAR_TEST_DATABASE_URL`; that job was not run from this laptop.
- M12 software engineering: the module suite passed 72 tests. `tests/unit/test_followups.py` proves token issue, rotation with old and new tokens accepted (`200`), local revocation (`401` for the revoked token while the bootstrap and new tokens stay `200`), a `bootstrap_revoked` store rejecting the bootstrap token (`401`) while rotated tokens stay `200`, and audit/store files with no raw token. The central live test `backend/tests/test_module_token_live.py` starts the real M12 module and proves central rotation gets `200`, central revocation gets `401` for the revoked token and the environment bootstrap token while the other active rotated token stays `200`; the module test proves a later rotation keeps the bootstrap flag.
- E03 LLM: the module suite passed 81 tests. `tests/unit/test_tokens.py` proves rotation with old and new tokens accepted (`200`), local revocation (`401` while other tokens stay `200`), a `bootstrap_revoked` store rejecting the bootstrap token (`401`) while rotated tokens stay `200`, `tokens.json` with hashes only, audit output with no raw token or full hash, and the `manage_tokens.py` CLI rotate, list, revoke and audit path. The central live test starts the real E03 module and proves central rotation gets `200`, central revocation gets `401` for the revoked token and the environment bootstrap token while the other active rotated token stays `200`; the module test proves a later rotation keeps the bootstrap flag.
- Central sync, registry and process tests prove hash-only sync for both M12 and E03, central revocation writes `bootstrap_revoked: true` and later rotation preserves it, hash-only registry loading, plain-token rejection, unsafe URL and path rejection, finite limits, child-environment token injection not in arguments, removal of central settings and inherited module token variables, disabled or hashless start refusal, and no raw token or full hash in logs, API responses or error envelopes. Startup wiring tests cover registry load, enabled-module start, ignored disabled and startless records, shutdown terminate, failed-start isolation and invalid-registry refusal without echoing secrets.

## 8. Central API and UI (23 December 2026)

- `GET /api/modules/tokens`: list token metadata, optionally filtered by `module_id`. Each row has `id`, `module_id`, `label`, `status`, `fingerprint`, `created_at` and `revoked_at`; the plain token and full hash are never returned.
- `POST /api/modules/tokens/rotate`: create an active token for `module_id` and `label`, mark the older active label retiring, write the plain token to the protected runtime file, sync the hash-only module stores and append an audit event.
- `POST /api/modules/tokens/revoke`: mark one label revoked, clear the runtime file when it holds that label, sync the module stores so the label is revoked and `bootstrap_revoked: true` rejects the environment bootstrap hash, and append an audit event. A later rotation keeps the bootstrap revocation flag.
- `GET /api/modules/tokens/audit`: list central `module.token.rotate` and `module.token.revoke` audit events, newest first, without raw tokens or full hashes.
- All four routes require the master token; a paired device token gets `403 forbidden`. Unknown labels return `404`, duplicate labels return `409`, and invalid labels or module ids return `400`.
- The React `ModulesView` shows module health and a module token form, token table and token audit table. Rotate and revoke reload the list and audit trail; the page never displays a plain token.

## 9. Central gateway scope enforcement (27 December 2026)

- `backend/api/skylar_api/modules/authorization.py` implements `authorize_module_scope` and `ModuleScopeDenied`. The central gateway calls it before M12 scans, reports, comparisons, task checks and cancellation, and before E03 streamed completion.
- Registry records in `auth.scopes` are an allow-list: a missing scope or a disabled record denies the call at the gateway before any module request is sent. Tests cover allowed calls, missing scopes, disabled records, denied audit events and no prompt or token leakage in audit data.
- The E03 adapter moved to `backend/api/skylar_api/adapters/llm.py`, beside the M12 adapter wrapper, and reads `USE_MODULE_LLM`, `SKYLAR_MODULE_LLM_URL` and `SKYLAR_MODULE_LLM_TOKEN` through typed `Settings` and `backend/.env.example`.
- Remaining gap: modules called through the legacy environment-flag path without a registry record have no central scope list yet. Registering them in `config/modules.yaml` enables the gateway check; no live registry file exists by default.
