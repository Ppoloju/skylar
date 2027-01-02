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
`SKYLAR_HOME` sets the root for module checkouts and central data; it defaults
to the repository root.
The live file has enabled records for two integrated modules: `llm` (E03,
port 8801) and `m12` (M12, port 8823). E11 (`skylar-module-research`) is a
created standalone module, but it has no central adapter and no enabled record
in the live file yet. Each record has `enabled: true`, a
64-character lowercase SHA-256 `auth.token_hash` read from an environment
variable (`${SKYLAR_MODULE_LLM_TOKEN_HASH}`, `${SKYLAR_MODULE_M12_TOKEN_HASH}`)
that the loader resolves from the shell or `backend/.env`, so no token hash is
stored in the tracked file. An unset variable loads as an empty hash; the module
process then refuses to start until the hash is set. Each record also has the
capability scopes the gateway allows, a `start` block with `working_dir` and
`env_file` under `${SKYLAR_HOME}/modules/skylar-module-llm` or
`${SKYLAR_HOME}/modules/skylar-module-software-engineering`, and limits. The
matching plain token is kept only in the ignored runtime token file
(`SKYLAR_MODULE_TOKEN_DIR`, default `backend/data/module-tokens/<id>.json`) and
the module's ignored `.env` file holds its own settings and token hash. The three
module repositories are Git submodules under `modules/skylar-module-llm`,
`modules/skylar-module-software-engineering` and
`modules/skylar-module-research`; their pinned commits live in the central
repository. Copy a record from `modules.yaml.example` when adding a
module.
A registry record, even a disabled one, is the gateway policy for that module:
calls are denied until the record is enabled and lists the exact scope.
The loader accepts only `auth.token_hash` as a 64-character lowercase SHA-256
digest; a plain token or an unknown field is refused without repeating its
value. It also rejects credentials, queries or fragments and plain HTTP on a
non-loopback URL, module paths outside `SKYLAR_HOME/modules/<id>` or
`SKYLAR_HOME/modules/<repo>`, non-finite limits and a boolean or non-integer
version. Process start injects the plain runtime token into the child
environment as `SKYLAR_MODULE_<ID>_TOKEN`, never into process arguments. It
removes all central `SKYLAR_*` settings, provider keys, `DATABASE_URL` and
inherited module token variables first, and refuses a disabled module or a
record without a token hash.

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
