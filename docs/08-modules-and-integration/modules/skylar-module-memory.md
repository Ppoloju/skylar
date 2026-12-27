# skylar-module-memory

An independent project in the SKYLAR ecosystem: module **E04 — Memory and Knowledge Intelligence**.

| Field | Value |
|---|---|
| Module ID | E04 |
| Module name | Memory and Knowledge Intelligence |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-memory` |
| Current status | PROPOSED independent repository; capability exists in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Own scoped long-term memory, hybrid retrieval, review, expiry and export.

## Scope and responsibilities
- Scoped memory (`user`, `shared`, `agent:<id>`, `task:<id>`), proposed/active/archived states, hybrid BM25 + dense cosine ranking with RRF, review queue, edit/forget/export, prompt-block budget, agent memory tools.

## Requirements
Derived requirement from Parts 2–4; original memory requirement in `idea/part-01-vision.md` (R-register) and ledger in `idea/part-06-implementation-plan.md`.

## Architecture
Module owns memory records, embeddings, scopes, review status and supersession. Central keeps Memory UI, user approval UI and central audit. Requires package split from E05 and a DB repository adapter.

## Dependencies
Required: E03 embedding runtime. Optional: E10 persistence, E09 audit, M03 adaptive memory (derived graph indexes only).

## Interfaces (API boundary)
Search, remember, list, edit, forget, review, export capabilities; structured result with scores and scope.

## Permissions
Scope checks at service boundary. `shared` writes stay proposals. No raw embeddings in API responses. Untrusted flag preserved.

## Security boundaries
Application-level access boundaries (not OS isolation); review before shared writes; edit re-embeds; delete/export paths audited.

## Configuration
Own `.env.example`; own SQLite store; hashing/offline embedder; synthetic memory dataset; CPU demo.

## Integration approach
Central adapter behind flag; scope checks at service boundary; E10 optional persistence port later. Wave 2 candidate.

## Repository naming and URL
- Repository: `skylar-module-memory`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository. Capability IMPLEMENTED in central monolith; repository not created.

## Verification status
Central capability verified by `test_memory.py`, `test_memory_api.py`, `test_agent_memory_writes.py`, `test_eval_retrieval.py` in the 2026-12-26 audit. Independent module not implemented.

## Remaining work
- Split memory and document code; create DB adapter; extract routes; add standalone embedder configuration; create repository after approval.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
Central tests listed in the complete audit §3.

## Notes
Extraction complexity: Medium. Existing code: `backend/packages/memory/memory/` (`service`, `embed`, `retrieval`, `writes`, `types`), memory routes, `db.py` queries; UI `MemoryView.tsx`.
