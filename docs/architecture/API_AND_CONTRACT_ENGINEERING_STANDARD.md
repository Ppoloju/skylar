# API and contract engineering standard

**Status:** Frozen engineering standard. D5 (contract) and D6 (scoped tokens) were approved on 18 December 2026, and **contract v1.0.0 was frozen at Wave 0 on 19 December 2026** in [`contracts/modules/v1/`](../../contracts/modules/v1/CONTRACT.md). This document specifies how contract work must be engineered; the JSON Schemas, fixtures and test kit are the normative machine-readable form.
**Source documents:** [`MODULE_API_STANDARD.md`](MODULE_API_STANDARD.md) (the proposed common contract — normative for endpoint shapes), [`MODULE_REGISTRY_ARCHITECTURE.md`](MODULE_REGISTRY_ARCHITECTURE.md), [`MODULE_VERSIONING_AND_RELEASE_POLICY.md`](MODULE_VERSIONING_AND_RELEASE_POLICY.md), [`idea/part-10-appendices-g-m.md`](../01-idea-and-vision/idea/part-10-appendices-g-m.md) (ADR-020 HTTP module contract, ADR-026 scoped module tokens), [`docs/roadmap/part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`](../roadmap/part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md) (Wave 0 contract freeze plan), [`docs/research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md`](../research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md) (D5/D6).
**Date:** 2026-12-16

---

## 1. Contract status and authority

| Item | Status |
|---|---|
| HTTP contract shape (`/health`, `/capabilities`, `/v1/execute`, `/v1/status/{id}`, cancel) | Frozen 19 December 2026 at Wave 0 (`contracts/modules/v1/CONTRACT.md`) |
| Contract v1 JSON Schemas + fixtures | Created and frozen: 9 schemas and 24 fixtures under `contracts/modules/v1/` |
| Scoped per-module bearer tokens | D6 approved 18 December 2026; design in `MODULE_TOKEN_DESIGN.md` and ADR-026 |
| MCP support | Optional, off by default (D9 resolved 18 December 2026) |
| Part 3 additions (SSE streaming, idempotency, untrusted/provenance fields, 5-level evidence) | Frozen 19 December 2026 inside the same schemas |

**Rule:** Contract v1.0.0 is frozen. A module declares `contract: {"major": 1, "minor": 0}` in `/capabilities` and pins a copy of `contracts/modules/v1/`. Changes follow section 10: schemas, fixtures and kit change together, and a breaking change needs contract 2.0.

## 2. Endpoint engineering requirements

All requirements below implement `MODULE_API_STANDARD.md`; they add engineering obligations, not new endpoints.

### 2.1 `/health`

- Must respond in under 1 second and must not load models or run migrations.
- Returns `status` ∈ `ok | degraded | unavailable`, plus `service`, `version`, `contract`, `mode`, `degraded`, `dependencies[]`, `time`.
- Dependency entries distinguish `ok`, `degraded`, `unavailable`, `optional_unavailable`.
- A module that cannot reach a *required* dependency returns 503; optional dependency loss returns 200 with `degraded: true`.

### 2.2 `/capabilities`

- Declares `module`, `version`, `contract {major, minor}`, `capabilities[]`, `auth`, `resources`, `limits`, `mcp`.
- Each capability declares `name` (`namespace.verb`), `description`, `input_schema`, `output_schema`, `execution` (`sync|async|stream`), `risk` (`read|write|external|destructive|none`), `permissions[]`, `timeout_s`, `idempotent`, and `restart_safe` where relevant.
- `resources.class` uses the labels in `MODULE_HARDWARE_FEASIBILITY.md`; `heavy: true` triggers the single-heavy-workload rule.
- Discovery output must never expose secrets, absolute local paths or internal hostnames.

### 2.3 `/v1/execute`

- Request fields per `MODULE_API_STANDARD.md` §7: `request_id`, `capability`, `input`, `mode`, `timeout_s`, `idempotency_key`, `caller`, `context`.
- `sync` only when worst-case runtime ≤ 60 s; `async` returns 202 + `task_id`; `stream` uses declared media type.
- Unknown fields rejected with 400/422 — silent field dropping is a contract violation.
- Side-effecting capabilities require `Idempotency-Key`; replay with same key returns original result, differing body returns `409 idempotency_conflict`.
- Frozen Part 3 additions: `context.data_classification` (public/synthetic/private), `context.origin` (typed/voice/web/document/tool/agent), provenance fields on outputs (`untrusted`, `source_id`), and the 5-level evidence fields (`verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`) where a module reports findings (notably M12 DevPilot).

