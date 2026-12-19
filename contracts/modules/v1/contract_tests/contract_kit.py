"""Shared contract v1 test kit for SKYLAR module repositories.

A module copies the whole `contracts/modules/v1/` folder into its own repository
and calls `run_contract_suite` from one of its tests. The kit speaks HTTP through
a caller-supplied client, so it works with `httpx.Client` against a live module or
with FastAPI's `TestClient` against an in-process app.

The kit checks the nine items of `MODULE_API_STANDARD.md` section 15 plus the
frozen Part 3 additions: schema shape, auth failure, sync and async execution,
task status, cancellation, error envelope, idempotency, unknown-field rejection
and no secret leakage.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx
from jsonschema import Draft202012Validator

SCHEMA_DIR = Path(__file__).resolve().parents[1] / "schemas"

_KNOWN_CHECKS = (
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


class ContractViolation(AssertionError):
    """The module under test broke the frozen contract."""


@dataclass(frozen=True)
class CapabilityCall:
    """One capability call the kit can make: its name and a valid input."""

    name: str
    input: dict[str, Any]
    alternate_input: dict[str, Any] | None = None


@dataclass(frozen=True)
class ContractProfile:
    """What the kit needs to know about the module under test."""

    module: str
    token: str
    sync_capability: CapabilityCall | None = None
    async_capability: CapabilityCall | None = None
    cancellable_capability: CapabilityCall | None = None
    side_effecting_capability: CapabilityCall | None = None
    secrets: tuple[str, ...] = field(default_factory=tuple)


def validate(schema_name: str, body: Any) -> None:
    """Raise Draft 2020-12 ValidationError when body does not match the schema."""
    schema = _schema(schema_name)
    Draft202012Validator(schema).validate(body)


_cache: dict[str, dict[str, Any]] = {}


def _schema(name: str) -> dict[str, Any]:
    if name not in _cache:
        import json

        path = SCHEMA_DIR / f"{name}.schema.json"
        _cache[name] = json.loads(path.read_text(encoding="utf-8"))
    return _cache[name]


def _auth(profile: ContractProfile) -> dict[str, str]:
    return {"Authorization": f"Bearer {profile.token}"}


def _expect(condition: bool, check: str, message: str) -> None:
    if not condition:
        raise ContractViolation(f"{check}: {message}")


def _is_error_envelope(response: httpx.Response) -> bool:
    try:
        body = response.json()
        validate("error", body)
    except Exception:
        return False
    return True


def _error_code(response: httpx.Response) -> str:
    body = response.json()
    return str(body["error"]["code"])


def _execute_body(capability: CapabilityCall, mode: str) -> dict[str, Any]:
    return {
        "request_id": f"req_kit_{uuid.uuid4().hex[:12]}",
        "capability": capability.name,
        "input": capability.input,
        "mode": mode,
    }


def check_health(client: httpx.Client, profile: ContractProfile) -> None:
    response = client.get("/health")
    _expect(response.status_code == 200, "health", f"expected 200, got {response.status_code}")
    body = response.json()
    validate("health", body)
    _expect(body["service"] == profile.module, "health", "service does not match the profile")
    _expect(body["contract"].startswith("1."), "health", f"unexpected contract {body['contract']}")


def check_capabilities(client: httpx.Client, profile: ContractProfile) -> None:
    response = client.get("/capabilities", headers=_auth(profile))
    _expect(
        response.status_code == 200, "capabilities", f"expected 200, got {response.status_code}"
    )
    body = response.json()
    validate("capabilities", body)
    _expect(body["module"] == profile.module, "capabilities", "module name does not match")
    _expect(body["contract"]["major"] == 1, "capabilities", "contract major must be 1")
    names = {item["name"] for item in body["capabilities"]}
    for capability in (
        profile.sync_capability,
        profile.async_capability,
        profile.cancellable_capability,
        profile.side_effecting_capability,
    ):
        if capability is not None:
            _expect(
                capability.name in names,
                "capabilities",
                f"capability {capability.name} is not declared",
            )


def check_auth(client: httpx.Client, profile: ContractProfile) -> None:
    response = client.get("/capabilities")
    _expect(response.status_code == 401, "auth", "capabilities answered without a token")
    _expect(_is_error_envelope(response), "auth", "401 body is not the error envelope")
    _expect(_error_code(response) == "unauthorized", "auth", "401 code is not unauthorized")

    wrong = {"Authorization": f"Bearer wrong-{uuid.uuid4().hex}"}
    response = client.get("/capabilities", headers=wrong)
    _expect(response.status_code == 401, "auth", "a wrong token was accepted")

    probe = profile.sync_capability or profile.async_capability
    if probe is not None:
        response = client.post("/v1/execute", json=_execute_body(probe, "sync"))
        _expect(response.status_code == 401, "auth", "execute answered without a token")
        _expect(_is_error_envelope(response), "auth", "401 execute body is not the envelope")

        response = client.get("/v1/status/tsk_does_not_exist")
        _expect(response.status_code == 401, "auth", "status answered without a token")


def check_unknown_fields(client: httpx.Client, profile: ContractProfile) -> None:
    probe = profile.sync_capability or profile.async_capability
    if probe is None:
        return
    body = _execute_body(probe, "sync" if probe is profile.sync_capability else "async")
    body["surprise"] = True
    response = client.post("/v1/execute", json=body, headers=_auth(profile))
    _expect(
        response.status_code in (400, 422),
        "unknown_fields",
        f"expected 400 or 422, got {response.status_code}",
    )
    _expect(_is_error_envelope(response), "unknown_fields", "error body is not the envelope")
    _expect(
        _error_code(response) == "invalid_request",
        "unknown_fields",
        f"unexpected code {_error_code(response)}",
    )


def check_sync_execute(client: httpx.Client, profile: ContractProfile) -> None:
    capability = profile.sync_capability
    if capability is None:
        return
    response = client.post(
        "/v1/execute", json=_execute_body(capability, "sync"), headers=_auth(profile)
    )
    _expect(
        response.status_code == 200, "sync_execute", f"expected 200, got {response.status_code}"
    )
    body = response.json()
    validate("execute_response", body)
    _expect(body["status"] == "succeeded", "sync_execute", "status is not succeeded")
    _expect(body["capability"] == capability.name, "sync_execute", "capability mismatch")
    _expect(isinstance(body["output"], dict), "sync_execute", "output is not an object")


def _wait_terminal(client: httpx.Client, profile: ContractProfile, task_id: str) -> dict[str, Any]:
    last: dict[str, Any] = {}
    for _ in range(20):
        response = client.get(f"/v1/status/{task_id}", headers=_auth(profile))
        _expect(
            response.status_code == 200,
            "status",
            f"status poll returned {response.status_code}",
        )
        last = response.json()
        validate("task_status", last)
        if last["status"] in ("cancelled", "succeeded", "failed"):
            return last
    raise ContractViolation(f"status: task {task_id} did not reach a terminal state: {last}")


def check_async_execute(client: httpx.Client, profile: ContractProfile) -> None:
    capability = profile.async_capability
    if capability is None:
        return
    response = client.post(
        "/v1/execute", json=_execute_body(capability, "async"), headers=_auth(profile)
    )
    _expect(
        response.status_code == 202, "async_execute", f"expected 202, got {response.status_code}"
    )
    accepted = response.json()
    validate("execute_response", accepted)
    _expect(accepted["status"] == "accepted", "async_execute", "status is not accepted")
    _expect(
        accepted["status_url"] == f"/v1/status/{accepted['task_id']}",
        "async_execute",
        "status_url does not point at the task",
    )
    final = _wait_terminal(client, profile, accepted["task_id"])
    _expect(final["status"] == "succeeded", "async_execute", f"ended {final['status']}")
    _expect(isinstance(final["output"], dict), "async_execute", "terminal output is missing")

    missing = client.get("/v1/status/tsk_does_not_exist", headers=_auth(profile))
    _expect(missing.status_code == 404, "async_execute", "unknown task did not answer 404")
    _expect(_is_error_envelope(missing), "async_execute", "404 body is not the envelope")
    _expect(_error_code(missing) == "not_found", "async_execute", "404 code is not not_found")


def check_cancel(client: httpx.Client, profile: ContractProfile) -> None:
    capability = profile.cancellable_capability
    if capability is None:
        return
    started = client.post(
        "/v1/execute", json=_execute_body(capability, "async"), headers=_auth(profile)
    )
    _expect(started.status_code == 202, "cancel", "async start failed")
    task_id = started.json()["task_id"]

    cancelled = client.post(f"/v1/tasks/{task_id}/cancel", headers=_auth(profile))
    _expect(
        cancelled.status_code in (200, 202),
        "cancel",
        f"cancel returned {cancelled.status_code}",
    )
    cancel_body = cancelled.json()
    validate("cancel_response", cancel_body)
    _expect(
        cancel_body["status"] in ("cancelling", "cancelled"),
        "cancel",
        f"unexpected cancel status {cancel_body['status']}",
    )

    final = _wait_terminal(client, profile, task_id)
    _expect(final["status"] == "cancelled", "cancel", f"task ended {final['status']}")

    again = client.post(f"/v1/tasks/{task_id}/cancel", headers=_auth(profile))
    _expect(
        again.status_code in (200, 202),
        "cancel",
        "cancelling a terminal task must be idempotent",
    )
    validate("cancel_response", again.json())
    _expect(
        again.json()["status"] == "cancelled",
        "cancel",
        "repeated cancel did not return the terminal status",
    )

    unknown = client.post("/v1/tasks/tsk_does_not_exist/cancel", headers=_auth(profile))
    _expect(unknown.status_code == 404, "cancel", "unknown task cancel did not answer 404")


def check_idempotency(client: httpx.Client, profile: ContractProfile) -> None:
    capability = profile.side_effecting_capability
    if capability is None:
        return
    key = f"kit-idem-{uuid.uuid4().hex}"
    headers = {**_auth(profile), "Idempotency-Key": key}
    body = _execute_body(capability, "async")

    missing = client.post("/v1/execute", json=body, headers=_auth(profile))
    _expect(
        missing.status_code in (400, 422),
        "idempotency",
        "a side-effecting call without an Idempotency-Key was accepted",
    )

    first = client.post("/v1/execute", json=body, headers=headers)
    _expect(first.status_code == 202, "idempotency", f"first call gave {first.status_code}")
    validate("execute_response", first.json())

    second = client.post("/v1/execute", json=body, headers=headers)
    _expect(second.status_code in (200, 202), "idempotency", "replay was rejected")
    _expect(
        second.json().get("task_id") == first.json().get("task_id"),
        "idempotency",
        "same key and body gave a different task",
    )

    other_input = capability.alternate_input or {**capability.input, "_kit": "conflict"}
    changed = {**body, "input": other_input}
    conflict = client.post("/v1/execute", json=changed, headers=headers)
    _expect(conflict.status_code == 409, "idempotency", "changed body did not give 409")
    _expect(_is_error_envelope(conflict), "idempotency", "409 body is not the envelope")
    _expect(
        _error_code(conflict) == "idempotency_conflict",
        "idempotency",
        f"409 code is {_error_code(conflict)}",
    )


def _response_texts(responses: list[httpx.Response]) -> list[str]:
    texts: list[str] = []
    for response in responses:
        texts.append(response.text)
        texts.extend(f"{name}: {value}" for name, value in response.headers.items())
    return texts


def check_no_secret_leak(client: httpx.Client, profile: ContractProfile) -> None:
    responses: list[httpx.Response] = [
        client.get("/capabilities"),
        client.get("/capabilities", headers={"Authorization": "Bearer wrong"}),
        client.post("/v1/execute", json={"not": "a request"}),
        client.post("/v1/execute", json={"not": "a request"}, headers=_auth(profile)),
    ]
    probe = profile.sync_capability or profile.async_capability
    if probe is not None:
        body = _execute_body(probe, "sync" if probe is profile.sync_capability else "async")
        body["surprise"] = True
        responses.append(client.post("/v1/execute", json=body, headers=_auth(profile)))
    forbidden = (profile.token, *profile.secrets, "Traceback", 'File "')
    for text in _response_texts(responses):
        for needle in forbidden:
            if needle:
                _expect(needle not in text, "no_secret_leak", f"response leaked {needle!r}")


_CHECKS = {
    "health": check_health,
    "capabilities": check_capabilities,
    "auth": check_auth,
    "unknown_fields": check_unknown_fields,
    "sync_execute": check_sync_execute,
    "async_execute": check_async_execute,
    "cancel": check_cancel,
    "idempotency": check_idempotency,
    "no_secret_leak": check_no_secret_leak,
}


def run_contract_suite(client: httpx.Client, profile: ContractProfile) -> tuple[str, ...]:
    """Run every applicable check and return the names of those that ran.

    Raises ContractViolation on the first failure.
    """
    ran: list[str] = []
    for name in _KNOWN_CHECKS:
        _CHECKS[name](client, profile)
        ran.append(name)
    return tuple(ran)
