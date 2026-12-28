# Security and quality gates

**Status:** Proposed measurable gates for module and central-platform releases, extending Part 4's `SECURITY_AND_QUALITY_GATES.md` (21 controls) into an operational checklist.
**Source documents:** [`docs/roadmap/part-04/SECURITY_AND_QUALITY_GATES.md`](../part-04/SECURITY_AND_QUALITY_GATES.md), [`docs/architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md`](../../architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md), [`docs/architecture/MODULE_SECURITY_STANDARD.md`](../../architecture/MODULE_SECURITY_STANDARD.md), [`docs/research/cybersecurity/README.md`](../../research/cybersecurity/README.md), [`idea/part-09-appendices-a-f.md`](../../01-idea-and-vision/idea/part-09-appendices-a-f.md) Appendix F.
**Date:** 2026-12-16

---

## 1. Gate model

Three gate levels, each must pass with evidence before the next:

- **G-CODE** — every PR (layers 1–7 tests, lint/typecheck, secret scan).
- **G-STANDALONE** — Stage C + Stage D before integration (module level).
- **G-INTEGRATION** — Stage E before a module is `integrated`; release gate before tagging.

## 2. G-CODE — per-pull-request gate (all repos)

| # | Check | Pass criterion | Tooling |
|---:|---|---|---|
| 1 | Format + lint | `ruff format --check` + `ruff check` (or stack equivalent) clean | ruff |
| 2 | Type check | `mypy` clean on package + public API | mypy |
| 3 | Unit/component/API tests | All pass offline | pytest |
| 4 | Contract tests | Common kit green (HTTP modules) | contract kit |
| 5 | Security tests | Auth-deny, egress-deny, redaction, injection, confinement pass | pytest + gitleaks |
| 6 | Secret scan | Zero findings | gitleaks (mandatory; Semgrep/Trivy optional per Q6) |
| 7 | Dependency audit | No unmitigated high/critical advisories | stack audit adapter |
| 8 | Licence check | New deps licence-compatible; notices preserved | licence-assessment doc |
| 9 | Ignore-file check | `.env`, `data/`, models, voices, `*.db` git-ignored | CI check |
| 10 | Docs status | `status.md`/README distinguishes implemented vs planned | review |

Any failure blocks merge. Optional/live jobs are labelled and excluded from the default pass.

## 3. G-STANDALONE — module gate (Stage C+D)

Stage C (standalone verification): full `STANDALONE_EXECUTION_STANDARD.md` §9 checklist + Stage C report.

Stage D (security & quality) — all required:

| # | Control | Evidence |
|---:|---|---|
| 1 | Threat model documented for data flow | `docs/security.md` |
| 2 | Auth tests: missing/wrong/expired/insufficient scope denied | test output |
| 3 | Egress deny-by-default verified | test output |
| 4 | Secret scan + dependency audit clean | scan report |
| 5 | Error/log leakage check (no secrets, paths, stack traces) | review + test |
| 6 | Untrusted-input/injection tests pass | test output |
| 7 | Side-effect approvals verified where relevant | test output |
| 8 | Licence assessment current | `docs/licence-assessment.md` |
| 9 | SentinelMind mock-only + `allowed_hosts: []` (M14 only) | config + test |
| 10 | DevPilot read-only guardrails (M12 only) | review + test |

## 4. G-INTEGRATION — central gate (Stage E + release)

Stage E evidence (per `INTEGRATION_AND_RELEASE_STANDARD.md` §5): contract parity, failure isolation (module down → clean 503), auth scoping, cancellation propagation, audit sink wiring, resource scheduling (`heavy` single-slot), and **full central regression** with flag ON and OFF.

Release gate adds: version bump + tag, changelog, licence assessment, contract fixture version, rollback path documented, registry pin recorded.

## 5. Central SKYLAR platform gates (existing + proposed)

Existing baseline (must stay green): `cd backend && uv run python scripts/tasks.py check` (ruff + format + mypy + pytest), frontend Vitest, Playwright E2E, `tasks.py security` where present. **Known open:** `tasks.py check` currently fails on untracked eval scripts (A1/Q1 — Roadmap A, pending).

Proposed platform-level gates as modules integrate:

- Registry loads only modules passing contract-version check.
- Kill switch still halts all runs and blocks new work with modules enabled.
- Security headers / auth / approval gates unchanged by module presence.
- Single-heavy-workload scheduler enforced.
- Backup/restore parity maintained (E10 extraction deferred to Wave 3).

## 6. Quality metrics (measurable, no arbitrary coverage)

| Metric | Rule |
|---|---|
| Contract conformance | 100% of kit items pass — non-negotiable |
| Security deny-paths | 100% of defined deny tests pass — non-negotiable |
| Regression | Zero new failures vs baseline suite counts |
| Evidence honesty | 0 claims labelled `verified` without executed evidence |
| Demo runtime | Within declared `resources.estimated_seconds` envelope on baseline laptop |
| Module independence | Clean-clone Stage C passes — non-negotiable |

Coverage percentages are set per module with written justification; no blanket number is imposed.

## 7. Baseline resource constraints (all gates)

- Hardware: i3-7100U (2c/4t), 16 GB RAM, Intel HD 620, no CUDA, Windows 11 — `setup/environment.md`.
- CPU-first; one heavy workload at a time; heavy tests opt-in/scheduled.
- ₹0/month: gates must run on local + free CI (GitHub Actions) + optional Codespaces/Kaggle; no paid service mandatory.
- Free-tier quotas are best-effort, never assumed permanent.

## 8. Gate failure handling

- Any security-gate failure blocks merge/release unconditionally.
- Flaky tests quarantined with issue + expiry; reported as quarantined.
- Contract drift fails the PR; fix schemas+fixtures+kit together.
- A gate that cannot run (e.g. hardware test on wrong machine) is reported `unverified`/`partially_verified`, never `verified`.
