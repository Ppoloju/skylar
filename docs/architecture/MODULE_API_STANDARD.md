# Module API standard

Status: **frozen common contract**, version 1.0.0 (19 December 2026). The normative schemas, fixtures and test kit are in [`contracts/modules/v1/`](../../contracts/modules/v1/CONTRACT.md). HTTP is the default interoperability boundary. A module can also offer a CLI, but the HTTP contract is what SKYLAR integrates.

## 1. Design rules

- Each module listens on `127.0.0.1` on its own port by default.
- Each module owns its business logic. SKYLAR calls it; SKYLAR does not copy it.
- Long work is asynchronous. Do not hold an HTTP request open for minutes unless the capability is explicitly a stream.
- Auth is per module. The central platform never forwards the user's master token to a module.
- All responses use JSON, except audio/video bytes with an explicit `Content-Type`.
- OpenAPI 3.1 describes every HTTP module. `GET /openapi.json` is allowed on loopback in standalone mode; central deployment may expose schema through `/capabilities` instead.

## 2. Versioned base path

- All work endpoints are under `/v1`.
- Breaking changes use `/v2`.
- Additive fields are allowed within `/v1`.
- `GET /health` and `GET /capabilities` are unversioned service probes. `/capabilities` declares the supported contract major versions.

## 3. Required endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness and readiness summary |
| GET | `/capabilities` | Discovery, contract version, capabilities, limits, auth modes |
| POST | `/v1/execute` | Start or run one capability |
| GET | `/v1/status/{task_id}` | Status and result of an asynchronous task |
| POST | `/v1/tasks/{task_id}/cancel` | Request cancellation (required for long tasks) |

Optional endpoints: `GET /v1/tasks`, `GET /v1/capabilities/{name}`, module-specific read endpoints. Modules may expose domain routes under `/v1/capabilities/...`, provided `/v1/execute` can invoke the same capability.

## 4. Authentication and headers

### Request headers

| Header | Required | Meaning |
|---|---|---|
| `Authorization: Bearer <module-token>` | Yes, except loopback health in standalone mode if explicitly configured | Per-module credential issued by the platform registry |
| `X-Request-ID` | Recommended | Correlation ID; module echoes or creates one |
| `Idempotency-Key` | Required for side-effecting actions | Client-generated key for safe retry |
| `X-SKLYAR-Caller` | Recommended | Calling component name, for logs only; never trusted for auth |
| `X-SKLYAR-Trace-ID` | Optional | End-to-end trace correlation |

Rules:
- Use constant-time comparison for tokens.
- Do not log the `Authorization` header.
- Central platform tokens are stored as hashes and injected only into the adapter process environment.
- Module-to-module calls use separate scoped tokens, not the user's token.
- TLS is optional on loopback; if a module listens beyond loopback, TLS is required and remote binding is denied by default.

## 5. `GET /health`

Response 200 when the process can accept work; 503 when a required local dependency is unavailable.

```json
{
  "status": "ok",
  "service": "skylar-module-example",
  "version": "0.1.0",
  "contract": "1.0",
  "mode": "standalone",
  "degraded": false,
  "dependencies": [
    { "name": "ollama", "status": "optional_unavailable" }
  ],
  "time": "2026-12-16T10:00:00Z"
}
```

`status` is one of `ok`, `degraded`, `unavailable`. A liveness probe must not start heavy models.

## 6. `GET /capabilities`

```json
{
  "module": "skylar-module-example",
  "version": "0.1.0",
  "contract": { "major": 1, "minor": 0 },
  "description": "Short purpose",
  "standalone": true,
  "capabilities": [
    {
      "name": "analysis.run",
      "description": "Run one analysis",
      "input_schema": { "type": "object", "required": ["text"] },
      "output_schema": { "type": "object" },
      "execution": "async",
      "risk": "read",
      "permissions": ["example.analyse"],
      "timeout_s": 600,
      "idempotent": false
    }
  ],
  "auth": { "schemes": ["bearer"], "scoped_tokens": true },
  "resources": {
    "class": "lightweight_cpu",
    "cpu_cores": 2,
    "ram_mb": 512,
    "gpu": "none",
    "heavy": false,
    "estimated_seconds": 5
  },
  "limits": {
    "max_request_bytes": 1048576,
    "max_concurrent_tasks": 1,
    "max_queue": 4
  },
  "mcp": { "supported": false }
}
```

Rules:
- Capability names use `namespace.verb` with lowercase letters, digits and dots.
- `risk` uses the existing SKYLAR levels: `read`, `write`, `external`, `destructive`, plus `none` only for pure computation.
- `permissions` names the scopes the caller must hold.
- `resources.class` uses the labels in [MODULE_HARDWARE_FEASIBILITY.md](MODULE_HARDWARE_FEASIBILITY.md).
- `heavy` means the platform must apply the single-heavy-workload rule.
- Capability discovery never exposes secrets, local absolute paths or internal hostnames.

## 7. `POST /v1/execute`

Request:

```json
{
  "request_id": "req_...",
  "capability": "analysis.run",
  "input": { "text": "..." },
  "mode": "async",
  "timeout_s": 120,
  "idempotency_key": "client-generated-key",
  "caller": { "name": "skylar", "trace_id": "..." },
  "context": {
    "permissions": ["example.analyse"],
    "data_classification": "private",
    "origin": "typed"
  }
}
```

