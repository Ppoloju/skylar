# skylar-module-research

An independent project in the SKYLAR ecosystem: module **E11 — Web Research and Verification**.

| Field | Value |
|---|---|
| Module ID | E11 |
| Module name | Web Research and Verification |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-research` |
| Current status | PROPOSED independent repository; capability wired in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Own web search, bounded page fetch, the research pipeline, claim verification and cache.

## Scope and responsibilities
- SearXNG default search with DuckDuckGo fallback; bounded fetch with private-address blocking and `UntrustedText`; pipeline with numbered sources; claim verification; SQLite research cache.
- Extract: search providers, URL safety rules, fetcher, pipeline, claim verifier and cache.

## Requirements
Derived requirement from Parts 2–4; D1 approved E11 on 18 December 2026 as the eleventh existing boundary. Original research requirement in `idea/part-01-vision.md` and ledger in `idea/part-06-implementation-plan.md`.

## Architecture
Module owns research cache entries, fetched page metadata and short-lived source snapshots. Central keeps Research UI, user query limits and source display; `open_url` stays in E07 and calls E11 via contract. Package boundary is clear and tested; needs standalone service wrapper.

## Dependencies
Required: E09 egress policy. Optional: E03 answer synthesis, E07 tool integration.

## Interfaces (API boundary)
`/v1/capabilities/research.run`, search, fetch, verify and cache-clear capabilities. Long research runs are async.

## Permissions
Egress default-deny allow-list; block loopback, private and link-local addresses unless explicitly allowed; size/time/redirect limits; fetched text is always untrusted.

## Security boundaries
SSRF/redirect/size guards; blocked-host matrix; untrusted wrapping; fallback provider; citation verification; cache expiry.

## Configuration
Own `.env.example`; fake search provider and fixture pages; optional local SearXNG; offline replay; no live network in tests.

## Integration approach
Central `/api/research` route and Research mode wired in the central app on 18 December 2026; independent module repository not created; no central adapter for the module yet. Wave 1A candidate.

## Repository naming and URL
- Repository: `skylar-module-research`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository (approved under D1). Capability IMPLEMENTED in the central monolith; repository not created.

## Verification status
Central capability verified by research package tests in the 2026-12-26 audit; live web search not exercised. Independent module not implemented.

## Remaining work
- Create standalone service wrapper; add contract tests; later add central adapter; create repository after approval. Note: `idea/part-05` still uses an older E-module list; see the conflict note.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
D1 resolution recorded in `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md`; Q13 closed.

## Notes
Extraction complexity: Medium. Existing code: `backend/packages/research/research/` (`search`, `fetch`, `pipeline`, `verify`, `cache`), tests `test_research*.py`, `test_fetch.py`, `test_search.py`, `test_searxng_script.py`, `scripts/searxng.py`; central `/api/research` route and Research mode in `ChatView.tsx`.
