# Security and quality readiness audit

**Status:** Part 7 security/quality assessment. **No security control, test or configuration was changed.** Implementation remains unauthorised.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Inputs:** [`SECURITY_AND_QUALITY_GATES.md`](../part-04/SECURITY_AND_QUALITY_GATES.md), [`SECURITY_AND_QUALITY_GATES.md`](../part-05/SECURITY_AND_QUALITY_GATES.md), [`TESTING_AND_VERIFICATION_STRATEGY.md`](../part-05/TESTING_AND_VERIFICATION_STRATEGY.md), [`SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md`](../../architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md), [`MODULE_SECURITY_STANDARD.md`](../../architecture/MODULE_SECURITY_STANDARD.md), [`DEVPILOT_REQUIREMENTS.md`](../../research/devpilot/DEVPILOT_REQUIREMENTS.md), [`modules/sentinelmind/README.md`](../../../modules/sentinelmind/README.md), live code and tests.

---

## 1. Existing SKYLAR security controls — independently rechecked

| Control area | Current code/evidence | Part 7 verification | Status |
|---|---|---|---|
| Security headers | `backend/api/skylar_api/headers.py:40-53` defines six headers: CSP, `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options`, `Cross-Origin-Opener-Policy`, `Permissions-Policy`; `SecurityHeaders` applies them to every response (`headers.py:55-73`). No HSTS. | Code inspected; `test_security_headers.py` passed in focused run | `verified` (headers), gap recorded |
| Authentication & local-only default | Central auth and device-flow modules exist; tests in focused run passed (`test_security.py`, `test_device_tokens.py`) | Focused test run (139 tests) passed; Part 1 code map reviewed | `partially_verified` |
| Kill switch & stop | `test_kill_switch.py` and `test_stop.py` exist | Focused run passed | `verified` (tests) |
| Workspace/path confinement | `workspace.py` and security tests exist | Full/focused tests passed; code not re-read line-by-line in Part 7 | `partially_verified` |
| Egress / SSRF / research guards | `packages/research`; `test_egress.py`, `test_research.py`, `test_fetch.py`, `test_research_cache.py`, `test_research_saved.py` | Focused run passed | `verified` (library guards; not wired to API/UI) |
| TLS configuration | `test_tls.py` passed; TLS via Uvicorn settings; no HSTS logic found | Focused test passed; `headers.py` inspected | `partially_verified` |
| Untrusted text / taint / approvals / limits / backup | Part 1 verified code map records `untrusted.py`, `permissions.py`, `limits.py`, `backup.py`; full backend suite covers them | Full backend suite passed (exit 0, one skip) | `partially_verified` (tests, not line-by-line audit) |
| Secret redaction | Redaction code exists in core logging/config per Part 1; `ANTHROPIC_API_KEY` is loaded but unused | Full suite passed; key usage checked | `partially_verified` |

**Tests executed in Part 7:**

- `cd backend && uv run pytest -q`: exit 0; 726 tests collected; one skip visible (Windows symlink test).
- Focused security/research/TLS/stop run: exit 0; 139 tests passed.
- `cd backend && uv run mypy`: exit 0, 63 source files.
- `cd frontend && npm test`: exit 0; 12 files, 51 tests; 88.53 s.
- `cd backend && uv run python scripts/tasks.py check`: **exit 1** at Ruff (`6` errors, `2` unformatted files).

**Not executed in Part 7:** `tasks.py security`, `gitleaks.sh`, Playwright E2E, frontend build, `clean_check.py`, PostgreSQL parity, live Ollama/SearXNG/voice/real-phone checks. These remain `unverified` in Part 7 and must not be reported as passed.

---

## 2. HSTS discrepancy (P6-03 / A2 / Q14) — verified current issue

**Finding:** `idea/part-06-implementation-plan.md:395` claims six security headers including `Strict-Transport-Security`. The live `headers.py:40-53` sends six headers but **omits HSTS**. `test_security_headers.py` passes because it does not assert HSTS. `ANTHROPIC_API_KEY` exists in `.env.example` and `core/config.py` but no provider uses it.

