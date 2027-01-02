# skylar-module-research

An independent project in the SKYLAR ecosystem: module **E11 — Web Research and Verification**.

| Field | Value |
|---|---|
| Module ID | E11 |
| Module name | Web Research and Verification |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-research` |
| Current status | **Implemented** standalone repository v0.1.0 (private), contract v1.0.0, 5 capabilities, 21 tests, Stage C passed 2027-01-02; central `/api/research` and Research UI still use the in-monolith package; no central module adapter yet |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |

## Purpose
Own web search, bounded page fetch, the research pipeline, claim verification and cache.

## Scope and responsibilities
- SearXNG default search with DuckDuckGo fallback; bounded fetch with private-address blocking and `UntrustedText`; pipeline with numbered sources; claim verification; SQLite research cache.
- Extract: search providers, URL safety rules, fetcher, pipeline, claim verifier and cache.
- Standalone service capabilities: `research.search`, `research.fetch`, `research.verify`, `research.run` and `research.clear`.

## Requirements
Derived requirement from Parts 2–4; D1 approved E11 on 18 December 2026 as the eleventh existing boundary. Original research requirement in `idea/part-01-vision.md` and ledger in `idea/part-06-implementation-plan.md`.

## Architecture
The standalone module owns research cache entries, fetched page metadata and short-lived source snapshots. It serves contract v1 endpoints on loopback with an offline fake provider, SearXNG/DuckDuckGo adapters, egress allow-list, blocked-host and redirect checks, untrusted marking and SQLite cache. Central keeps Research UI, user query limits and source display; `open_url` stays in E07 and will call E11 via contract. The central `/api/research` route still uses the in-monolith `packages/research` package until a central adapter is added.

## Dependencies
Required for live network use: E09 egress policy. Optional: E03 answer synthesis, E07 tool integration.

## Interfaces (API boundary)
Contract v1 routes: `/health`, `/capabilities`, `/v1/execute`, `/v1/status/{task_id}` and `/v1/tasks/{task_id}/cancel`. Capabilities: `research.search`, `research.fetch`, `research.verify`, `research.run` and `research.clear`. Long research runs are async; `research.clear` is idempotent.

## Permissions
Egress default-deny allow-list; block loopback, private and link-local addresses unless explicitly allowed; size/time/redirect limits; fetched text is always untrusted.

## Security boundaries
SSRF/redirect/size guards; blocked-host matrix; untrusted wrapping; fallback provider; citation verification; cache expiry. Scoped per-module tokens are not implemented yet; the service uses one bootstrap token hash.

## Configuration
Own `.env.example`; fake search provider and fixture pages; optional local SearXNG; offline replay; no live network in tests. Default loopback port is 8825.

## Integration approach
Central `/api/research` route and Research mode were wired to the monolith package on 18 December 2026. The independent repository was created on 2027-01-02 and registered as a central submodule. It is not yet wired to a central adapter and has no enabled record in `config/modules.yaml`; the central route and UI still use the monolith package. The next integration step needs the E09 egress policy interface (P7-B07).

## Repository naming and URL
- Repository: `skylar-module-research`
- GitHub: https://github.com/Ppoloju/skylar-module-research (private)
- Local clone: `modules/skylar-module-research/`
- Topics: `skylar`, `research`, `e11`, `skylar-module`
- Pinned submodule commit: `ce71744d63259d0061ffcbc074610c5979747955` (Stage C tested `c0c5aae`; docs commit added after)

## Implementation status
**IMPLEMENTED** standalone repository v0.1.0, contract v1.0.0, 5 capabilities, 21 tests. Stage C clean-clone check passed on 2027-01-02. `research.run` currently gives an extractive answer from source snippets; E03 synthesis is not implemented. Central adapter and registry record are pending; central `/api/research` and Research UI still use the monolith package.

## Verification status
Clean clone of commit `c0c5aae` passed `uv sync --frozen` (37 packages), ruff, format, mypy (13 source files), 21 tests (1 Starlette deprecation warning), gitleaks (0 leaks, 33.46 MB scanned), pip-audit (no known vulnerabilities; local package skipped), the standalone demo (2.73 s, peak RAM about 3 MB), and a live loopback run with the fake provider (`/health`, `/capabilities`, sync `research.search`, async `research.run`, status, local cache folder, stop). Record: `modules/skylar-module-research/docs/stage-c-report.md`. Live SearXNG and DuckDuckGo calls were not exercised.

## Remaining work
- Phase 2: add a thin central adapter and a default-off `research` record in `config/modules.yaml`; switch central `/api/research` to the module behind the flag with monolith fallback.
- Phase 3: agree the E09 egress policy interface, add scoped tokens, rotation/revocation and audit events.
- Phases 4–9: harden live search/fetch, improve claim verification, add optional E03 synthesis, improve cache and saved runs, complete security/licence review and release v0.2.0.
- Phase 10: wire Research UI to module citations and let M12 and other modules use E11 through E09 policy.
- The 10-phase plan is in `modules/skylar-module-research/docs/roadmap.md`.
- Note: `idea/part-05` still uses an older E-module list; see the conflict note.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
D1 resolution recorded in `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md`; Q13 closed. Stage C report in `modules/skylar-module-research/docs/stage-c-report.md`.

## Notes
Extraction complexity: Medium. The central source is `backend/packages/research/research/` (`search`, `fetch`, `pipeline`, `verify`, `cache`), with tests `test_research*.py`, `test_fetch.py`, `test_search.py`, `test_searxng_script.py`, `scripts/searxng.py`, plus central `/api/research` and Research mode in `ChatView.tsx`. The standalone module copies the boundary into its own repository and does not import central code.
