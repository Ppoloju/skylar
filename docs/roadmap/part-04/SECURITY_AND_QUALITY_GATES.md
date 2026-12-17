# Security, Privacy and Quality Gates

**Status:** Proposed cross-module security & quality baseline (Part 4).  
**Rule:** Security is enforced at every stage (A–F), never bolted on at the end. Existing SKYLAR security controls (`headers.py`, `limits.py`, `devices.py`, `KillSwitch`, `Workspace`, `PermissionGate`, `RunTaint`, `UntrustedText`, `backup.py`) remain authoritative.

---

## 1. Division of Security Responsibilities (`E09` vs `M14` vs `M15`)

| Module / Component | Authoritative Security Role | Explicit Non-Responsibility |
|---|---|---|
| **Central Gateway + `E09` (`skylar-module-security`)** | Runtime authentication, master/device tokens, rate/body limits, headers, kill switch, `UntrustedText` boundary, central audit sink, policy evaluation, backup encryption policy. | Does not perform SCA/SBOM vulnerability scanning (`M14`) or agent red-teaming (`M15`). |
| **`M14` (`skylar-module-security-compliance`)** | Defensive SCA, dependency/config/SBOM checks, ASVS/AISVS/OWASP compliance mapping, risk reports, plus mock-only SentinelMind (`sentinelmind/`). | Does not perform live exploitation, credential theft, privileged OS monitoring, or replace central `E09` gateway enforcement. |
| **`M15` (`skylar-module-agent-security`)** | Controlled mock prompt-injection, tool-abuse, permission-bypass, and synthetic-exfiltration regression suites against `E07`/`E02` contracts. | Never runs against real credentials, live hosts, or production user data; never ships offensive phishing/exploit toolkits. |

---

## 2. Mandatory 21 Cross-Platform Security & Privacy Controls

| # | Control Area | Concrete Engineering Implementation |
|---:|---|---|
| 1 | **Authentication** | Central gateway holds user master/device auth; integrated modules require bearer auth on all `/v1/*` and `/capabilities` routes (even on `127.0.0.1`). |
| 2 | **Per-module scoped tokens** | Separate token per module (`SKYLAR_MODULE_<ID>_TOKEN`) scoped to declared capabilities; separate tokens for explicit module-to-module routes. |
| 3 | **Token hashing at rest** | Central registry stores SHA-256 hashes (matching `devices.py` pattern); plain tokens injected via protected runtime env only, never written to YAML or Git. |
| 4 | **Token rotation & revocation** | Central CLI/endpoint rotates module token hash, restarts/notifies module adapter, immediately invalidates old token (`401`). |
| 5 | **Least privilege** | Modules receive minimum payload (`data.send` allow-list); `context.permissions` is a hint re-verified against module token scopes; unknown tools/fields fail closed. |
| 6 | **Default-deny network egress** | `allowed_hosts: []` by default in `config/modules.yaml`; block loopback/private/link-local/metadata IPs in web fetchers (`E11`); hop-by-hop redirect checks. |
| 7 | **Loopback-first operation** | Every module binds `127.0.0.1` by default; `0.0.0.0`/`::` refused without explicit ADR-011 remote allowlist + TLS. |
| 8 | **Path & symlink safety** | Resolve canonical real-paths before access checks; reject `..`, UNC paths, drive-relative paths, 8.3 names, symlink escapes, and sensitive-file patterns (`.env*`, `*.pem`, `.ssh/`). |
| 9 | **Secret redaction** | Register secrets with log redactor (`core.logging` pattern); scan error bodies and DevPilot/M12 outputs; never include stack traces or absolute paths in HTTP errors. |
| 10 | **Untrusted input handling** | Web pages, uploaded PDF/DOCX, transcripts, video events, tool outputs, and repo files carry `untrusted: true` / `QuotedText` fencing across HTTP contracts. |
| 11 | **Prompt injection** | Preserve `UntrustedText` delimiters and `RunTaint` lethal-trio blocking (`private data + untrusted text` blocks outbound tools); never flatten untrusted text into system instructions. |
| 12 | **Approval workflows** | `read | write | external | destructive` risk levels; external/destructive denied by default; approvals bound to actor + exact args digest, single-use, TTL expiry (300s), voice writes require on-screen confirmation. |
| 13 | **Audit logs** | One-way append-only central `audit_events` (`suggested/approved/denied/attempted/completed/failed` + module call metadata without secrets/private payloads). |
| 14 | **Module isolation** | Separate OS processes on loopback; crash/timeout/circuit-breaker in one module never crashes `skylar` or affects other modules. |
| 15 | **Data ownership** | Logical owner per data class (`E04` memory, `E05` docs, etc.); isolated `${SKYLAR_HOME}/modules/<id>`; zero cross-module DB joins; central `export`/`delete` covers adapters. |
| 16 | **Dependency & licence review** | Mandatory `docs/licence-assessment.md` before Stage D; block AGPL/SSPL/ELv2/GPL contamination in MIT core (Piper stays subprocess per ADR-013; Lessac voice restricted). |
| 17 | **Supply-chain security** | Frozen `uv.lock` / `package-lock.json`, SHA-pinned GitHub Actions, `pip-audit` + `npm audit --omit=dev`, checksum-verified Gitleaks/model downloads, no auto-download on import. |
| 18 | **Reproducible builds** | `clean_check.py`-style clean-clone verification (`git archive` / fresh clone + `uv sync --frozen`) in CI & Stage C. |
| 19 | **Backup & recovery** | AES-256-GCM encrypted backups (`backup.py`) for central vault; module SQLite stores document local backup/retention/delete hooks. |
| 20 | **Failure isolation** | Bounded connect/read/total timeouts, max 2 retries on idempotent/keyed calls, `KillSwitch` propagates `/cancel` to all active async module tasks. |
| 21 | **Security regression tests** | Offline pytest security tests mandatory per module (auth, egress block, path safety, untrusted fence, redaction, error envelope) + `M15` mock suite. |