| Question | Answer |
|---|---|
| What is inconsistent? | Security documentation and Phase 11.5 completion claim vs actual response headers; unused key configuration suggests an absent provider. |
| Affected capability | Central security-header accuracy; TLS/remote/phone exposure; E09 security extraction; Phase 12 gate sign-off. |
| Does the gap remain? | **Yes.** Verified 2026-12-17. |
| Risk | Low on plain loopback HTTP (browsers ignore HSTS over HTTP); material for HTTPS/remote exposure and for trust in security evidence. A false doc claim is a quality defect. |
| Is it a blocker for all development? | **No.** It blocks E09 extraction, remote exposure and Phase 12 Gate 12, not offline M12/E03/E08 design. |
| Safest remediation | Choose A2/Q14: (a) emit `Strict-Transport-Security` **only** when TLS cert/key are configured, test HTTP absence and TLS presence; or (b) correct Phase 11.5/Appendix F wording to state HSTS is omitted on loopback HTTP. Document `ANTHROPIC_API_KEY` as reserved/unused or remove it when allowed. |
| Required approval | User decision on Q14/A2; any code edit requires separate authorisation. |
| Acceptance criteria | `test_security_headers.py` asserts the chosen behaviour; Phase 11.5/Appendix F wording matches runtime 1:1; full `tasks.py check` remains green after edits; no regression on plain loopback. |

Part 7 did not change `headers.py`, tests or documentation of the implementation claim.

---

## 3. Research-route mismatch (P6-04 / A3 / Q13) — summary

The user-facing mismatch remains: `README.md:11,33` states web research works, but `backend/api/skylar_api/main.py:61` imports only `PageFetcher`; no `/api/research` route, Research UI or `ResearchPipeline` use exists in `backend/api` or `frontend/src` (grep exit 1). `packages/research` and its tests exist and pass. Full analysis is in [`PART_07_FINAL_REPORT.md`](../../archive/reports/part-07/PART_07_FINAL_REPORT.md) §21. It is **HIGH** for product honesty and E11 integration, not a blocker for unrelated modules. Part 7 did not fix it.

---

## 4. SentinelMind isolation — preserved, spec-only

**Current state:** `modules/sentinelmind/README.md` states **"State: specified, not built"** and requires build order **S1 to S6 after Phase 12**. `module.yaml` (inspected previously) declares `mode: mock_only`, `allowed_hosts: []`, heavy Java/Python model, ports `8710/8711`; there is no runnable code.

| Requirement | Part 7 status | Evidence / required proof |
|---|---|---|
| SentinelMind stays inside M14 as proposed | Preserved; D3 pending | Module profile; D3; no separate repo |
| Mock-only operation until gates pass | Enforced in manifest/spec; no runtime | `modules/sentinelmind/README.md`; `module.yaml`; no code |
| `allowed_hosts: []` | Declared empty | Manifest; must remain empty in config tests before any runtime |
| Public or synthetic data only | Stated rule | Spec; must be tested with synthetic fixtures; no private user data |
| No direct core vault/database access | Stated rule; own data folder | Spec; test must prove it cannot open central `skylar.db` or vault |
| No runtime before required phase | Preserved | D3, M14 base completion, Q12, A7 Phase 12 Gate, stages S1–S6 |
| No relaxation of isolation | No change | Any relaxation requires explicit user approval and new threat review |

**Readiness verdict:** M14 base is `CONDITIONALLY_READY` for isolated planning after shared approvals; the SentinelMind subproject is **`BLOCKED`**.

---

## 5. DevPilot read-only boundaries — preserved, not implemented

**Current state:** M12 DevPilot is a proposed read-only subsystem inside M12 (`DEVPILOT_REQUIREMENTS.md`; D4 pending). No DevPilot code exists. The five evidence levels are `verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`; evidence cannot be upgraded without proof.

| Requirement | Status | Required verification before M12 Stage C/D |
|---|---|---|
| Read-only default | Specified; unimplemented | Test proves no repository modification and no Git write command called |
| No uncontrolled source editing | Specified | No write/edit/commit/merge/push/deploy methods in default profile |
| No arbitrary repository script execution | Specified | Static analysis does not execute repo scripts, hooks, installs or notebooks |
| No direct secret/vault access | Specified | Synthetic secret fixture redacted from logs/JSON/Markdown; no vault access; skip secret-like files |
| Offline by default | Specified | Bundled sample scanned with network disabled and no GPU |
| Bounded / safe parsing | Specified | Path traversal, symlink escape, oversized file fail safely |
| Evidence integrity | Specified | Stale test-pass report marked not verified; deleted/skipped tests flagged; deterministic static results |
| Standalone proof | Specified | Clean clone `uv sync` + tests + `/health`, `/capabilities`, one capability |

**12 acceptance criteria** are explicitly defined in `DEVPILOT_REQUIREMENTS.md` §5 and are testable. DevPilot remains **not implemented** and M12 remains **BLOCKED** on D4 plus shared gates.

---

## 6. 21 cross-platform security and privacy controls — testability audit