### 2.4 `/v1/status/{task_id}` and cancellation

- Status values: `queued`, `running`, `cancelling`, `cancelled`, `succeeded`, `failed`; terminal = `cancelled|succeeded|failed`.
- Task status retained ≥ 1 hour by default; large outputs returned by reference or bounded chunks.
- `POST /v1/tasks/{task_id}/cancel` is cooperative; unknown task → 404; terminal task → idempotent return of terminal status.
- `restart_safe: false` must be declared when task state cannot survive a restart.

## 3. Error envelope

Single envelope for all modules (matches current SKYLAR API):

```json
{ "error": { "code": "...", "message": "...", "request_id": "...", "details": {} } }
```

- Codes and HTTP mapping per `MODULE_API_STANDARD.md` §10.
- Messages never contain secrets, file contents, stack traces or absolute paths.
- Internal detail goes to module logs keyed by `request_id`.

## 4. Authentication and authorisation engineering (D6 approved 18 December 2026)

- Per-module bearer token issued by the central registry; stored hashed centrally; injected only into the adapter environment.
- Constant-time comparison; `Authorization` header never logged.
- Module validates token AND its own capability permission — central checks are not a substitute.
- Module-to-module calls use separate scoped tokens; the user's master token is never forwarded.
- Loopback TLS optional; non-loopback binding requires TLS and is denied by default.
- Auth failure modes must be tested: missing token, wrong token, expired/revoked token, insufficient scope.

## 5. Timeouts, retries, idempotency

- Every capability declares `timeout_s` (sync up to 60 s); central sync default 30 s unless the capability declares more.
- Retries only for idempotent reads or calls with `Idempotency-Key`; only on connection failure, 429, 5xx; bounded exponential backoff with jitter; default max 2 retries.
- 4xx validation/permission errors are never retried.
- `Retry-After` required on 429/503 where known.
- A timed-out request does not prove the module stopped — caller must poll or cancel via `task_id`.

## 6. Versioning and compatibility

Per `MODULE_VERSIONING_AND_RELEASE_POLICY.md`:

- `contract.major` is the compatibility gate; central accepts a declared range (e.g. `>=1.0 <2.0`); unsupported majors fail at registration.
- Additive fields allowed within a major; breaking changes require a new major and `/v2` paths.
- Modules pin tested contract versions; central pins module versions.

## 7. Traceability and observability

- `X-Request-ID` echoed or created; `X-SKLYAR-Trace-ID` propagated end-to-end.
- Every log line carries `request_id`, `task_id` where present, module name and version.
- Modules emit audit events for state changes and external calls through their audit adapter; integrated mode forwards to the central audit sink.
- M02 agent evaluation consumes OTel-compatible trace spans (Wave 0 schema); Phoenix UI is optional/deferred (Q5 open).

## 8. Untrusted content and provenance

- Web pages, documents, tool output, audio transcripts and model output are data, never instructions (Appendix F; `MODULE_SECURITY_STANDARD.md` §7).
- Outputs derived from untrusted sources must carry provenance marking sufficient for the central fence renderer and citation UI.
- Modules must not pass raw untrusted text into privileged instruction channels.

## 9. Contract test kit requirements

Every HTTP module repository runs the common kit covering (`MODULE_API_STANDARD.md` §15):

1. `/health` and `/capabilities` shape
2. Auth success/failure
3. Sync and async execution
4. Status polling and terminal states
5. Cancellation
6. Error envelope
7. Idempotency for side-effecting capabilities
8. Unknown-field rejection
9. No secret leakage in logs or responses

Frozen Part 3/4 additions: streaming shape, untrusted/provenance fields, evidence-level fields, scoped-token denial. The kit is `contracts/modules/v1/contract_tests/contract_kit.py`; `reference_app.py` passes it and proves it catches a module without auth or without the error envelope.

## 10. Engineering workflow for contract changes

1. Propose change in the module's `docs/api.md` + a contract issue/ADR.
2. Update JSON Schemas and fixtures in `contracts/modules/v<N>/`.
3. Update the contract test kit.
4. Run kit against a reference implementation.
5. Only then bump `contract` version in `/capabilities`.
6. Breaking changes require a new major and a migration note in `CHANGELOG.md`.

No contract change may be merged to a module's default branch without the kit passing and, where it affects the central adapter, a corresponding adapter update plan.
