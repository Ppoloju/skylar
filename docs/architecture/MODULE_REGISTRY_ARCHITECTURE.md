# Module registry architecture

Status: **partly implemented** (updated 2026-12-27). `skylar_api/modules/registry.py` loads and validates `config/modules.yaml`, `skylar_api/modules/runtime.py` starts enabled records with a `start` block at app startup and stops them on shutdown, and `modules/authorization.py` checks required `auth.scopes` at the gateway for enabled registry records used by the M12/E03 adapter routes. The on-demand resource scheduler, health polling, capability routing and registry API remain proposed. This document defines the target central orchestration layer.

## 1. Registry responsibilities

The central registry is a control plane inside `skylar`. It owns:

- Module records, pinned versions and contract compatibility.
- Independent module credentials (hashed at rest).
- Capability discovery from `/capabilities`.
- Health polling and degraded-state tracking.
- Permission policy and call allow-lists.
- Request routing to one module capability.
- Task orchestration across modules, including async status/cancel.
- On-demand process start/stop where modules run as local child processes.
- Resource-aware scheduling and the single-heavy-workload rule.
- Error isolation, timeouts, circuit breaking and audit events.
- Configuration management and user-facing capability status.

Modules own all domain logic and local data. The registry does not inspect or copy module source code.

## 2. Proposed registry record

Stored in the central repository as configuration (for example `config/modules.yaml`) and loaded into memory at startup.

```yaml
version: 1
modules:
  - id: example
    repo: skylar-module-example
    version: "0.3.0"
    contract: ">=1.0 <2.0"
    enabled: false
    transport: http
    base_url: "http://127.0.0.1:8801"
    start:
      command: ["uv", "run", "skylar-module-example"]
      working_dir: "${SKYLAR_HOME}/modules/example"
      on_demand: true
      idle_stop_s: 600
      heavy: false
      env_file: "${SKYLAR_HOME}/modules/example/.env"
    auth:
      token_env: "SKYLAR_MODULE_EXAMPLE_TOKEN"
      token_hash: ""
      scopes: ["example.read", "example.analyse"]
    permissions:
      egress:
        allowed_hosts: []
      data:
        send: ["user_request_text"]
        receive: []
    limits:
      timeout_s: 120
      max_retries: 1
      max_concurrent_tasks: 1
```

Rules:
- `contract` is checked against `/capabilities` before a module becomes callable.
- `token_hash` is stored, not the plain token. The adapter receives the plain token from protected runtime configuration.
- `allowed_hosts: []` means no outbound network. Each host must be added explicitly.
- Module configuration paths stay under `SKYLAR_HOME/modules/<id>` in local deployments.
- No module record stores the user's master token.

## 3. Discovery and registration

1. Operator or installer adds a registry entry and installs the module.
2. Platform starts the module on loopback or connects to its loopback port.
3. Platform calls `GET /health` and `GET /capabilities`.
4. Platform validates service name, contract major/minor, capability schemas, required fields and auth mode.
5. Platform checks resource class and heavy flag against local policy.
6. Platform registers the capability list and starts periodic health checks.
7. If validation fails, the module stays `rejected`; it does not block the rest of SKYLAR.

No LAN-wide port scanning, no auto-discovery from the network and no untrusted remote module registration by default.

## 4. Request flow

```text
User request
  -> central auth and rate limit
  -> policy check in E09/central
  -> registry selects capability + module version
  -> resource scheduler (start module if on demand; queue heavy work if needed)
  -> module adapter adds scoped token, request id, idempotency key
  -> module executes capability
  -> adapter checks response/error contract
  -> central audit event
  -> response or async task handle returned to UI
```

For async tasks, the platform stores `task_id -> module_id, capability, caller, created_at` and polls or proxies status. The user can cancel through the platform; the platform calls the module cancel endpoint.

## 5. Resource-aware scheduling

Based on the Part 1 hardware baseline (i3-7100U, 16 GB RAM, no CUDA, Windows 11):

