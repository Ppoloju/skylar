# Final integration strategy

Status: **proposed**. Integration starts only after modules pass independent verification and the user approves the next stage.

## 1. Principle

The module repository is canonical. SKYLAR does not copy module code into the central source tree. The central repository adds only thin adapters, registry entries, configuration, UI and orchestration.

A module must not need source changes merely because SKYLAR uses it. If a module needs a change, that change is a normal versioned module release with its own tests, followed by a central pin update.

## 2. Integration sequence

### Stage D1 — Contract fixture

The central repository holds the module contract schemas in a versioned location (proposed `contracts/modules/v1/`). Each module pins or copies the schemas for its contract tests. Contract changes are reviewed once and released with a new minor or major contract version.

### Stage D2 — Module adapter

For each accepted module, the central platform adds a thin adapter:
- Base URL, port and process start config.
- Scoped module token.
- Capability allow-list.
- Timeouts, retries and circuit breaker.
- Request/response conversion between SKYLAR and module schema.
- Audit and error mapping.

Adapters contain no domain logic.

### Stage D3 — Registry entry

Add the module to the central registry config with version, contract range, permissions, data classes, resource class and demo/heavy mode. A disabled entry must not affect startup.

### Stage D4 — UI and workflow wiring

Where the capability is user-facing, add a central React view or integrate it into an existing view. The UI talks only to the central API; it does not call module ports directly.

### Stage D5 — Orchestration

Add capability routing, async task tracking, cancellation and resource scheduling. Cross-module workflows call modules in sequence through their contracts. No shared database joins.

### Stage D6 — Verification

Run:
- Single-module integration tests with the adapter.
- Contract compatibility tests.
- Permission/denial tests.
- Down-module failure isolation test.
- End-to-end user flow.
- Clean-environment startup with modules disabled and enabled.

## 3. What central SKYLAR must change

Part 2 does not make these changes. The expected future changes are:

1. **Registry loader** and a config file for module entries.
2. **HTTP module adapter** with contract validation, scoped auth, timeouts and idempotency.
3. **Module token management**: create, store hashes, revoke, rotate.
4. **Health monitor** and module status view.
5. **Async task proxy** with status polling, cancellation and expiry.
6. **Resource scheduler** for on-demand start, idle stop, queue limits and one-heavy-workload rule.
7. **Policy integration** with E09 for permission and egress.
8. **Audit integration** for module calls and failures.
9. **UI integration** for module status and capabilities.
10. **Existing module extraction adapters** for E01–E11, introduced behind working routes to avoid behaviour changes.

## 4. How existing modules integrate during transition

The existing monorepo stays runnable throughout.

1. Add interfaces/ports around existing services without changing routes.
2. Extract one module into its own repository with tests and a standalone API.
3. Keep the old implementation in place until the new module passes verification.
4. Replace the central call with an adapter to the module API behind a feature flag.
5. Compare behaviour with regression tests.
6. Remove duplicated central implementation only after the adapter passes and the user approves removal.
7. Preserve data compatibility through migrations/adapters.

Do not split all existing packages at once. Do not delete or move source files during Part 1/Part 2.

## 5. End-state integration map

| User capability | Central UI | Orchestrated modules |
|---|---|---|
| Chat | Chat view | E01 -> E03 -> optional E04/E05 |
| Tool-assisted chat/agents | Agent board, approvals | E02 -> E07 -> E09 audit |
| Memory review | Memory view | E04 |
| Document Q&A | Knowledge view | E05 -> E03 |
| Voice | Voice controls | E06 -> E01 |
| Web research | Research view (future) | E11 |
| Evaluation and benchmarks | Activity/status (limited) | E08, M02, M11 |
| Module management | Module status view | Central registry |
| Specialised capabilities | Domain view or API client | Relevant M01–M17 |

## 6. Failure isolation and upgrade

- Module down: capability unavailable; unrelated SKYLAR features continue.
- Module slow: timeout and bounded queue; user sees status or retry message.
- Module incompatible: rejected at registry validation, not at request time.
- Module upgrade: staged by pinning the new version, running compatibility tests, then switching the pin.
- Rollback: restore the previous pinned version and adapter config. Module data migrations must be backwards compatible or documented with a rollback plan.
- One heavy module at a time on the documented laptop; the scheduler enforces it.

## 7. Central data and permissions

- Central master token and device tokens never leave the central platform.
- The central adapter obtains a scoped module token from protected runtime config.
- The module receives only the minimum payload for the capability.
- E10 managed persistence is optional; no module gets raw central DB credentials.
- Export/delete in the central platform queries registered adapters.

## 8. Acceptance criteria for an integrated module

- Clean standalone verification passed.
- Contract tests passed against the pinned contract major.
- Adapter tests and central integration tests passed.
- Permission denial and audit verified.
- Failure isolation verified: platform stays healthy when module is stopped.
- Resource use fits declared class; heavy mode behavior tested.
- Docs, changelog, licence and security policy present.
- User approval recorded before enabling by default.

## 9. What must not happen

- No direct DB joins across module boundaries.
- No copying module source into `skylar` to "simplify" integration.
- No module import from the central repository.
- No silent module start that loads a heavy model without user action.
- No auto-publishing or auto-deployment as part of normal integration checks.
