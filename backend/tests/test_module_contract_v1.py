"""The frozen module HTTP contract v1 (Wave 0).

These tests hold the contract folder at the repository root to three things:
every schema is a valid Draft 2020-12 schema, every fixture matches its schema
(and the invalid fixtures do not), and the shared contract kit passes the
reference module while rejecting a module that leaves out auth or breaks the
error envelope.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[2]
V1 = ROOT / "contracts" / "modules" / "v1"
SCHEMAS = V1 / "schemas"
FIXTURES = V1 / "fixtures"
KIT_DIR = V1 / "contract_tests"

if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

from contract_kit import (  # noqa: E402
    CapabilityCall,
    ContractProfile,
    ContractViolation,
    run_contract_suite,
    validate,
)
from reference_app import DEFAULT_TOKEN, create_reference_app  # noqa: E402

VALID_FIXTURES: dict[str, str] = {
    "health.ok.json": "health",
    "health.degraded.json": "health",
    "capabilities.json": "capabilities",
    "execute_request.async.json": "execute_request",
    "execute_request.sync.json": "execute_request",
    "execute_response.sync.json": "execute_response",
    "execute_response.accepted.json": "execute_response",
    "task_status.running.json": "task_status",
    "task_status.succeeded.json": "task_status",
    "cancel_response.cancelling.json": "cancel_response",
    "cancel_response.terminal.json": "cancel_response",
    "error.invalid_request.json": "error",
    "error.idempotency_conflict.json": "error",
    "stream_event.started.json": "stream_event",
    "stream_event.delta.json": "stream_event",
    "stream_event.done.json": "stream_event",
    "stream_event.error.json": "stream_event",
    "stream_event.stopped.json": "stream_event",
    "provenance.output.json": "provenance",
}

INVALID_FIXTURES: dict[str, str] = {
    "invalid/execute_request.unknown_field.json": "execute_request",
    "invalid/capabilities.bad_risk.json": "capabilities",
    "invalid/error.missing_request_id.json": "error",
    "invalid/task_status.bad_state.json": "task_status",
    "invalid/stream_event.bad_type.json": "stream_event",
}


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _schema(name: str) -> dict[str, Any]:
    return _load(SCHEMAS / f"{name}.schema.json")


def _profile() -> ContractProfile:
    return ContractProfile(
        module="skylar-module-reference",
        token=DEFAULT_TOKEN,
        sync_capability=CapabilityCall("reference.echo", {"text": "hello"}),
        async_capability=CapabilityCall("reference.job", {"steps": 2}),
        cancellable_capability=CapabilityCall("reference.job", {"steps": 5}),
        side_effecting_capability=CapabilityCall(
            "reference.record", {"note": "a"}, alternate_input={"note": "b"}
        ),
        secrets=("module-secret-value",),
    )


def test_every_schema_is_a_valid_draft_2020_12_schema() -> None:
    names = sorted(path.name for path in SCHEMAS.glob("*.schema.json"))
    assert names == [
        "cancel_response.schema.json",
        "capabilities.schema.json",
        "error.schema.json",
        "execute_request.schema.json",
        "execute_response.schema.json",
        "health.schema.json",
        "provenance.schema.json",
        "stream_event.schema.json",
        "task_status.schema.json",
    ]
    for path in sorted(SCHEMAS.glob("*.schema.json")):
        Draft202012Validator.check_schema(_load(path))


@pytest.mark.parametrize(("filename", "schema_name"), sorted(VALID_FIXTURES.items()))
def test_valid_fixture_matches_its_schema(filename: str, schema_name: str) -> None:
    validate(schema_name, _load(FIXTURES / filename))


@pytest.mark.parametrize(("filename", "schema_name"), sorted(INVALID_FIXTURES.items()))
def test_invalid_fixture_is_rejected(filename: str, schema_name: str) -> None:
    with pytest.raises(ValidationError):
        validate(schema_name, _load(FIXTURES / filename))


def test_reference_module_capabilities_match_the_fixture() -> None:
    client = TestClient(create_reference_app())
    response = client.get("/capabilities", headers={"Authorization": f"Bearer {DEFAULT_TOKEN}"})
    assert response.status_code == 200
    assert response.json() == _load(FIXTURES / "capabilities.json")


def test_reference_module_passes_the_contract_kit() -> None:
    client = TestClient(create_reference_app())
    ran = run_contract_suite(client, _profile())
    assert ran == (
        "health",
        "capabilities",
        "auth",
        "unknown_fields",
        "sync_execute",
        "async_execute",
        "cancel",
        "idempotency",
        "no_secret_leak",
    )


@pytest.mark.parametrize("fault", ["auth", "error"])
def test_the_kit_rejects_a_module_that_breaks_the_contract(fault: str) -> None:
    client = TestClient(create_reference_app(fault=fault))
    with pytest.raises(ContractViolation):
        run_contract_suite(client, _profile())
