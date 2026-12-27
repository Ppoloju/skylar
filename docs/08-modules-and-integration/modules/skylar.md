# skylar — central SKYLAR platform

| Field | Value |
|---|---|
| Identifier | CENTRAL |
| Name | SKYLAR central platform |
| Repository | `skylar` (existing) |
| URL | https://github.com/Ppoloju/skylar |
| Status | Working single-user prototype; integration authority |
| Contract role | Integration, orchestration, registry, policy and audit authority |

## Purpose
The central platform is the integration and orchestration authority for the SKYLAR ecosystem. It owns the user token, React UI, FastAPI gateway, platform audit log, module registry, central adapters, approval desk, kill switch, vault and backups.

## Scope and responsibilities
- User auth / device tokens, React UI, chat/coordinator gateway, tool registry/permissions.
- Module registry/client/adapters (thin), policy/audit, resource scheduler (planned), vault, backups, exports.
- Hosts the `idea/` specification, `contracts/modules/v1/` frozen contract, `config/` registry example and the central documentation system.

## Boundaries
- Does not own module domain code; modules keep their own implementation and data.
- Modules never call the registry control plane and never read the central database or vault.
- Central keeps authentication, authorisation, registry, policy enforcement, audit and module lifecycle.

## Implemented
FastAPI backend + React frontend: streaming chat, model routing, voice, scoped memory, PDF/DOCX Q&A, web research, five agents, approval-gated tools, audit, encrypted backups, device tokens, kill switch, TLS settings, module token management, hash-only registry loader, process startup helper, gateway scope checks for enabled registry records, thin M12/E03 adapters.

## Not built
Live `config/modules.yaml` workflow, periodic health poller, on-demand scheduler, generic capability router, registry API, circuit breaker, submodule registration for the two existing module repositories (proposal awaiting approval).

## Traceability
- `REQ` source: [original vision and scope](../../01-idea-and-vision/README.md)
- `ADR`: [decision register](../../decisions/README.md)
- Contracts: [`contracts/modules/v1/CONTRACT.md`](../../../contracts/modules/v1/CONTRACT.md)
- Module index: [08-modules-and-integration](../README.md)
