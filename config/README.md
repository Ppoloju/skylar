# Central configuration

`modules.yaml.example` is the registry configuration template from
`docs/architecture/MODULE_REGISTRY_ARCHITECTURE.md`. No `config/modules.yaml`
exists yet. The loader in `backend/api/skylar_api/modules/registry.py` reads this
path when present and returns an empty registry when the file is absent. Copy
the example and fill one entry only when a module is approved for integration.
The loader accepts only `auth.token_hash` as a 64-character lowercase SHA-256
digest; a plain token or an unknown field is refused without repeating its
value. Process start injects the plain runtime token into the child environment
as `SKYLAR_MODULE_<ID>_TOKEN`, never into process arguments.
