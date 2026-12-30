# Central configuration

`modules.yaml` is the live registry and `modules.yaml.example` is the template
from `docs/architecture/MODULE_REGISTRY_ARCHITECTURE.md`. Module switches, URLs,
empty legacy token placeholders and data directories live in
`backend/.env.example` and are validated by `Settings`: M12 uses
`USE_MODULE_M12` / `SKYLAR_MODULE_M12_*`; E03 uses `USE_MODULE_LLM` /
`SKYLAR_MODULE_LLM_*`. When an enabled registry record exists, its
`auth.scopes` list is checked at the gateway before the central adapter calls
the module. The loader in `backend/api/skylar_api/modules/registry.py` reads
this path when present and returns an empty registry when the file is absent.
The live file has an empty `modules` list. The two implemented modules are
`llm` (E03, port 8801) and `m12` (M12, port 8823); copy a record from
`modules.yaml.example`, set `enabled: true`, fill `auth.token_hash` with the
64-character lowercase SHA-256 digest of the module token, and point
`working_dir` at an existing checkout under `${SKYLAR_HOME}/modules/<id>`.
A registry record, even a disabled one, is the gateway policy for that module:
calls are denied until the record is enabled and lists the exact scope.
The loader accepts only `auth.token_hash` as a 64-character lowercase SHA-256
digest; a plain token or an unknown field is refused without repeating its
value. It also rejects credentials, queries or fragments and plain HTTP on a
non-loopback URL, module paths outside `SKYLAR_HOME/modules/<id>`, non-finite
limits and a boolean or non-integer version. Process start injects the plain
runtime token into the child environment as `SKYLAR_MODULE_<ID>_TOKEN`, never
into process arguments. It removes all central `SKYLAR_*` settings, provider
keys, `DATABASE_URL` and inherited module token variables first, and refuses a
disabled module or a record without a token hash.

At app startup, `create_app` loads this file once, stores the registry on
`app.state.module_registry`, and starts every enabled module that has a `start`
block through the on-demand `ModuleScheduler`. Those child processes are
terminated when the app shuts down. `on_demand` and `idle_stop_s` are honoured
by the scheduler: an on-demand module starts on first use and stops after its
idle timeout. A failed module start is logged as a warning and does not stop
other modules or the app; an invalid registry stops startup with a `ConfigError`
that does not repeat offending values. The registry API, health poller,
capability index, generic router with retry and fallback, circuit breakers,
per-module rate limits, metrics and hot reload live in
`backend/api/skylar_api/modules/`.
