# Integration and release engineering standard

**Status:** Proposed engineering standard for integrating a completed module into central `skylar` and for releasing module versions.
**Source documents:** [`FINAL_INTEGRATION_STRATEGY.md`](FINAL_INTEGRATION_STRATEGY.md) (integration stages), [`MODULE_REGISTRY_ARCHITECTURE.md`](MODULE_REGISTRY_ARCHITECTURE.md) (registry, routing, health, scheduling), [`MODULE_VERSIONING_AND_RELEASE_POLICY.md`](MODULE_VERSIONING_AND_RELEASE_POLICY.md) (semver, compatibility, deprecation), [`STANDALONE_EXECUTION_STANDARD.md`](STANDALONE_EXECUTION_STANDARD.md) (Stage C gate), [`docs/roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md`](../roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md), [`docs/roadmap/part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md`](../roadmap/part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md) (PR/release procedure), [`docs/roadmap/part-04/SECURITY_AND_QUALITY_GATES.md`](../roadmap/part-04/SECURITY_AND_QUALITY_GATES.md).
**Decision dependency:** D5/D6 pending (contract freeze, token model); D8 pending (wave order). Stage E integration may not begin until Stage C+D evidence exists and approvals are recorded.
**Date:** 2026-12-16

---

## 1. Integration model

Central orchestration stays distinct from module-internal logic. The central platform owns: UI, user auth, gateway policy enforcement, module registry, scheduler, platform audit sink, vault, and per-module adapters. Modules own their business logic and data. Integration is a thin adapter + registry entry + config — never a code merge.

## 2. Integration prerequisites (gates)

A module enters integration only when all are true:

| Gate | Evidence required |
|---|---|
| Stage C — Standalone | Clean-clone install, offline tests + contract kit pass, CPU demo works, Stage C report emitted (`STANDALONE_EXECUTION_STANDARD.md` §9–10) |
| Stage D — Security/quality | Threat model, auth/egress/secret/injection tests, licence assessment, independent verification (`SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md` §11) |
| Approval | D1–D10 items affecting this module approved; wave gate passed (`docs/roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md`) |
| Contract | Module declares supported contract major within the accepted range; schemas validated |

## 3. Central integration components

For each integrated module the central `skylar` repository gains (proposed Wave 0/Stage E layout — not yet created):

1. **Registry entry** in `config/modules.yaml`: module id, repository, pinned version, base URL, contract range, resource class, capabilities, permissions, feature flag name, timeout/retry policy.
2. **Adapter** in `backend/packages/adapters/`: thin HTTP client implementing the module contract — auth injection, request/response mapping, error envelope translation, trace propagation, idempotency-key handling, cancellation forwarding.
3. **Scoped token**: issued per module, stored hashed, injected into the adapter process environment only.
4. **Feature flag**: per-module enable/disable; default off until Stage E verification passes.
5. **Audit wiring**: module audit events flow to the central audit sink.
6. **Health/scheduling**: registry polls `/health`; scheduler enforces `heavy` single-slot rule, `max_concurrent_tasks`, queue limits.

## 4. Runtime integration requirements

- **Discovery:** registry validates `/capabilities` at registration; unsupported contract major fails at registration, not mid-request.
- **Auth:** scoped per-module bearer token; central never forwards user master token.
- **Health:** periodic `/health` probe (<1 s budget); unhealthy module → 503 to callers, other modules unaffected.
- **Timeouts/retries:** per-capability `timeout_s`; retries only idempotent/`Idempotency-Key` calls, bounded backoff+jitter, max 2 default.
- **Cancellation:** `/v1/tasks/{id}/cancel` forwarded; Stop contract preserved end-to-end.
- **Circuit breaker:** adapter opens after consecutive failures; half-open probe; state visible in registry.
- **Failure isolation:** module crash/timeout produces clean error; central keeps running; feature flag disables module without deploy.
- **Idempotency:** side-effecting calls carry `Idempotency-Key`; adapter never silently retries non-idempotent work.
- **Provenance/untrusted:** adapter preserves provenance and untrusted marking into the central fence renderer (pending D5 fields).
- **Data ownership:** adapter moves only the minimum data per call; no cross-module DB joins (`MODULE_DATA_OWNERSHIP.md`).

## 5. Integration test requirements (Stage E)

Minimum evidence before a module is marked `integrated`:

1. Contract kit passes against the module standalone.
2. Central parity test: same capability through adapter returns equivalent results.
3. Failure-isolation test: stop the module → central returns clean 503, no crash, flag disables cleanly.
4. Auth test: missing/wrong scoped token denied; user token never reaches module.
5. Cancellation test: Stop propagates; terminal states correct.
6. Regression: full existing central suites pass with the flag ON (backend pytest, Vitest, Playwright per current counts in Part 4 baseline) and OFF.
7. Audit test: module events appear in central audit sink.
8. Resource test: `heavy` modules respect single-heavy-slot scheduling.

## 6. Versioning, release and rollback

Per `MODULE_VERSIONING_AND_RELEASE_POLICY.md`:

- Semantic versioning `MAJOR.MINOR.PATCH` per module; `VERSION` file is the source; tag `vX.Y.Z`.
- Contract compatibility: central accepts declared major range; breaking contract change = new major.
- Release checklist: changelog entry, licence assessment current, contract kit green, Stage C/D evidence linked, security gates passed.
- Central pins a tested module version; upgrades are deliberate pin bumps with regression run.
- **Rollback:** repin previous module version in registry config; feature flag off is the fastest rollback; legacy monorepo code (for E01–E11 extractions) is removed only after separate sign-off and a stability soak.
- Deprecation: announced in `CHANGELOG.md` + module `docs/versioning.md`, minimum notice per policy, migration guide provided.

## 7. PR and release workflow

The normative procedure (branch naming, commit style, PR template, required evidence, review rules) is in `docs/roadmap/part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md`. Engineering-level requirements:

- One logical change per commit/PR; small commits.
- No AI/attribution trailers (`CONTRIBUTING.md`).
- PR must state: scope, contract impact, test evidence with commands + exit codes, security/licence impact, rollback note.
- A skipped/unexecuted test is never reported as passed; evidence labels apply.
- Independent review required; the implementer does not self-approve integration.

## 8. What integration must never do

- Copy module source into the central repo (adapters only).
- Let a module read central vault/DB/secrets or another module's store.
- Weaken gateway policy, audit, kill switch or approval gates.
- Make the central platform depend on a module being up (graceful degradation required).
- Claim a module is integrated before Stage E evidence exists.
