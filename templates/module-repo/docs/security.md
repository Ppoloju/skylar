# Security and threat model

<Module name> follows `docs/architecture/MODULE_SECURITY_STANDARD.md`.

## Data flow

<Draw or list: input source -> module process (127.0.0.1:<port>) -> local data
folder -> optional allow-listed host. Name every data class that enters or leaves.>

## Assets

- <What the module holds or protects.>

## Threats and controls

| Threat | Control | Test |
|---|---|---|
| Missing or wrong token | Bearer check in constant time; 401 envelope | `tests/security/` |
| Token scope too wide | Scoped token with named permissions; module re-checks | `tests/security/` |
| Outbound data leak | `allowed_hosts` empty by default; egress policy tests | `tests/security/` |
| Secret in logs or errors | Redaction; no paths or stack traces in bodies | `tests/security/` |
| Prompt injection through untrusted text | Untrusted fence; `provenance.untrusted` | `tests/security/` |
| <Module-specific risk> | <Control> | <Test> |

## Limits

- Loopback only by default; a non-loopback bind needs TLS and explicit approval.
- No access to `backend/.env`, `backend/data/skylar.db`, the vault, backups or voices.
- <Any capability that is mock-only or needs human approval.>

## Review record

- Date: <YYYY-MM-DD>
- Reviewer: <name>
- Open items: <list or "none">