Validation rules:
- `mode` is `sync`, `async` or `stream`.
- `sync` is allowed only when the capability's worst-case runtime is 60 seconds or less.
- `async` returns `202` with a `task_id`.
- `stream` uses `text/event-stream` or chunked bytes with the declared media type.
- `context.permissions` is a request hint only. The module must validate it against its own token scope and policy.
- Unknown fields are rejected with 400 to avoid silent misuse.

Completed synchronous response, HTTP 200:

```json
{
  "request_id": "req_...",
  "status": "succeeded",
  "capability": "analysis.run",
  "output": {},
  "usage": { "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0, "elapsed_ms": 42 },
  "warnings": []
}
```

Accepted asynchronous response, HTTP 202:

```json
{
  "request_id": "req_...",
  "status": "accepted",
  "task_id": "tsk_...",
  "capability": "analysis.run",
  "status_url": "/v1/status/tsk_..."
}
```

A repeated side-effecting request with the same `Idempotency-Key` must return the original task/result for the idempotency window, or return `409 idempotency_conflict` when the body differs.

## 8. `GET /v1/status/{task_id}`

```json
{
  "task_id": "tsk_...",
  "capability": "analysis.run",
  "status": "running",
  "progress": { "percent": 40, "message": "indexing" },
  "created_at": "2026-12-16T10:00:00Z",
  "started_at": "2026-12-16T10:00:01Z",
  "finished_at": null,
  "output": null,
  "error": null,
  "usage": { "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0, "elapsed_ms": 1200 }
}
```

Status values: `queued`, `running`, `cancelling`, `cancelled`, `succeeded`, `failed`.

Terminal states are `cancelled`, `succeeded` and `failed`. A module retains task status for a configurable TTL, at least 1 hour by default. Large outputs are returned by reference or in bounded chunks, not as unbounded JSON blobs.

## 9. Cancellation

`POST /v1/tasks/{task_id}/cancel` returns 202 with `{ "task_id": "...", "status": "cancelling" }`. Cancellation is cooperative. The module must stop work at a safe boundary and must not leave a half-written persistent record. Cancelling an unknown task returns 404; cancelling a terminal task is idempotent and returns the terminal status.

## 10. Error format

Use the same envelope as the current SKYLAR API:

```json
{
  "error": {
    "code": "invalid_request",
    "message": "text must not be blank",
    "request_id": "req_...",
    "details": {}
  }
}
```

| HTTP | Code | Meaning |
|---|---|---|
| 400 | `invalid_request` | Bad schema or argument |
| 401 | `unauthorized` | Missing or invalid module token |
| 403 | `forbidden` | Token valid, permission denied |
| 404 | `not_found` | Unknown task, capability or resource |
| 409 | `conflict` / `idempotency_conflict` | State conflict |
| 413 | `too_large` | Body exceeds limit |
| 422 | `invalid_request` | Validation failed |
| 429 | `rate_limited` | Retry after header included |
| 500 | `internal_error` | Unexpected failure; no stack trace or path in body |
| 503 | `unavailable` | Dependency or module not ready |
| 504 | `timeout` | Synchronous capability exceeded timeout |

Error messages must not contain secrets, file contents or absolute local paths. Internal details go to the module log with the same `request_id`.

## 11. Timeouts and retries

- Every capability declares `timeout_s` in `/capabilities`.
- Central platform default synchronous timeout: up to 60 seconds (capability value). Default asynchronous timeout: capability value.
- Retries are allowed only for idempotent reads, or for side-effecting calls with an `Idempotency-Key`.
- Retry only on connection failure, 429 and 5xx. Do not retry 4xx validation or permission errors.
- Use bounded exponential backoff with jitter; default maximum 2 retries.
- A timed-out request does not prove the module stopped. The caller must query the task or cancel it when a `task_id` exists.
- A module must return `Retry-After` on 429 and 503 where known.

## 12. Async task handling

- `async` is the default for work over 60 seconds, model loading, training, scans and batch jobs.
- Each module declares `max_concurrent_tasks` and `max_queue`.
- A full queue returns 429 or 503 with `Retry-After`, not an unbounded wait.
- The central platform can cancel queued or running tasks.
- Task state is persisted locally by the module if the work must survive a restart. If it cannot survive restart, `/capabilities` must say `restart_safe: false`.

## 13. Logging and audit

- Each log line includes `request_id`, `task_id` when present, module name and version.
- Logs never include tokens, keys, raw private data or full document contents.
- Modules emit audit events for state changes and external calls through their own audit adapter.
- When integrated, access events go through the central audit sink. Modules keep a local bounded log.

## 14. Health, compatibility and MCP

- `/health` must answer in under 1 second and must not load a large model.
- `contract.major` is the compatibility gate. Central platform accepts a declared range such as `>=1.0 <2.0`.
- Unsupported major versions fail at registration, not during a user request.
- MCP is optional. Use it only for modules that expose tool-like capabilities to an MCP client. MCP must not replace the required health, auth, permission and audit controls.

## 15. Contract test kit

Each module repository includes contract tests for:
1. `/health` and `/capabilities` shape.
2. Auth success and failure.
3. Sync and async execution.
4. Status polling and terminal states.
5. Cancellation.
6. Error envelope.
7. Idempotency for side-effecting capabilities.
8. Unknown-field rejection.
9. No secret leakage in logs or responses.
