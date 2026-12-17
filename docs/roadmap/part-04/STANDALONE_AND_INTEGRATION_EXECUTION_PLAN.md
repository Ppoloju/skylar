# Standalone and Integration Execution Plan

**Status:** Proposed execution and contract-compatibility model (Part 4).  
**Core Goal:** Any module can be developed, tested, and verified in its own independent repository without `skylar`, and later integrated into central `skylar` **without modifying the completed module's internal source code**.

---

## 1. The Standalone-First Model

Every module repository (`skylar-module-<name>`) must prove independent operability before integration:

1. **Zero Central Imports or Paths:** Forbidden to import `skylar_api`, `core`, `llm`, `memory`, `tools`, `voice`, `research`, `skylar_agents`, `presence`, or any sibling module repo, or read `${SKYLAR_HOME}`, `backend/.env`, or `backend/data/skylar.db`.
2. **Fake Providers & Local Fixtures by Default:**
   - Every capability runs offline on CPU using deterministic fake adapters (e.g., `FakeLLMProvider`, `HashingEmbedder`, `FakeSTT/TTS`, synthetic Git repos, synthetic SBOMs/traces/clips) stored in `tests/fixtures/`.
   - Live models (Ollama, faster-whisper, ONNX), external networks (SearXNG, hosted APIs), and optional backends (PostgreSQL, Neo4j) are disabled by default and enabled only via explicit `.env` configuration.
3. **Module-Scoped Configuration:**
   - Uses module-prefixed environment variables (e.g., `MODULE_LLM_PORT`, `MODULE_LLM_DATA_DIR`, `MODULE_LLM_TOKEN_HASH`, `MODULE_LLM_MODE=standalone|integrated`).
   - `.env.example` contains variable names and safe local defaults only — never secrets.
4. **Missing Optional Dependencies:**
   - Heavy extras (`torch`, `onnxruntime`, `opencv-python`, `shap`, `semgrep`) sit in optional dependency groups (`[project.optional-dependencies]`).
   - Missing optional tools or unavailable optional services must degrade gracefully (reported in `GET /health` `"dependencies": [{"name": "...", "status": "optional_unavailable"}]`) or return a structured `503 unavailable` / `unverified` result — never an import crash.
5. **Independent Test Execution:**
   - `uv sync --frozen` followed by `uv run pytest` runs unit, security/redaction, and pinned contract tests completely offline with sockets guarded against accidental outbound calls.
6. **Lifecycle (Start & Graceful Shutdown):**
   - Single documented start command (e.g., `uv run skylar-module-<name>`), binding `127.0.0.1:<port>` by default.
   - Graceful `SIGTERM`/`SIGINT` handling: stops accepting new tasks, signals cooperative cancellation to running async workers, releases model/worker handles (e.g., Piper subprocess), flushes SQLite/JSONL state, and exits `0`.
7. **Health vs Readiness Exposure:**
   - `GET /health` responds in `< 1s` without loading heavy models, reporting `status` (`ok | degraded | unavailable`), `version`, `contract`, `mode`, and dependency statuses.
   - Readiness for work is reflected by `status == "ok"` (or explicit accepted `degraded` capabilities) and `503` when a mandatory local store/worker is broken.
8. **Uniform Error Reporting:**
   - Every 4xx/5xx error returns the exact SKYLAR JSON envelope (`{"error": {"code", "message", "request_id", "details"}}`) with zero stack traces, zero absolute filesystem paths, and zero secret values.
9. **Lightweight CPU Demo:**
   - `scripts/demo.*` + `docs/standalone-demo.md` execute a fast, reproducible CPU demonstration (seconds to < 2 minutes on i3-7100U) showing `/health`, `/capabilities`, `/v1/execute`, async polling, and clean output.
10. **Clean-Clone Verification (Stage C):**
    - Clone repo into a fresh temporary folder -> `uv sync --frozen` -> copy `.env.example` to `.env` -> start -> probe `/health`, `/capabilities`, execute sync & async+cancel capability -> run full offline `pytest` + lint/typecheck/secret scan -> stop cleanly -> record Stage C Verification Report.

---

## 2. The Central Integration Model (Without Touching Module Internals)

### How Central `skylar` Integrates a Completed Module

1. **Discovery & Registration:** Central `skylar` reads `config/modules.yaml` (static explicit registry — **no** LAN broadcast or unverified auto-discovery).
2. **Process & Port Connection:** For local on-demand modules, central `skylar`'s process manager spawns the module command on `127.0.0.1:<assigned_port>` with its scoped token injected via environment (never written to module source/Git).
3. **Handshake & Compatibility Gate:** Central `skylar` calls `GET /health` and `GET /capabilities`, verifying:
   - `contract.major` matches the pinned range in `config/modules.yaml` (e.g., `>=1.0 <2.0`);
   - declared `module` name and `version` match policy;
   - declared `resources.class` and `heavy` flag comply with host scheduling rules.
   - Mismatches mark the module `rejected` at registration — never mid-user-request.
4. **Capability Invocation:** Central `skylar` translates a central domain call (or UI action) inside a **central adapter** into `POST /v1/execute` with:
   - `Authorization: Bearer <module-scoped-token>`
   - `X-Request-ID`, `X-SKYLAR-Trace-ID`, `X-SKYLAR-Caller: skylar`
   - `Idempotency-Key` (mandatory for `write`/`external`/`destructive` capabilities)
   - `context.data_classification`, `context.origin`, `context.permissions` (hint only; module re-validates against its token scopes).
