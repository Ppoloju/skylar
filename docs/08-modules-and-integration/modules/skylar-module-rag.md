# skylar-module-rag

An independent project in the SKYLAR ecosystem: module **E05 — Document Intelligence and RAG**.

| Field | Value |
|---|---|
| Module ID | E05 |
| Module name | Document Intelligence and RAG |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-rag` |
| Current status | PROPOSED independent repository; capability exists in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Own PDF/DOCX ingestion, chunking, retrieval and page-cited answers.

## Scope and responsibilities
- Upload PDF/DOCX (text layer only), text extraction, chunk storage, embeddings, ranked passage retrieval, citation page mapping, document list and delete.
- Extract: ingestion, parsing, chunking, chunk indexing, retrieval and citation builder.

## Requirements
Derived requirement from Parts 2–4; original document/knowledge requirement in `idea/part-01-vision.md` and ledger in `idea/part-06-implementation-plan.md`.

## Architecture
Module owns documents, chunks, embeddings and canonical citations. Central keeps upload UI, file-size middleware and citation display. Needs parser and embedder ports and a standalone store.

## Dependencies
Required: E03 embedding runtime. Optional: E04, E10 persistence, M04 multimodal.

## Interfaces (API boundary)
Ingest, list, delete, search/retrieve, citation-backed answer capability.

## Permissions
Uploaded files are untrusted data. Size and type limits enforced. No original file bytes retained unless explicitly supported later. Path traversal and unsafe parsers blocked.

## Security boundaries
Text-layer files only; scanned PDFs without text are refused; DOCX citations have no page number; delete cascade and upload limit tests.

## Configuration
Own `.env.example`; own SQLite store; synthetic sample PDF/DOCX; CPU hashing embedder mode; no bundled documents.

## Integration approach
Central adapter behind flag; E03 embed port; E10 optional persistence; canonical citation ownership stays with E05. Wave 2 candidate.

## Repository naming and URL
- Repository: `skylar-module-rag`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository. Capability IMPLEMENTED in central monolith; repository not created.

## Verification status
Central capability verified by `test_documents.py`, `test_documents_api.py` and related tests in the 2026-12-26 audit. Independent module not implemented.

## Remaining work
- Split `documents.py`; define parser and embedder ports; extract routes; standalone store; citation contract tests.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
Central retriever also serves memory and documents; hybrid RRF ranking covered by tests.

## Notes
Extraction complexity: Medium–High. Existing code: `backend/packages/memory/memory/documents.py`, chunking/retrieval helpers in `retrieval.py` and `embed.py`, document routes, `DocumentRow`, `ChunkRow`; UI `KnowledgeView.tsx`.