- Each module declares `resources.class`, `ram_mb`, `gpu`, `heavy` and estimated duration.
- The scheduler starts modules on demand and stops idle lightweight modules after a configurable timeout.
- Only one **heavy** workload runs at a time.
- Large model use follows the existing Ollama rule: one loaded model at a time on this laptop.
- If a resource is unavailable, the request returns `busy` or queues only up to a bounded limit, with status visible to the user.
- Modules that need GPU training default to a CPU demo mode; cloud GPU runs are explicit, opt-in jobs with public/synthetic data only.
- Separate processes isolate memory and crashes.

## 6. Failure isolation

- Every adapter has connect, read and total timeouts.
- Health failure marks a module `degraded` or `unavailable`; it does not crash the platform.
- Repeated failures open a circuit for a short cool-down.
- A failed optional module returns an optional-capability error to the user; core chat and data access keep working.
- A malformed response or contract mismatch is rejected and audited.
- A module crash is logged and, if it is a local managed process, restarted only with a bounded retry policy.
- One module must never stop another module from starting or serving.

## 7. Health monitoring

- `/health` poll every 30 seconds for running modules; back off on failure.
- Health checks are cheap and do not load models.
- Registry records last check, status, version, latency and last error.
- Readiness for user traffic requires `status=ok` or an explicitly accepted `degraded` capability.
- The platform exposes a module-status view to the UI and an audit event on state changes.

## 8. Authentication and permission enforcement

- Central platform authenticates the user once.
- Each module call gets a module-specific token scoped to the capability and caller.
- Permission scopes are checked twice: central policy before routing and module policy inside the module.
- The module never receives the user's master token, device token or vault key.
- Module-to-module calls need an explicit registry route and separate token; modules cannot call arbitrary SKYLAR routes.
- Permission denial returns `403 forbidden` and records an audit event.
- Side-effecting/external/destructive calls go through the existing approval model. A module cannot self-approve.
- **Implemented (27 December 2026):** the M12/E03 adapter routes call `authorize_module_scope` before a module request. An enabled registry record must list the required capability scope in `auth.scopes`; missing scopes or a disabled record return `403 forbidden` and write a `module.<id>.authorization` denied audit event. Modules without a registry record stay on the legacy feature-flag path until they are registered. No generic capability router exists yet.

## 9. Audit and data contracts

The registry writes audit events for: registration, health transition, capability invocation, approval, cancellation, failure, egress attempt and result size/usage summary. It records identifiers and metadata, not full private payloads.

Data sharing is explicit in the module record:
- `data.send`: named data classes the platform may send.
- `data.receive`: named data classes the module may return.
- A module never connects to the central database or vault directly.
- If a module needs platform data, the platform fetches it and passes it through the contract, or the owning module serves it through its own API.

## 10. What stays in the central platform versus modules

| Central platform | Module |
|---|---|
| User auth, device tokens, approvals UI | Domain-specific policy checks |
| Registry, discovery, health polling | `/health`, `/capabilities` |
| Cross-module orchestration and scheduling | Internal task execution and cancellation |
| Global permission gate and audit sink | Local audit hooks and result reporting |
| Resource limits and process isolation | Declared resource needs and local modes |
| Configuration and module token issuance | Own `.env` and local config |
| UI composition | Domain API and optional demo interface |

## 11. Existing extension points found in Part 1

The current code has useful seeds but no full registry:

- `modules/sentinelmind/module.yaml` exists as a mock manifest for one module; it is not read by the running API.
- `backend/packages/*` are workspace packages with clear package boundaries, imported directly, not over HTTP.
- `app.state` in `create_app` holds services and tools; this is a composition-root pattern.
- `ToolRegistry` and `AgentRegistry` validate declared tools/agents, but they are not a module registry.
- `Settings.from_env()` is centralized; module config loading must be added.

## 12. Central changes needed later

These changes are not part of Part 2:

1. Add `config/modules.yaml` and a registry loader.
2. Add an HTTP module adapter with contract validation, auth, timeouts and idempotency.
3. Add module token generation/storage and per-call scopes.
4. Add registry health monitor and status endpoint/view.
5. Add async task tracking/proxy and cancel behavior.
6. Add resource scheduler and on-demand process manager.
7. Add policy checks and audit events around module calls.
8. Add UI for module status and capability availability.
9. Add integration tests with at least two modules.
10. Keep existing routes working while adapters are introduced gradually.