5. **Streaming, Async Long-Running Tasks & Cancellation:**
   - `mode: "sync"` permitted only if declared `timeout_s <= 30`.
   - `mode: "stream"` (required for `E01`/`E03`/`E06`) uses SSE with Part 3's frozen event schema (`started`, `delta`, `done`, `error`, `stopped`) and preserves `stopped` partial-save semantics (`test_stop.py`).
   - `mode: "async"` returns `202 Accepted` + `task_id`; central `skylar` records `(central_run_id -> module_id, module_task_id)` and polls `GET /v1/status/{task_id}` (within TTL ≥ 1h) or cancels via `POST /v1/tasks/{task_id}/cancel` (including when central Kill Switch is engaged).
6. **Retries & Idempotency:**
   - Retries (bounded exponential backoff + jitter, max 2) occur **only** on connect failures, `429`, or `5xx` for idempotent `read` calls or calls carrying an `Idempotency-Key`.
   - Side-effecting retries with the same `Idempotency-Key` and payload return the original task/result; mismatched payload returns `409 idempotency_conflict`. Never retry `400`/`401`/`403`/`422`.
7. **Auth, Permissions & Approvals:**
   - User master/device tokens stay in zone 1 (central gateway). Central policy (`E09`) validates user permission & lethal-trio taint before routing; the module validates its own scoped bearer token; side-effecting/external/destructive tool calls still route through `E07`/central human `ApprovalDesk` (modules never self-approve).
8. **Timeouts, Resource Limits & Failure Isolation:**
   - Central adapter enforces connect, read, and total timeouts plus a circuit breaker.
   - If a module is `unavailable`, `429 busy`, or crashes, central `skylar` isolates the failure to that capability, logs an audit event, and keeps core chat/memory/data functional.
9. **Disable & Rollback:**
   - Setting `enabled: false` (or toggling the feature flag) disables a module without touching its repo. Upgrading updates the pinned `version` in `config/modules.yaml`; rolling back reverts the pin commit.

### Assessment of Part 2 HTTP Contract + Part 3 Additions

- **Verdict:** Part 2's 5-endpoint HTTP v1 contract (`/health`, `/capabilities`, `/v1/execute`, `/v1/status/{task_id}`, `/v1/tasks/{task_id}/cancel`) is **sound and sufficient as the spine**, provided **all Part 3 additions** are frozen in Wave 0:
  1. Explicit SSE streaming event schema (`started | delta | done | error | stopped`) for `E01`/`E03`/`E06`.
  2. Untrusted-content & provenance fields (`untrusted: true`, `source_id`, `evidence_level`) so `UntrustedText` boundaries are never stripped across HTTP hops.
  3. Data classification (`public | synthetic | private`) and `origin` (`typed | voice`) enforcement fields.
  4. `Idempotency-Key` conflict rules (`409 idempotency_conflict`) and `task_id` TTL retention (`>= 3600s`).
  5. Mandatory scoped bearer auth even on `127.0.0.1` in `integrated` mode.
  6. Shared `X-SKYLAR-Trace-ID` header across central, `E02`, and `M02`.
  7. Machine-readable JSON Schemas + offline contract-test kit.

---

## 3. Five-Layer Separation & Compatibility Policy

To guarantee that integrating a module never forces edits to its internal business logic, responsibilities are strictly partitioned into five layers:

| Layer | Where it lives | Changes during central integration? | Owner |
|---|---|---|---|
| **1. Module-owned internal logic** | `skylar-module-<name>/src/.../services/` | **NEVER** modified merely for SKYLAR wiring | Module repository |
| **2. Module-owned public contract** | `skylar-module-<name>/src/.../api/` + pinned `contracts/modules/v1/` | Stable across `1.x`; additive minor fields only | Module repo (pinned to central schema) |
| **3. Central-platform adapter** | `skylar/backend/api/skylar_api/adapters/<module>.py` | **Yes** — written/updated here to translate SKYLAR domain DTOs <-> Module Contract v1 | Central `skylar` repo |
| **4. Central registry & policy enforcement** | `skylar/config/modules.yaml` + central gateway/scheduler/E09 | **Yes** — pins version, token hash, egress allow-list, resource class, feature flag | Central `skylar` repo |
| **5. Integration & regression tests** | `skylar/backend/tests/integration/` (and contract tests in module repo) | **Yes** — central tests verify adapter parity, auth denial, down-module isolation | Module owns contract tests; Central owns integration tests |

### Versioning, Breaking Changes & Deprecation Policy

- **API & Schema Versioning:** Path `/v1/...` holds Contract `1.x`. Breaking schema, endpoint, or **risk/permission escalation** changes require `/v2/` and Contract `2.0.0`.
- **Backward Compatibility:** Within `1.x`, modules may add optional response fields or new capabilities; central adapters must ignore unknown optional response fields. Removing/renaming required fields or tightening constraints is breaking.
- **Module Releases:** Independent `MAJOR.MINOR.PATCH` semantic versions (`0.x.y` while `experimental`; `1.0.0+` when Stage C `verified`).
- **Central Compatibility:** Central `config/modules.yaml` pins exact `module_version` and `contract: ">=1.0 <2.0"`. Central may host dual-major adapters (`v1` and `v2`) during transitions.
- **Deprecation:** Mark deprecated capabilities/fields in `CHANGELOG.md`, `docs/api.md`, and `/capabilities` (`deprecated: true`) for at least **1 minor release or 30 days** (whichever is longer) before removal in the next major (security hotfixes excepted with documented migration notes).
- **Migrations:** Module schema migrations stay inside the module repository (`alembic` or versioned SQLite migrations) and must support rollback or forward-compatible reads across one minor version; central `E10` migrations handle central vault tables only.
