# Final architecture and module catalog

**Status:** Part 10 consolidated architecture. All module boundaries remain proposed until implementation evidence and user approval support a status change.
**Evidence label:** `documentation_only` unless a live check is cited.

## 1. Final architecture

Central `skylar` remains the integration, orchestration, user-interface, policy, registry and governance platform. It owns the user token, central vault, platform audit log, module registry, scheduling and central adapters.

Independent modules own their internal implementation and data. Modules communicate through versioned HTTP contracts and explicit adapters. No module accesses another module's private database or central vault.

The central platform remains the only authority for authentication, authorisation, registry, policy enforcement, audit and module lifecycle.

## 2. Existing functionality E01–E11

| ID | Name | Responsibility | Status |
|---|---|---|---|
| E01 | Chat | Conversations, messages, streaming, context and history | Proposed; not extracted |
| E02 | Agent Orchestration | Agent loop, registry, coordinator, task board, budgets | Proposed; not extracted |
| E03 | LLM | Providers, routing, fallback, retry, budget, model selection | Proposed; preferred first slice after Wave 0 |
| E04 | Memory | Scoped memory, retrieval, review, expiry, export | Proposed; not extracted |
| E05 | RAG | Document ingestion, chunks, retrieval, citations | Proposed; not extracted |
| E06 | Voice | STT, TTS, resident worker, audio interfaces | Proposed; not extracted |
| E07 | Tools | Tool registry, permissions, approvals, confinement | Proposed; not extracted |
| E08 | Evaluation | Existing evaluation scripts and benchmark runner | Proposed; blocked by A1/Q1 baseline |
| E09 | Security | Policy, audit, redaction, untrusted wrapper, backup helpers | Proposed; stays central longer |
| E10 | Data | DB engine, migrations, persistence adapters, backup/export | Proposed; stays central longer; A8 open |
| E11 | Research | Web search, fetch, research pipeline, verification, cache | Proposed; subject to D1 |

E11 remains conditional on D1. If D1 rejects it, research remains in the central repository until another owner is agreed.

## 3. Proposed modules M01–M17

All 17 remain proposed. No module is implemented, verified or integrated. Their responsibilities, dependencies, ownership and safety limits are preserved from `docs/architecture/SPECIALISED_MODULE_CATALOG.md`, `docs/research/module-research/SPECIALISED_MODULE_RESEARCH.md` and `docs/roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md`.

Key boundaries preserved:

- E08 owns SKYLAR regression testing.
- M02 owns agent trace and reliability evaluation.
- M11 owns LLM benchmarking.
- E04 owns canonical memory records.
- M03 owns only derived graph and temporal indexes.
- E03 owns runtime provider routing.
- M01 owns optimisation experiments.
- E05 owns documents, chunks and citations.
- M04 owns multimodal layers.
- E09 owns platform security enforcement.
- M14 owns vulnerability and compliance assessment.
- M15 owns agent security testing.
- M12 hosts DevPilot read-only, pending D4.
- M14 hosts SentinelMind mock-only, pending D3.

## 4. SentinelMind

SentinelMind remains a specified-but-not-built sub-module inside M14.

- It is not a separate eighteenth module or repository unless separately approved.
- It remains mock-only, uses public or synthetic data and retains `allowed_hosts: []`.
- It has no access to the central SKYLAR database, vault or secrets.
- Python AI port 8710 and Java Spring Boot port 8711 remain as documented.
- Runtime implementation remains blocked by D3, Q12, A7 and M14 base approval.

## 5. DevPilot

DevPilot remains proposed inside M12, `skylar-module-software-engineering`, pending D4.

- It is read-only by default.
- It must not edit, commit, merge, rebase, push, deploy, delete or approve.
- It must not execute arbitrary repository scripts or access central secrets or the vault.
- Its evidence levels remain `verified`, `partially_verified`, `documentation_only`, `agent_reported` and `unverified`.
- It is not implemented.

## 6. Architecture conclusion

The architecture is coherent as a planning target. It is not an implementation-ready design until the contract is frozen, decisions are approved and Wave 0 exists. No redesign of the existing application into services is authorised by this plan.
