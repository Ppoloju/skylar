"""Central gateway scope checks for module calls.

The registry record's `auth.scopes` list is the central policy allow-list.
When a module has a registry record, the gateway must find the required
capability scope in that list before it calls the module. A missing record
keeps the existing environment-flag adapter path working for standalone
modules that are not yet in `config/modules.yaml`.
"""

from __future__ import annotations

from skylar_api.modules.registry import ModuleRegistry

__all__ = ["ModuleScopeDenied", "authorize_module_scope"]


class ModuleScopeDenied(PermissionError):
    """Raised when central registry policy does not allow a module call."""

    def __init__(self, module_id: str, scope: str, reason: str) -> None:
        super().__init__(f"module {module_id} is not allowed scope {scope}: {reason}")
        self.module_id = module_id
        self.scope = scope


def authorize_module_scope(registry: ModuleRegistry, module_id: str, scope: str) -> None:
    """Check one required scope at the central gateway.

    A module without a registry record is in legacy feature-flag mode, so the
    gateway cannot check registry scopes for it yet. Once a record exists, the
    call is denied unless the record is enabled and lists the exact scope.
    """
    record = registry.get(module_id)
    if record is None:
        return
    if not record.enabled:
        raise ModuleScopeDenied(module_id, scope, "the registry record is disabled")
    if scope not in record.auth.scopes:
        raise ModuleScopeDenied(module_id, scope, "the scope is missing from auth.scopes")
