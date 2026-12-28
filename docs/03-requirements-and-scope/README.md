# Stage 3 — Requirements and Scope

This stage owns requirements and scope. The original requirement authority is **`idea/`**; this page consolidates the derived requirements, scope classes and known conflicts.

## 1. Requirement sources

| Source | Location | Contents |
|---|---|---|
| Original requirements | [`idea/part-01-vision.md`](../01-idea-and-vision/idea/part-01-vision.md) | Vision, promises, R01–R38 requirement register |
| Feature/app/security requirements | [`idea/part-04-apps-agents-security-avatar.md`](../01-idea-and-vision/idea/part-04-apps-agents-security-avatar.md) | Integrations, agents, security rules, avatar |
| Cost and data requirements | [`idea/part-07-costs-data-tooling-risks.md`](../01-idea-and-vision/idea/part-07-costs-data-tooling-risks.md) | Free-only rule, data stores, tooling, risks |
| Implementation requirements | [`idea/part-06-implementation-plan.md`](../01-idea-and-vision/idea/part-06-implementation-plan.md) | Phase tasks and gates (the only ledger) |
| Derived modular requirements | [`roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md`](../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md) | 32-field execution profiles per module |
| User decisions on derived scope | [`roadmap/part-04/APPROVAL_DECISION_REGISTER.md`](../roadmap/part-04/APPROVAL_DECISION_REGISTER.md) | D1–D10 and Q1–Q17 |

## 2. Core requirement promises (from the original specification)

- **Free:** ₹0 mandatory spend; no paid services or third-party API keys by default.
- **Local:** own models, no cloud AI by default, loopback binding by default.
- **Private:** conversations, memories and documents stay on the laptop.
- **Legal:** permitted sources only; reference repositories are read-only.
- **Safe:** side effects need approval; commands use an allow-list; workspace confinement.
- **Learning and honest:** visible approvable steps; says when it does not know; shows sources.
- **One monorepo today, splittable later** into backend and frontend without moving code.
- **No containers** (ADR-017); native Windows process.
- **One master, many modules:** optional modules under `modules/`; central orchestration authority.

## 3. Scope classifications

Vocabulary (from `idea/README.md`): `Existing`, `Approved`, `Planned`, `Proposed`, `Deferred`, `Unresolved`, `Historical`.

| Scope item | Class | Evidence |
|---|---|---|
| Central web app prototype (chat, memory, documents, research, voice, agents, tools, audit, backups) | Existing / Implemented | Code and tests; [audit](../reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md) |
| E01–E11 capability boundaries | Approved (derived); E03 repository built, E11 wired centrally, others extraction planned | `idea/part-05`, catalogs, decision register |
| M01–M17 specialised modules | Approved target (D2); M12 repository built, others proposed | `docs/architecture/SPECIALISED_MODULE_CATALOG.md` |
| Contract v1.0.0 | Approved and frozen (19 Dec 2026) | `contracts/modules/v1/CONTRACT.md` |
| SentinelMind | Approved inside M14, mock-only, specification only | D3; `modules/sentinelmind/` |
| DevPilot | Approved inside M12, read-only | D4; `modules/skylar-module-software-engineering/` |
| GraphRAG (M03) | Planned / not implemented | Catalog and audit |
| Android companion and real-phone Gate 12 | Open / planned | Ledger Phase 12.7 |
| Gmail/Google app linking | Planned / not built | Audit |
| Containers, Kubernetes, paid APIs | Out of scope / retired | ADR-017, cost rule |
| pgvector | Deferred (ADR-015/027) | Part 5 ledger, Part 10 appendices |

## 4. Module boundary scope

28 module repositories target (11 E + 17 M) plus central `skylar` = 29. Each module has one specification file in [`08-modules-and-integration/modules/`](../08-modules-and-integration/modules/). Exactly two repositories exist: E03 `skylar-module-llm` and M12 `skylar-module-software-engineering`.

## 5. Known conflicts (recorded, not silently resolved)

1. **Module titles conflict.** `idea/part-05-repository-and-setup.md` §"Modules division" (17 December 2026 addendum) uses older E/M titles (for example E01 "Central web application", E11 "Core platform infrastructure", M05 "Multilingual support", M14 "SentinelMind", M16 "Agentic voice and multimodal interaction"). The canonical catalogs and registry (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `docs/roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) use the new titles (for example E01 "Chat and Conversation Intelligence", E11 "Web Research and Verification", M05 "Federated Learning", M14 "Security Compliance", M16 "Video Intelligence"). The original record is preserved; canonical module files use the catalog/registry names.
2. **Repository target count wording.** Some older summaries say "28 modules" or "29 modules" including central; the authoritative count is 28 module repositories + 1 central = 29 total.
3. **Research wiring statements.** Earlier notes said web research was not wired to the API; the central `/api/research` route and Research UI were wired on 18 December 2026 (Q13 closed). The independent `skylar-module-research` repository is still not created.
4. **A1 (lint baseline).** Earlier planning marked E08 extraction blocked by A1 because eval scripts were untracked and failed lint. The scripts are now tracked and lint-clean.
5. **SentinelMind.** It is a research subproject inside M14, not an 18th module or a separate repository.

## 6. Links

- **Upstream:** [Stage 1 — Idea and Vision](../01-idea-and-vision/README.md), [Stage 2 — Research](../02-research-and-discovery/README.md)
- **Downstream:** [Stage 4 — Planning and Feasibility](../04-planning-and-feasibility/README.md), [Stage 5 — System Architecture](../05-system-architecture/README.md)
