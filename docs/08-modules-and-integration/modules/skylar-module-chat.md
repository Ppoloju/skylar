# skylar-module-chat

An independent project in the SKYLAR ecosystem: module **E01 — Chat and Conversation Intelligence**.

| Field | Value |
|---|---|
| Module ID | E01 |
| Module name | Chat and Conversation Intelligence |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-chat` |
| Current status | PROPOSED independent repository; capability exists in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Provide streaming chat, conversation history and context assembly for SKYLAR.

## Scope and responsibilities
- Streaming chat with a local model, stop handling and saved partial answers.
- Conversation list, history, context window and older-turn summarisation.
- Memory and document citation snapshots attached to answers.
- Extract: chat service, conversation service, context builder, streaming contract and conversation data schema; standalone API for chat, conversations and messages.

## Requirements
Extracted from the original specification requirement set in `idea/part-01-vision.md` and the implementation ledger in `idea/part-06-implementation-plan.md`. Extraction is a Parts 2–4 derived requirement, not a new user requirement.

## Architecture
Central React UI stays in `skylar`; the module owns chat/conversation domain logic and data. Standalone service uses a local SQLite store behind a repository interface, fake E03 provider and a bundled sample conversation. API/service boundary is created by moving models/queries behind a repository adapter.

## Dependencies
Required: E03 (model runtime). Optional: E04 (memory), E05 (documents), E02 (tool-assisted chat), E09 (audit).

## Interfaces (API boundary)
`/v1/capabilities/chat.stream`, `/v1/capabilities/chat.complete`; conversation and message management endpoints. Long streams use chunked HTTP/SSE within the contract (no forced synchronous call).

## Permissions
No direct storage of the user token. Central platform passes only authorised requests. Untrusted content stays fenced. Stop persists only generated text.

## Security boundaries
No direct user token storage; fenced untrusted content; stop must not persist ungenerated text; scope checks at service boundary.

## Configuration
Own `.env.example` with names only (default fake provider, loopback bind, local data folder); no central `.env`.

## Integration approach
Central `E01Adapter` behind `USE_MODULE_E01` (default off); central keeps `/api/chat`, `/api/conversations`, `/api/messages` and stop wiring; SSE parity required. Wave 2 candidate.

## Repository naming and URL
- Repository: `skylar-module-chat`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository. The capability is IMPLEMENTED in the central monolith and covered by backend and frontend tests. The repository `skylar-module-chat` is not created.

## Verification status
Central capability verified in the 2026-12-26 audit (backend check, Vitest, Playwright chat tests). Independent module: not implemented, not verified.

## Remaining work
- Create API/service boundary; move models/queries; add repository adapter for the central DB; add standalone server and contract tests.
- Create repository only after owner approval (D2/D10 resolved; staged creation).

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
Existing implementation evidence: central chat routes, `context.py`, `test_context.py`, `test_stop.py`, `test_api_phase4.py`, `e2e/chat.spec.ts`.

## Notes
Extraction complexity: Medium. Existing routes: `backend/api/skylar_api/main.py` (chat, messages, conversations), `context.py`, `models.py` (`ConversationRow`, `MessageRow`), `db.py`; UI `frontend/src/components/ChatView.tsx`, `api/stream.ts`.