---

## 3. Baseline Security Tooling & Standards (Proposed, Not Yet Executed Across Modules)

- **Automated CI / Local Tools:** `Gitleaks` (MIT — secret scan, already in `skylar` CI/pre-commit), `pip-audit` & `npm audit --omit=dev` (already in `tasks.py security`), `pytest` security suites, optional `Trivy` (Apache-2.0 — SCA/IaC/SBOM/licences), optional `Semgrep CE` (LGPL-2.1 — static rules). *Note: Trivy and Semgrep CE are proposed optional adapters, not yet executed.*
- **Normative Standards:** OWASP ASVS 5.0.0 (application security requirements), OWASP AISVS 1.01 (AI security verification), OWASP Top 10 for LLM Applications 2026, OWASP Top 10 for Agentic Applications 2026, OWASP AI Agent & MCP Security Cheat Sheets.

---

## 4. Mandatory Minimum Security Acceptance Gates

### Per-Module Minimum Security Gate (Required to Pass Stage C/D)
1. **Auth & Scope Test:** Missing/wrong bearer token -> `401`; valid token lacking capability scope -> `403`.
2. **Default-Deny Egress Test:** Socket guard test proves zero outbound network calls during offline unit/demo suites; non-allowlisted host requests fail closed.
3. **Secret & Error Non-Leakage Test:** Gitleaks passes on full repo history; synthetic secret fixture is absent from logs, JSON responses, reports, and `500`/`422` error envelopes.
4. **Input / Path / Untrusted Fence Test:** Oversized body (`413`), unknown field (`400`), path traversal/symlink escape, and untrusted-content escaping tests pass.
5. **Supply-Chain & Licence Check:** `uv.lock` frozen, `pip-audit` clean, `.env`/data/weights in `.gitignore`, `docs/licence-assessment.md` complete.
6. **Module-Specific Mandatory Guards:** `M12` read-only snapshot test; `M14`/`M15` mock-only & synthetic-secret guard; `E07` single-use arg-bound approval & no-shell test.

### Central Platform Mandatory Integration Gate (Required to Pass Stage E)
1. **No Gateway Regression:** Existing `test_security.py`, `test_security_headers.py`, `test_kill_switch.py`, `test_device_tokens.py`, `test_egress.py` all pass after wiring the module adapter.
2. **Token & Vault Isolation:** Test verifies module process environment contains **only** its own scoped token and zero central `.env` secrets (`SKYLAR_ACCESS_TOKEN`, `OPENAI_API_KEY`, `SKYLAR_BACKUP_PASSPHRASE`), and module cannot open central `skylar.db`.
3. **Kill-Switch & Failure Isolation:** Stopping or hanging the integrated module returns clean degraded/unavailable status without crashing central `skylar`; engaging Kill Switch cancels active async module tasks.
4. **Audit & Export/Delete Parity:** Module invocations produce central audit rows (metadata only), and `GET /api/export` / `DELETE /api/data` cover registered module state where applicable.
