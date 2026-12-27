# skylar-module-security

An independent project in the SKYLAR ecosystem: module **E09 — Security, Privacy and Audit Intelligence**.

| Field | Value |
|---|---|
| Module ID | E09 |
| Module name | Security, Privacy and Audit Intelligence |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-security` |
| Current status | PROPOSED independent repository; capability exists in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Own security policy definitions, audit schema/sink, redaction, untrusted-text wrapper and backup helpers.

## Scope and responsibilities
- Policy definitions, audit sink/schema, secret redaction, untrusted-text wrapper, backup manifest/encryption helpers, audit query.
- Extract: security policy definitions, audit sink/schema, secret redaction, untrusted-text wrapping, backup manifest/encryption helpers and audit query service.

## Requirements
Derived requirement from Parts 2–4; original security requirements in `idea/part-04-apps-agents-security-avatar.md` and ledger in `idea/part-06-implementation-plan.md`.

## Architecture
Module owns audit events, policy documents, security configuration metadata and backup manifests. Central gateway middleware, auth dependency, kill-switch, bind/TLS configuration and user approval prompts MUST stay central and authoritative. Security code is woven into the request path; extraction must be staged.

## Dependencies
No required core dependency. Central platform consumes E09 as a policy/audit provider. Optional: E10.

## Interfaces (API boundary)
Policy check, audit append/query, backup verify/restore metadata, data classification lookup. Central gateway keeps its own enforcement point.

## Permissions
This module is a security boundary owner. Local-only, fail closed, never log secrets, never expose raw tokens. Do not duplicate M14 vulnerability scanning or M15 red-team testing.

## Security boundaries
Token timing-safe compare; redaction; header presence; rate limits; bind rules; kill switch; audit order; backup verify; untrusted wrapper. HSTS only with TLS (Q14).

## Configuration
Own `.env.example`; local SQLite/JSONL audit store; policy CLI/API sample; synthetic backup verification demo.

## Integration approach
Stays central longer — helpers/ports only in Wave 3; central enforcement remains authoritative; supplies audit/policy interface needed by E07 and E11 (P7-B07). Blocked by A2/Q14 HSTS, P7-B07, A7 (historical flags; check current status in the report).

## Repository naming and URL
- Repository: `skylar-module-security`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository. Enforcement IMPLEMENTED in central monolith; repository not created; intended to stay central longer.

## Verification status
Central controls verified by `test_security*.py`, `test_device_tokens.py`, `test_egress.py`, `test_injection_corpus.py`, `test_network_gate.py`, `test_backup.py` in the 2026-12-26 audit. Independent module not implemented.

## Remaining work
- Define policy/audit interfaces first; move non-middleware helpers; keep a thin central enforcement layer; add standalone policy CLI; create repository only after approval.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
Existing document: `docs/architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md`.

## Notes
Extraction complexity: High. Existing code: `skylar_api/headers.py`, `limits.py`, `devices.py`, `runs.py`, `approvals.py`, auth/kill-switch/bind checks in `main.py`, `core/untrusted.py`, `core/config.py`, `tools/audit.py`, `scripts/backup.py`, `gitleaks.sh`.
