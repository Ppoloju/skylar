# Testing and verification strategy

**Status:** Proposed testing standard for all SKYLAR module repositories and the central platform.
**Source documents:** [`docs/architecture/STANDALONE_EXECUTION_STANDARD.md`](../../architecture/STANDALONE_EXECUTION_STANDARD.md) §9, [`docs/architecture/MODULE_API_STANDARD.md`](../../architecture/MODULE_API_STANDARD.md) §15, [`docs/architecture/ENGINEERING_STANDARDS.md`](../../architecture/ENGINEERING_STANDARDS.md) §5, [`docs/research/cybersecurity/README.md`](../../research/cybersecurity/README.md), [`idea/part-06-implementation-plan.md`](../../01-idea-and-vision/idea/part-06-implementation-plan.md) (existing central test baseline), [`docs/roadmap/part-04/SECURITY_AND_QUALITY_GATES.md`](../part-04/SECURITY_AND_QUALITY_GATES.md).
**Date:** 2026-12-16

---

## 1. Testing principles

1. **Offline by default.** The default test run needs no network, no paid API, no private data, no GPU and no large model download. Fake providers and synthetic fixtures are the norm.
2. **Honest reporting.** A skipped test is not a passed test; an unexecuted test is not verified. Evidence labels: `verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`.
3. **Contract-first.** Every HTTP module proves the common contract with the shared test kit.
4. **Layered.** Each layer has a distinct purpose; cheaper layers run more often.
5. **No arbitrary coverage targets.** Coverage percentages are set per module in its `docs/testing.md` only when justified by risk; the central backend already targets high coverage (Phase 3 gate: 95.91%) — modules adopt similar rigor where practical but are not held to a magic number without justification.

## 2. Test layers

| # | Layer | Purpose | Scope | Tools | Execution | Pass criteria | Evidence |
|---:|---|---|---|---|---|---|---|
| 1 | Unit tests | Domain logic correctness | `src/` internals, pure functions, ports with fakes | pytest | Every commit/CI | All pass offline | pytest output + exit code |
| 2 | Component tests | Module subsystems (registry, scheduler, parsers) | In-process components | pytest | CI | All pass offline | pytest output |
| 3 | API tests | Endpoint behaviour, schemas, errors | HTTP layer via TestClient/httpx | pytest + httpx | CI | Status codes, envelope, validation | pytest output |
| 4 | Contract tests | Common module contract | `/health`, `/capabilities`, execute, status, cancel, errors, idempotency, unknown-field rejection, no secret leakage | Shared contract kit (MODULE_API_STANDARD §15) | CI, mandatory | All 9+ kit items pass | Kit report + fixtures version |
| 5 | Integration tests | Module-local multi-component flows | Module internals + local stores | pytest | CI (offline); live variants labelled | All pass offline; live tests opt-in | pytest output; live runs labelled `live` |
| 6 | Regression tests | Behaviour preservation vs baseline | Golden fixtures, recorded outputs | pytest + fixture diffs | Per change/CI | No unintended diffs | Diff report |
| 7 | Security tests | Auth, egress deny, secrets, injection, path confinement | `tests/security/` | pytest + gitleaks + audit adapter | CI mandatory | All deny-paths verified | Test output + scan report |
| 8 | Performance/resource tests | Demo-mode resource bounds, latency sanity | Demo workloads | pytest + timing assertions | CI (bounded) or scheduled | Within declared `resources` envelope | Timing/memory log |
| 9 | Standalone clean-clone test | Prove independence | Fresh clone → install → demo → tests | shell script / CI job | Stage C gate | Full §9 checklist green | Stage C report |
| 10 | Central-platform compatibility tests | Adapter + registry + platform regression | Central `skylar` with module flag ON/OFF | central pytest + Vitest + Playwright | Stage E gate | Parity + isolation + no regression | Stage E report |

## 3. Layer rules

- **Layers 1–7** run in default CI offline. **Layer 8** runs bounded (demo-size workloads only; heavy perf runs are scheduled/opt-in).
- **Layer 9** is the Stage C gate — run on a clean clone, not the dev machine.
- **Layer 10** is the Stage E gate — run in the central repo, not the module repo.
- Live/external tests (real Ollama model, live fetch, real mic) are marked `live`/`hardware`, excluded from default CI, and reported separately — never counted in the offline pass.
- GPU tests, if any, are optional jobs on free GPU (Kaggle etc.) with public/synthetic data only.

## 4. Fixtures and synthetic data

- `tests/fixtures/` holds synthetic documents, fake provider responses, recorded API exchanges.
- No private user data, no real credentials, no production logs in fixtures.
- Model-backed tests use tiny/fake models or recorded outputs; real-model evals are benchmark runs documented in `idea/benchmarks/` methodology, not unit tests.

## 5. Verification evidence standard

Every verification claim records: command(s) run, exit code, environment (OS/tool versions), what was and was not executed, and the evidence label. Templates live in `docs/roadmap/part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md` (Stage C report) — reuse them.

## 6. Central platform baseline (existing)

The existing `backend/` gate is `uv run python scripts/tasks.py check` = `ruff check` + `ruff format --check` + `mypy` + `pytest` (see `CONTRIBUTING.md`), plus Vitest (frontend) and Playwright (E2E) per Part 4 baseline counts. Module repos adopt the equivalent four-command gate. **Current known state:** `tasks.py check` fails on untracked `scripts/eval_memory.py`/`model_compare.py` lint errors (Roadmap A item A1/Q1 — open, not fixed in Part 5).

## 7. Failure handling

- Flaky tests: quarantine with an issue + expiry; a quarantined test is reported as such, not passed.
- Environment-dependent failures: reproduce on clean clone before claiming a code bug.
- Contract drift: fail the PR; update schemas + kit + fixtures together, never one-sided.
- Security test failure: blocks merge unconditionally.