Types: **A** automated test/tool; **P** process/review gate; **H** hybrid. "Central evidence" means current monolith evidence; "Module evidence" means per-module Stage D evidence, which does not exist yet.

| # | Control | Concrete verification | Type | Central evidence | Module evidence | Readiness |
|---:|---|---|---|---|---|---|
| 1 | Authentication | Missing/wrong token -> 401; `/capabilities` also protected | A | Existing auth tests pass | None | `PARTIAL` |
| 2 | Per-module scoped tokens | Wrong scope -> 403; minimal declared scopes; separate module-to-module token | A | Not built; D6 pending | None | `BLOCKED` (D6) |
| 3 | Token hashing at rest | Stored SHA-256 hash, plain token only in protected runtime env, absent from YAML/Git | A | Device-token hash pattern exists; module tokens absent | None | `BLOCKED` (D6) |
| 4 | Token rotation/revocation | Rotation invalidates old token (401); revocation immediate; notification/restart test | A | Not built | None | `BLOCKED` (D6) |
| 5 | Least privilege | Unknown tool/field fails closed; `context.permissions` re-verified against token scopes | A/H | Central permissions tests exist | None | `PARTIAL` |
| 6 | Default-deny network egress | Socket guard: zero outbound calls in offline tests; disallowed host fails; redirect hop checks; private/metadata IP blocked | A | Research egress/fetch tests pass | None | `PARTIAL` |
| 7 | Loopback-first | Binds `127.0.0.1`; `0.0.0.0` refused without ADR-011 allowlist + TLS | A/P | Server local-only; TLS tests pass | None | `PARTIAL` |
| 8 | Path & symlink safety | Resolve real paths; reject `..`, UNC, drive-relative, 8.3, symlink escape, sensitive patterns | A | Security/workspace tests pass | None | `PARTIAL` |
| 9 | Secret redaction | Synthetic secret absent from logs, JSON, reports and 4xx/5xx bodies; no paths/traces in HTTP errors | A/H | Redaction tests/full suite pass | None | `PARTIAL` |
| 10 | Untrusted input handling | `untrusted: true` / `QuotedText` preserved across HTTP; untrusted content escaped | A | Untrusted/research tests pass | None | `PARTIAL` |
| 11 | Prompt injection | `UntrustedText` delimiters retained; `RunTaint` lethal-trio blocks outbound tools | A/H | Taint/security suite passes | None | `PARTIAL` |
| 12 | Approval workflows | External/destructive denied by default; approval bound to actor + args digest; single-use; 300 s TTL; voice write confirmation | A | Permission/stop tests pass | None | `PARTIAL` |
| 13 | Audit logs | Append-only `audit_events` with outcome/call metadata, no secrets/private payloads | A/P | Central audit exists | Central sink wiring absent | `PARTIAL` |
| 14 | Module isolation | Separate OS process; crash/timeout/circuit breaker does not crash `skylar` | A | No modules; kill-switch tests pass | None | `BLOCKED` (no modules) |
| 15 | Data ownership | Isolated `${SKYLAR_HOME}/modules/<id>`; no cross-module DB joins; export/delete covers adapters | A/P | Central export/delete exist | Module hooks absent | `PARTIAL` |
| 16 | Dependency & licence review | `docs/licence-assessment.md` current before Stage D; no AGPL/SSPL/ELv2/GPL contamination in MIT core; Piper subprocess | P + licence review | Central licence docs exist; not re-audited in Part 7 | None | `PARTIAL` (process) |
| 17 | Supply-chain security | Frozen locks; SHA-pinned Actions; `pip-audit` + `npm audit --omit=dev`; checksum downloads; no import-time downloads | A + P | Tools/config exist; **not executed in Part 7** | None | `UNVERIFIED` for Part 7 |
| 18 | Reproducible builds | `clean_check.py` or fresh clone + `uv sync --frozen` in CI and Stage C | A | Not executed in Part 7 | None | `UNVERIFIED` for Part 7 |
| 19 | Backup & recovery | AES-256-GCM central backups; module local backup/retention/delete hooks; PostgreSQL parity | A | SQLite path covered by suite; PostgreSQL path untested (A8) | None | `PARTIAL` |
| 20 | Failure isolation | Bounded connect/read/total timeouts; max 2 retries on idempotent calls; KillSwitch propagates `/cancel` | A | Kill-switch/stop tests pass | None | `PARTIAL` (module path untested) |
| 21 | Security regression tests | Offline pytest security tests mandatory per module: auth, egress, path, untrusted, redaction, envelope + M15 mock suite | A | Central suite green | None | `BLOCKED` for Stage D until module suites exist |

