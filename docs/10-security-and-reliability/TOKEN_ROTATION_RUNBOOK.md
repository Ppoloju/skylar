# Token Rotation Runbook

This runbook covers rotating and revoking module bearer tokens for E03 and M12.

## When to rotate

- A token is suspected to have leaked.
- A device or label is retired.
- A scheduled rotation window (recommended: every 90 days).

## Rotate a token

1. Run `uv run python scripts/module_tokens.py rotate --module <m12|llm> --label <label>`.
2. The script writes the active token to the ignored runtime token directory and stores only its SHA-256 hash in the database.
3. Restart the central API so it picks up the new token.
4. Confirm the module responds: `curl -H "Authorization: Bearer <token>" <module_url>/health`.

## Revoke a token

1. Run `uv run python scripts/module_tokens.py revoke --module <m12|llm> --label <label>`.
2. Restart the central API.
3. Confirm the old token returns 401.

## If a token leaked

1. Revoke the leaked token immediately.
2. Rotate to a new token.
3. Review audit logs for use of the leaked token.
4. Record the incident date and affected module in `docs/11-releases-and-current-state/`.

## Legacy fallback

`SKYLAR_MODULE_M12_TOKEN` and `SKYLAR_MODULE_LLM_TOKEN` in `.env` are legacy fallbacks only. Prefer the rotation script. Do not commit tokens.