# Final API contract and integration plan

**Status:** Contract v1 remains draft. No schema, fixture, adapter, registry or contract kit was created in Part 10.

## 1. Contract v1 status

The proposed contract v1 includes:

- `GET /health`
- `GET /capabilities`
- `POST /v1/execute`
- `GET /v1/status/{task_id}`
- Task cancellation

Long-running work is asynchronous. The error envelope, idempotency rules, streaming events, provenance fields, token scopes, retry rules and rate-limit headers remain proposed additions from Part 3.

Contract v1 is not frozen. It lacks JSON Schemas, fixtures, a contract-test kit, concrete authentication and rotation rules, compatibility rules and an approved owner.

Until D5/D6 approval, any implementation must label the contract as `1.0-draft`.

## 2. Integration model

Central `skylar` integrates approved modules through explicit adapters and registry entries. Modules never call the registry control plane. Central integration requires:

- Frozen contract version.
- Module Stage C clean-clone report.
- Stage D security and licence evidence.
- Scoped module token.
- Feature flag.
- Registry entry.
- Pinned module commit.
- Central integration tests.
- Rollback verification.

## 3. Wave 0

Wave 0 is the foundation stage. It must produce:

- Contract v1 JSON Schemas.
- Fixtures.
- Contract-test kit.
- Repository and CI templates.
- Stage C report template.
- Registry and scoped-token design.
- Data and port conventions.
- E09 policy and audit interface ownership.

Wave 0 is blocked by D5, D6, D7, D9, D10 and the A1 baseline gate.

## 4. Central platform increments

The central platform evolves in three increments:

- C1: module registry, client, scoped token, failure handling, feature flags.
- C2: lifecycle manager, resource scheduler, module status UI, export/delete across modules.
- C3: multi-module routing, dual-major contract support, advanced scheduling.

These increments are proposed. They require D5/D6/D8 approval and Wave 0 evidence.

## 5. Async and cancellation

Long-running module tasks must support status polling, cancellation and clean timeout behaviour. Kill-switch behaviour must cancel active tasks without crashing the central platform.

## 6. Contract readiness conclusion

The contract architecture is well specified but not ready for implementation. It remains a draft with no frozen schemas or test kit.
