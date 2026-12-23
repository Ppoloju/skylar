# Scoped module token design

**Status: design frozen as part of Wave 0, 19 December 2026 (decision D6 of 18 December 2026).**
On 22 December 2026 the central rotation/revocation/audit path was implemented for the existing M12 and E03 LLM adapters: `module_tokens` stores only SHA-256 hashes, an ignored runtime token file (`SKYLAR_MODULE_TOKEN_DIR`, mode 0600) carries the active plain token, and `scripts/module_tokens.py` rotates, revokes, lists and audits. Central rotation and revocation also sync the hash-only `tokens.json` and `token-audit.jsonl` in the M12 and E03 LLM module data folders (`SKYLAR_MODULE_M12_DATA_DIR` / `SKYLAR_MODULE_LLM_DATA_DIR`, with the module's own `MODULE_*_DATA_DIR` as fallback), so one central command gives the module a new accepted token or a 401 for a revoked one without a restart. The registry loader and module process start in Section 6 remain future work.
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
- Capability `risk` is separate from scopes: a token can hold `write` scope, and a write
  call can still need human approval in central `skylar`. A module never approves its own
  action.

## 3. Rotation and revocation

- **Rotate:** generate a new token, write the new hash beside the old one for one overlap
  window (or replace it while the module restarts), inject the new plain token, remove the old
  hash. The module sees the new value at restart. A rotation is recorded in the audit log.
- **Revoke:** clear the hash and the scopes and stop the module process. The next call fails
  at registration or returns `401 unauthorized`. Revocation is immediate on the central side.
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
