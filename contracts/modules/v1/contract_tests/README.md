# Contract v1 test kit

The kit checks the nine items of `MODULE_API_STANDARD.md` section 15 against a
running module or an in-process test app: `/health`, `/capabilities`, auth
failure, sync and async execution, task status, cancellation, error envelope,
idempotency for a side-effecting capability, unknown-field rejection and no
secret leakage. Every response body is validated against the JSON Schemas in
`../schemas/`.

## Use it in a module repository

1. Copy `contracts/modules/v1/` from central `skylar` into the module repository
   at `contracts/modules/v1/` and do not edit it.
2. Add `jsonschema` and `httpx` to the test dependencies.
3. Write one test file, for example `tests/contract/test_contract.py`:

```python
from httpx import Client

from contract_kit import CapabilityCall, ContractProfile, run_contract_suite


def test_contract_v1(module_base_url: str, module_token: str) -> None:
    profile = ContractProfile(
        module="skylar-module-<name>",
        token=module_token,
        sync_capability=CapabilityCall("<namespace.verb>", {"text": "hello"}),
        async_capability=CapabilityCall("<namespace.job>", {}),
        cancellable_capability=CapabilityCall("<namespace.job>", {}),
        side_effecting_capability=CapabilityCall(
            "<namespace.write>", {"note": "a"}, alternate_input={"note": "b"}
        ),
    )
    with Client(base_url=module_base_url) as client:
        ran = run_contract_suite(client, profile)
    assert "auth" in ran and "no_secret_leak" in ran
```

The test file needs `contract_tests/` on `sys.path` (for example through
`pythonpath = ["contracts/modules/v1/contract_tests"]` in `pyproject.toml`).

## What the reference module proves

`reference_app.py` is a small FastAPI module that passes every check. The
central test `backend/tests/test_module_contract_v1.py` runs the suite against it
and against two deliberately broken copies (no auth check, and error bodies
without `request_id`), so the kit itself is proven to fail a broken module.
