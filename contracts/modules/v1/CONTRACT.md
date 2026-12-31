# SKYLAR module HTTP contract v1

**Status: frozen.** Version `1.0.0`, frozen 19 December 2026 at Wave 0 (decision D5 of 18 December 2026).
This folder is the normative copy of the contract. A module repository pins a copy of it and runs the
shared contract kit against itself. The prose standard in
[`docs/architecture/MODULE_API_STANDARD.md`](../../../docs/architecture/MODULE_API_STANDARD.md) explains
each endpoint; the JSON Schemas and fixtures here are what a test validates.

## 1. What is frozen

| Item | File | Notes |
|---|---|---|
| Error envelope | `schemas/error.schema.json` | `{"error": {code, message, request_id, details}}` |
| `GET /health` | `schemas/health.schema.json` | 200 when ready, 503 when a required dependency is down |
| `GET /capabilities` | `schemas/capabilities.schema.json` | module, version, `contract {major, minor}`, capabilities, auth, resources, limits, mcp |
| `POST /v1/execute` request | `schemas/execute_request.schema.json` | unknown fields rejected |
| `POST /v1/execute` response | `schemas/execute_response.schema.json` | 200 synchronous `succeeded` or 202 accepted with `task_id` |
| `GET /v1/status/{task_id}` | `schemas/task_status.schema.json` | states `queued`, `running`, `cancelling`, `cancelled`, `succeeded`, `failed` |
| `POST /v1/tasks/{task_id}/cancel` | `schemas/cancel_response.schema.json` | 202 `cancelling`; terminal task returns its terminal status |
| Streaming events | `schemas/stream_event.schema.json` | `started`, `delta`, `done`, `error`, `stopped` |
| Provenance block | `schemas/provenance.schema.json` | `untrusted`, `source_id`, `evidence_level` (five levels) |
| Egress policy | `egress_policy.md` | default allow-list is empty |

## 2. Rules carried into the freeze

1. Every request and response body matches its schema. Unknown fields in a request are rejected
   with `400` or `422` and code `invalid_request`. Silent field dropping is a contract violation.
2. `Authorization: Bearer <module-token>` is required on `/capabilities`, `/v1/execute`, `/v1/status`
   and `/v1/tasks/.../cancel` in both standalone and integrated mode. Only loopback `/health` may be
   open. Compare tokens in constant time and never log them.
3. `X-Request-ID` is echoed when sent, or created. Every error body carries the same `request_id`.
4. `sync` is allowed only when the capability declares `timeout_s <= 60` (raised from 30 on
   31 December 2026 to let `llm.complete` use the 3B local model). `async` answers `202` with
   a `task_id` and `status_url`. `stream` uses `text/event-stream` with the frozen event shapes.
5. `Idempotency-Key` is required for `write`, `external` and `destructive` capabilities. The same
   key and the same body return the original task or result for the idempotency window (24 h
   default, at least 1 h when a module declares its own window). The same key with a different body
   returns `409 idempotency_conflict`.
6. Task status is kept for at least one hour (`ttl_s >= 3600`). Cancelling an unknown task is `404`.
   Cancelling a terminal task is idempotent and returns its terminal status. A module that cannot
   survive a restart declares `restart_safe: false` on the capability.
7. Errors never carry secrets, file contents, stack traces or absolute paths. The codes and their
   HTTP status mapping are exactly those in `schemas/error.schema.json` and the standard:
   `400 invalid_request`, `401 unauthorized`, `403 forbidden`, `404 not_found`,
   `409 conflict` / `idempotency_conflict`, `413 too_large`, `422 invalid_request`,
   `429 rate_limited` with `Retry-After`, `500 internal_error`, `503 unavailable` with
   `Retry-After` where known, `504 timeout`.
8. `context.data_classification` is `public`, `synthetic` or `private`; `context.origin` is
   `typed`, `voice`, `web`, `document`, `tool` or `agent`. `context.permissions` is a hint only: a
   module checks its own token scope and policy.
9. An output derived from untrusted text carries `provenance.untrusted: true`. Findings that report
   evidence carry one of the five `evidence_level` values.
10. Capability names are `namespace.verb` in lowercase letters and digits; permissions are dotted
    lowercase names; resource classes use the six labels in
    `docs/architecture/MODULE_HARDWARE_FEASIBILITY.md`.

## 3. Compatibility

- `POST /v1/execute` defaults to `async` for any capability whose worst-case runtime is over 60 s.
- Additive optional fields inside `1.x` need a minor version bump of this folder (`1.1.0`).
- Removing or renaming a required field, tightening a constraint, or raising a risk or permission is
  a breaking change: it needs contract `2.0` under `/v2`.
- Central `skylar` accepts `>=1.0 <2.0` and rejects any other major at registration.
- Change workflow: update a schema and its fixtures together, update the contract kit, run the kit
  against the reference module and at least one real module, then bump the contract version.

## 4. Proving a module against the kit

`contract_tests/` is the shared pytest kit. A module copies this whole `v1/` folder into its own
`contracts/modules/v1/`, writes one profile describing its token and its capabilities, and calls
`run_contract_suite`. `contract_tests/README.md` shows the three lines a module test needs.
`contract_tests/reference_app.py` is the reference implementation that passes the kit; the central
test `backend/tests/test_module_contract_v1.py` runs the kit against it and proves that the kit
fails a module that leaves out auth or breaks the error envelope. The kit itself is inside the
central check: `tasks.py check` runs ruff, ruff format and mypy strict over
`contracts/modules/v1/contract_tests` beside the backend sources.

## 5. Freeze record

- Frozen by: repository owner's instruction of 19 December 2026 to complete the pre-module list.
- Evidence: `cd backend && uv run python scripts/tasks.py check` passed with the contract tests
  (schemas valid, every fixture validated, reference passes the kit, broken modules fail).
- Not yet done: no real module repository exists and no real module has run the kit. Wave 1A starts
  with E03; its Stage C report must include a kit pass.
