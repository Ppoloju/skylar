# Final security and privacy governance

**Status:** Consolidated Part 10 governance. No account, permission or setting was changed.

## 1. Core controls

Preserve:

- Least privilege.
- Default-deny access and egress.
- No direct cross-module database access.
- Secret isolation.
- Audit logging.
- Data minimisation.
- Secure input and output handling.
- Dependency and licence review.
- Vulnerability scanning.
- Contract testing.
- Regression testing.
- Rollback verification.
- Evidence-based release gates.

## 2. Data classification and boundaries

Use the Part 8 S0–S4 data classification. Central `skylar` owns the user token, central vault, platform audit log, registry and configuration. Modules own their domain data in their own stores.

No module may read another module's private database or central secrets.

## 3. Tool-specific restrictions

- Freebuff: no OS-level sandboxing assumed; treat external data as untrusted; use synthetic data.
- Devin and Copilot: cloud data-use and attribution defaults require verification before use.
- Antigravity: telemetry and data-improvement settings and sandbox limits require verification.
- Codespaces: network and egress behaviour require verification; it remains an environment.
- Jules: unavailable; no replacement.
- SentinelMind: mock-only, `allowed_hosts: []`, public or synthetic data, no vault or database access.
- DevPilot: read-only, no write, commit, merge, push, deploy, delete or approval authority.

## 4. Known security findings

Preserve:

- HSTS documented but absent from inspected backend security headers.
- Research-route documentation claim does not match inspected implementation.
- PostgreSQL parity remains unverified.
- Playwright E2E, frontend build, `tasks.py security`, Gitleaks and clean-check have verification gaps from Part 7.
- Live Ollama, SearXNG, voice and phone checks were not verified.
- `tasks.py check` failed at Ruff due to two pre-existing untracked evaluation scripts.
- Part 9 did not verify GitHub private submodule authentication or CI behaviour.
- A5 is absent.

Part 10 did not fix or re-run these. It recorded their current status.

## 5. Security conclusion

The security design is coherent and boundaries are preserved. Live tool settings, module security kit and several central checks remain unverified. A2/A7 remain open. Security is not implementation-ready.
