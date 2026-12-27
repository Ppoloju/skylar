# Integration and release engineering standard

**Status:** Engineering standard for integrating a completed module into central `skylar` and for releasing module versions. Updated 2026-12-27: first partial integrations exist (M12, E03); central scope checks, one consistent module configuration path and E03 audit wiring are implemented; the generic integration layer is still being built.
**Source documents:** [`FINAL_INTEGRATION_STRATEGY.md`](FINAL_INTEGRATION_STRATEGY.md) (integration stages), [`MODULE_REGISTRY_ARCHITECTURE.md`](MODULE_REGISTRY_ARCHITECTURE.md) (registry, routing, health, scheduling), [`MODULE_VERSIONING_AND_RELEASE_POLICY.md`](MODULE_VERSIONING_AND_RELEASE_POLICY.md) (semver, compatibility, deprecation), [`STANDALONE_EXECUTION_STANDARD.md`](STANDALONE_EXECUTION_STANDARD.md) (Stage C gate), [`docs/roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md`](../roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md), [`docs/roadmap/part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md`](../roadmap/part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md) (PR/release procedure), [`docs/roadmap/part-04/SECURITY_AND_QUALITY_GATES.md`](../roadmap/part-04/SECURITY_AND_QUALITY_GATES.md).
**Decision dependency:** D5/D6/D8 and the wave order were resolved on 18 December 2026; contract v1.0.0 was frozen on 19 December 2026. Stage E integration still requires Stage C+D evidence and recorded approval for each module.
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

For each integrated module the central `skylar` repository gains the components below. The status notes show what exists on 2026-12-27 (paths differ from the original plan):

1. **Registry entry** in `config/modules.yaml`: loader and validation exist in `backend/api/skylar_api/modules/registry.py`; only `config/modules.yaml.example` exists (no live file yet).
2. **Adapter**: M12 adapter in `backend/api/skylar_api/adapters/devpilot.py`; E03 adapter in `backend/api/skylar_api/adapters/llm.py`. Both are thin HTTP clients with auth, errors, cancellation and SSE handling; a generic adapter layer is not built.
3. **Scoped token**: hashed central store (`modules/tokens.py`), protected runtime token file and rotation/revocation/audit API exist. Module stores accept scoped tokens locally. When an enabled registry record exists in `config/modules.yaml`, `modules/authorization.py` checks the required capability scope at the gateway and returns `403 forbidden` plus a denied audit event when it is missing; a module without a registry record keeps the legacy feature-flag path and has no central scope list yet.
4. **Feature flag**: `USE_MODULE_M12` and `USE_MODULE_LLM` are validated by `Settings` and listed in `.env.example` with their URLs, legacy bootstrap tokens and token/data directories. Both default off and also require `SKYLAR_NETWORK_ALLOWED=1`.
5. **Audit wiring**: M12 routes write central audit events; E03 health and stream routes now write matching `module.llm.health` and `module.llm.stream` events without tokens or prompt text. A generic module audit sink is not built.
6. **Health/scheduling**: explicit health routes exist for M12 and E03; periodic health polling, the `heavy` single-slot scheduler, queue limits and on-demand start/stop are not built.

## 4. Runtime integration requirements

- **Discovery:** registry validates `/capabilities` at registration; unsupported contract major fails at registration, not mid-request.
- **Auth:** scoped per-module bearer token; central never forwards user master token.
- **Health:** periodic `/health` probe (<1 s budget); unhealthy module → 503 to callers, other modules unaffected.
- **Timeouts/retries:** per-capability `timeout_s`; retries only idempotent/`Idempotency-Key` calls, bounded backoff+jitter, max 2 default.
- **Cancellation:** `/v1/tasks/{id}/cancel` forwarded; Stop contract preserved end-to-end.
- **Circuit breaker:** adapter opens after consecutive failures; half-open probe; state visible in registry.
- **Failure isolation:** module crash/timeout produces clean error; central keeps running; feature flag disables module without deploy.
- **Idempotency:** side-effecting calls carry `Idempotency-Key`; adapter never silently retries non-idempotent work.
- **Provenance/untrusted:** contract v1.0.0 defines provenance fields; modules mark untrusted output and the central fence renderer handles untrusted text. Adapter-by-adapter provenance preservation is not yet uniform.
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