**Conclusion:** controls are written as testable gates. Several (licence review, approval governance, threat model, data ownership sign-off, supply-chain review) are **process/hybrid**, not fully automated. Module gates are not yet executable because modules/contracts/tokens do not exist.

---

## 7. Ten testing layers — readiness audit

| # | Layer | Strategy exists? | Acceptance criteria defined? | Tooling available? | Synthetic fixtures / fake providers specified? | Practical on hardware? | Evidence required | Current Part 7 status |
|---:|---|---|---|---|---|---|---|---|
| 1 | Unit tests | Yes (Part 5) | Yes per module | pytest / Vitest / uv / npm | Yes, module-level CPU/fake fixtures | Yes | Test logs, coverage rationale | Central passes; module tests absent |
| 2 | Component tests | Yes | Yes | pytest / Vitest | Fake provider, SQLite, synthetic media | Yes | Component test log | Module tests absent |
| 3 | API tests | Yes | Yes (status codes, envelope, auth) | FastAPI TestClient/httpx | Fake providers, no live network | Yes | Request/response + error tests | Module API tests absent |
| 4 | Contract tests | Yes | Yes (9-item kit checklist) | **Kit not built**; schemas/fixtures absent | Not yet built | Yes | Contract kit report | **BLOCKED** (P7-B02) |
| 5 | Integration tests | Yes | Stage E checklist (parity, 503, auth, cancel, audit, scheduler, ON/OFF) | Central suite exists; no adapters | Module stubs absent | Yes | Stage E regression report | **BLOCKED** (no modules) |
| 6 | Regression tests | Yes | Zero new failures vs baseline | pytest / Vitest / Playwright | Existing baseline suite | Backend/frontend yes; Playwright not run in Part 7 | Baseline counts + logs | Backend/frontend verified; Playwright unverified |
| 7 | Security tests | Yes | Deny-path tests + scanners | pytest; Gitleaks/pip-audit available; Semgrep/Trivy optional Q6 | Synthetic secrets, untrusted inputs | Yes | Scans + test logs | Central focused pass; scans not run in Part 7; module tests absent |
| 8 | Performance & resource tests | Yes | Per-module `resources.estimated_seconds` envelope | Timing scripts/manual | Synthetic data; one heavy at a time | CPU/fake yes; heavy gated | Measured envelope on laptop | No module evidence; benchmark evidence thin (`agent_reported`) |
| 9 | Standalone clean-clone tests | Yes (Stage C) | Yes (12 checks + report) | `uv`, `clean_check`-style; Codespaces optional | No template/repo yet | Yes; Codespaces ~60 h/mo | Stage C report | **BLOCKED** (no repo/template) |
| 10 | Central-platform compatibility tests | Yes | Stage E checklist | Central suite; no registry/adapters | No adapter/stub yet | Yes | Stage E report with flag ON/OFF | **BLOCKED** (no central module platform) |

---

## 8. Licence and supply-chain findings

- **Permitted/conditional:** Gitleaks (MIT) mandatory in CI; Semgrep CE (LGPL-2.1) and Trivy (Apache-2.0) are optional adapters pending Q6 and licence review; Piper must stay a separate subprocess (GPL boundary, ADR-013); Lessac voice model is restricted and must not be bundled in MIT code.
- **Not adopted:** AGPL/SSPL/ELv2/GPL contamination in MIT core; Zphisher GPL-3.0 is study-only, no code reuse; SentinelMind research references remain research-only until reviewed.
- **Unknown/pending:** Optional local model weights for M08/M10/M15/M16/SentinelMind and scanner choices need per-module licence/size/checksum records before Stage D. A full licence audit and scanner run were **not executed in Part 7**.
- **HSTS/API key config:** `ANTHROPIC_API_KEY` is unused; no provider integration exists. Do not advertise it.

## 9. Security and quality verdict

**Verdict:** `CONDITIONALLY_READY` for planning; **`NOT_READY` for module implementation/integration security sign-off.**

1. Existing local SKYLAR controls are real and tested; the full backend suite and focused security/research/TLS/stop tests pass.
2. HSTS documentation is false; `ANTHROPIC_API_KEY` is unused; research README claim is false; these are unresolved Roadmap A issues.
3. Contract security tests, scoped tokens, registry, adapters, module Stage D tests and clean-clone module checks do not exist yet.
4. SentinelMind remains spec-only with mock-only/empty-allowlist/no-vault boundaries intact; no runtime start is allowed.
5. DevPilot remains read-only by specification and unimplemented; D4 is pending.
6. No Critical security defect was found in the existing local code; the material gaps are unresolved gates and missing module evidence, not a discovered breach or unsafe active feature.
