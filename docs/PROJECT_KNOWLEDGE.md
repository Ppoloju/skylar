# SKYLAR — Project Knowledge Map

**The central entry point for understanding the complete SKYLAR project**, from the original idea to current implementation and future evolution.

This document is a **knowledge map**, not a duplicate specification. Each stage below gives the narrative and links to the single authoritative document for the detailed information. Read the stages in order for the full continuous story.

---

## How to read this map

```text
Original Idea → Research → Requirement → Feasibility → Architecture →
Engineering Decision → Implementation → Testing → Verification →
Current Status → Future Evolution
```

| Stage | Authoritative location | What lives there |
|---|---|---|
| 1. Idea and vision | [`01-idea-and-vision/`](01-idea-and-vision/README.md) → [`idea/`](01-idea-and-vision/idea/README.md) | Original specification (10 parts), original vision, requirements R01–R38, ledger |
| 2. Research and discovery | [`02-research-and-discovery/`](02-research-and-discovery/README.md) → [`research/`](research/README.md) | Research branches A–H, reference-repository catalogue, research profiles |
| 3. Requirements and scope | [`03-requirements-and-scope/`](03-requirements-and-scope/README.md) | Requirements, scope classifications, module boundary scope, conflicts |
| 4. Planning and feasibility | [`04-planning-and-feasibility/`](04-planning-and-feasibility/README.md) | Roadmaps, waves, effort, resources, readiness, risk |
| 5. System architecture | [`05-system-architecture/`](05-system-architecture/README.md) → [`architecture/`](architecture/README.md) | Central platform, AI/LLM architecture, module ecosystem, contracts |
| 6. Engineering and design | [`06-engineering-and-design/`](06-engineering-and-design/README.md) | Engineering standards, repository/API/security/release standards |
| 7. Implementation | [`07-implementation/`](07-implementation/README.md) → [`idea/part-06-implementation-plan.md`](01-idea-and-vision/idea/part-06-implementation-plan.md) | Implementation status, ledger, code map, gaps |
| 8. Modules and integration | [`08-modules-and-integration/`](08-modules-and-integration/README.md) | Module ecosystem, 28 module specs, central platform, integration records |
| 9. Testing and evaluation | [`09-testing-and-evaluation/`](09-testing-and-evaluation/README.md) | Test evidence, benchmarks, evaluation tooling, verification results |
| 10. Security and reliability | [`10-security-and-reliability/`](10-security-and-reliability/README.md) | Security controls, privacy rules, reliability, audit, backups |
| 11. Releases and current state | [`11-releases-and-current-state/`](11-releases-and-current-state/README.md) | Release history, current verified status, known limitations |
| 12. Roadmap and future evolution | [`12-roadmap-and-evolution/`](12-roadmap-and-evolution/README.md) | Remaining work, deferred capabilities, pending decisions, long-term roadmap |
| Decisions | [`decisions/`](decisions/README.md) | ADR log, D1–D10 approval register, open questions |
| Historical records | [`archive/`](archive/README.md) | Dated reports (Part 1–10) and historical planning packages |
| Migration register | [`MIGRATION_REGISTER.md`](MIGRATION_REGISTER.md) | Source-to-destination mapping and disposition for every document |
| Documentation rules | [`DOCUMENTATION_STANDARD.md`](DOCUMENTATION_STANDARD.md) | How documentation is owned, written and kept current |

---

## 1. Original idea and motivation

SKYLAR began as a specification for a **free, local, private, always-listening personal AI friend, guide and partner** on one laptop: a Dell Vostro 14-3468 (i3-7100U, 16 GB RAM, Intel HD 620, no CUDA GPU). The motivation was direct: most assistants are cloud services that need an account, an internet connection and trust in someone else's machines. SKYLAR keeps the default path offline and local, with SQLite, small local models, local speech tools and explicit switches for outbound network access.

The original specification is preserved unchanged in [`idea/`](01-idea-and-vision/idea/README.md): ten linked parts plus raw benchmark data in [`idea/benchmarks/`](01-idea-and-vision/idea/benchmarks/README.md). [Part 1 — Vision, requirements and decisions](01-idea-and-vision/idea/part-01-vision.md) is the original vision and R01–R38 requirement register. See also the Appendix A original-vision record in [Part 9](01-idea-and-vision/idea/part-09-appendices-a-f.md) and the ADR log in [Part 10](01-idea-and-vision/idea/part-10-appendices-g-m.md).

**Status:** original records preserved; not rewritten to match later implementation.

---

## 2. Project vision and evolution

The vision stayed constant while the project grew in stages:

1. **Original specification (ten parts)** — vision, machine, voice/models/tutor, apps/agents/security/avatar, repository/modules/setup, implementation plan, costs/data/tooling/risks, time/token track, appendices.
2. **Working prototype (Phases 0–11)** — FastAPI backend + React frontend with chat, memory, document Q&A, research, voice, agents, tools, security, backups.
3. **Modular ecosystem planning (Master Development Parts 1–10)** — a central platform plus 11 existing capability boundaries (E01–E11) and 17 specialised modules (M01–M17), each in its own repository, integrated through a versioned HTTP contract.
4. **Partial modular implementation (2026-12 to 2027-01)** — contract v1.0.0 frozen; three module repositories exist (E03 `skylar-module-llm`, M12 `skylar-module-software-engineering` with DevPilot, E11 `skylar-module-research`); thin central adapters, token management and registry loaders built for E03 and M12; E11 standalone with Stage C passed.
5. **Documentation centralization (2026-12-27)** — this knowledge map and the lifecycle structure connect all stages.

Detailed evolution: [Part 5 repository and modules](01-idea-and-vision/idea/part-05-repository-and-setup.md), [Master Blueprint](SKYLAR_MASTER_BLUEPRINT.md), and the [full audit](reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md).

---

## 3. Research foundations

Research was carried out on 2026-12-16 in branches A–H (architecture validation, open-source repository intelligence, DevPilot, AI agents, memory/RAG, LLM optimisation, cybersecurity, cloud/DevOps). It produced module research profiles, a technology decision matrix, a resource feasibility matrix, a source register, a risk register and a reference-repository catalogue.

- Authoritative index: [`02-research-and-discovery/`](02-research-and-discovery/README.md) → [`research/README.md`](research/README.md)
- Reference repositories: [`research/reference-repositories/README.md`](research/reference-repositories/README.md)
- DevPilot research: [`research/devpilot/README.md`](research/devpilot/README.md)

---

## 4. Requirements and scope

Scope authority is **`idea/` only** (the ten-part specification). The modular ecosystem (E01–E11, M01–M17, 29 repositories) is **derived work** from Parts 2–4, recorded through ADR-019–026 and approved in principle on 18 December 2026 (D1–D10 resolved).

- Requirements and scope: [`03-requirements-and-scope/README.md`](03-requirements-and-scope/README.md)
- Original requirements: `idea/part-01-vision.md` (R01–R38), `idea/part-07-costs-data-tooling-risks.md`, `idea/part-04-apps-agents-security-avatar.md`.
- Scope status vocabulary: `Existing`, `Approved`, `Planned`, `Proposed`, `Deferred`, `Unresolved`, `Historical` (defined in [`idea/README.md`](01-idea-and-vision/idea/README.md)).

**Known conflict:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) lists older E/M module titles that differ from the canonical catalogs. Both are preserved; the discrepancy is recorded, not silently resolved.

---

## 5. Planning and feasibility

Planning covers the central platform roadmap and increments C1–C3, module waves 0–4, effort estimates (about 16–26 months from Part 4, 19–30 months from Part 6), the ₹0/month infrastructure budget, hardware feasibility (CPU-first, fake providers, synthetic fixtures, one heavy workload at a time) and readiness gates.

- Authoritative index: [`04-planning-and-feasibility/README.md`](04-planning-and-feasibility/README.md)
- Wave and module roadmap: [`roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md`](roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md)
- Readiness matrices: [`roadmap/part-07/`](roadmap/part-07/README.md)

---

## 6. Architectural evolution

Architecture moved from a single-process monolith to a **target modular ecosystem with partial implementation**:

- A central `skylar` platform (FastAPI gateway + React UI + policy/approval/audit/registry) remains the integration authority.
- Domain capabilities become independent HTTP modules on loopback with their own data folder and bearer tokens.
- Modules communicate only through the frozen contract v1.0.0 and thin central adapters. Modules never read the central database or vault.
- Development stages A–E (plus F release) take a module from architecture to verified standalone code, then integration.

- Authoritative index: [`05-system-architecture/README.md`](05-system-architecture/README.md)
- Master architecture: [`architecture/SKYLAR_MASTER_ARCHITECTURE.md`](architecture/SKYLAR_MASTER_ARCHITECTURE.md)
- AI/LLM architecture: [`architecture/`](architecture/README.md) (LLM ownership E03, routing, providers, prompt files in `backend/prompts/`)
- Contract: [`contracts/modules/v1/CONTRACT.md`](../contracts/modules/v1/CONTRACT.md)

---

## 7. Engineering decisions

Decisions are recorded as ADRs (in `idea/part-10-appendices-g-m.md` and `idea/part-09-appendices-a-f.md`), approval decisions D1–D10, open questions Q1–Q17, and architecture records in `docs/roadmap/part-06/` and `docs/architecture/`.

- Authoritative index: [`decisions/README.md`](decisions/README.md)
- Approval register: [`roadmap/part-04/APPROVAL_DECISION_REGISTER.md`](roadmap/part-04/APPROVAL_DECISION_REGISTER.md)

---

## 8. Implementation progression

Implementation tracks two lines:

1. **Central monolith (working prototype, Phases 0–11, Phase 12 in progress):** chat, model routing, voice, memory, document Q&A, web research, agents, tools, audit, backups, security controls, PWA.
2. **Modular ecosystem (partial):** contract v1.0.0, registry loader, token rotation/revocation, process startup helper, gateway scope checks, thin M12/E03 adapters; three independent module repositories exist (E03, M12, E11); E11 is standalone with no central adapter yet.

- Detail: [`07-implementation/README.md`](07-implementation/README.md)
- Only ledger: [`idea/part-06-implementation-plan.md`](01-idea-and-vision/idea/part-06-implementation-plan.md)
- Current verified status: [Root README §15](../README.md#15-current-development-status) and [2026-12-26 audit](reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md)

---

## 9. Module ecosystem

**28 module repositories** (11 E-series + 17 M-series) plus the central repository = 29 total. **Three exist:** E03, M12 and E11. **25 are proposed.** Every module has a dedicated file named after its planned repository in [`08-modules-and-integration/modules/`](08-modules-and-integration/modules/).

- Ecosystem overview and module index: [`08-modules-and-integration/README.md`](08-modules-and-integration/README.md)
- E-series catalog: [`architecture/EXISTING_MODULE_CATALOG.md`](architecture/EXISTING_MODULE_CATALOG.md)
- M-series catalog: [`architecture/SPECIALISED_MODULE_CATALOG.md`](architecture/SPECIALISED_MODULE_CATALOG.md)
- SentinelMind: specification only inside M14 (`modules/sentinelmind/`), not a separate repository.

---

## 10. Testing and evaluation

Testing uses pytest, ruff, mypy, Vitest, Playwright, GitHub Actions and per-module checks. Benchmarks and evaluation scripts live in `backend/scripts/` with raw data in `idea/benchmarks/`.

- Detail: [`09-testing-and-evaluation/README.md`](09-testing-and-evaluation/README.md)
- Benchmark index: [`research/BENCHMARK_INVENTORY.md`](research/BENCHMARK_INVENTORY.md)
- Latest verified results: [audit §10](reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md#10-testing-and-verification)

---

## 11. Security and reliability

Local-first defaults, bearer/device tokens, master-only token management, approvals bound to arguments, workspace confinement, command allow-list, untrusted-text fencing, taint rule, secret redaction, encrypted AES-256-GCM backups, kill switch, TLS/HSTS options.

- Detail: [`10-security-and-reliability/README.md`](10-security-and-reliability/README.md)
- Standards: [`architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md`](architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md), [`architecture/MODULE_SECURITY_STANDARD.md`](architecture/MODULE_SECURITY_STANDARD.md)
- Limits: single-user prototype; database file not encrypted at rest; not hardened for public internet exposure.

---

## 12. Release history

- `v0.1-prototype` — prototype tag of the central monorepo.
- Module repositories E03, M12 and E11 at `v0.1.0`, contract v1.0.0 (frozen 19 December 2026).
- Recent central commits: repository governance, module gateway scope checks, E03 audit wiring, README rewrite.
- Releases and current state: [`11-releases-and-current-state/README.md`](11-releases-and-current-state/README.md)

---

## 13. Current implementation state

**Verified on 2026-12-26 to 2026-12-27 (IST)** — see the [audit](reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md):

- Backend `tasks.py check`: 838 passed, 4 skipped (3 PostgreSQL, 1 symlink); ruff/format/mypy clean.
- E03 module: 115 passed; M12 module: 100 passed. E11 Stage C clean clone (2027-01-02): 21 passed.
- Frontend Vitest: 62 passed; build passed; Playwright: 24 passed, 2 skipped.
- Live checks that ran: local Ollama chat and embeddings, Piper/Whisper via voice API, real M12/E03 browser streams, local HTTPS/TLSv1.3.
- Not verified live: PostgreSQL in the last pass, cloud provider, physical phone, real mic/speaker hardware, GitHub-hosted CI runs.

**Short status:** central prototype works; modular platform is early and only partly integrated; 3 of 28 module repositories exist (E03, M12, E11); E11 is standalone and not yet connected to a central adapter; GraphRAG, SentinelMind code, Android companion and 25 repositories are not built.

---

## 14. Outstanding requirements and decisions

- A-series stabilisation tasks (check baseline, HSTS docs, research docs, documentation drift, PostgreSQL parity, security/E2E re-verification).
- Integration layer (built): live `config/modules.yaml`, health poller, on-demand scheduler, generic router and execute/status routes, registry API, circuit breaker.
- Central scoped-token enforcement for registry records and E03 env names are done; E03 adapter is in `skylar_api/adapters/llm.py`. Central chat uses E03 when `USE_MODULE_LLM=1` and `SKYLAR_NETWORK_ALLOWED=1`; parity checks remain before making it the default.
- Submodule registration for E03, M12 and E11 is done (`.gitmodules`; pinned commits in `MODULE_REPOSITORY_PLAN.md` §11). E11 needs a central adapter and registry record before it is enabled.
- Android companion (Phase 12.7) and Gate 12 real-phone check.
- See [`decisions/README.md`](decisions/README.md) and [`12-roadmap-and-evolution/README.md`](12-roadmap-and-evolution/README.md).

---

## 15. Deferred capabilities

- pgvector / vector database — deferred until 1,000 rows or 100 ms p95 (ADR-015/027).
- Figma avatar artwork (6B.1–6B.7) — optional; code-drawn avatar accepted (Q15).
- Wake word (Phase 6.8) — optional, unbuilt.
- Gmail/Google app linking — not built.
- Containers/Kubernetes — out of scope by design (ADR-017).
- Optional hosted observability stack, MCP integration (off by default).

---

## 16. Future roadmap

- **Waves 0–4** for the modular ecosystem (Wave 0 foundation built; Wave 1A partial: M12 MVP, E03; Wave 1B–4 mostly proposed).
- **Central increments C1–C3**: integration layer completion, scheduler/resource mutex, multi-module routing.
- **Phase 12 completion**: Android companion and real-phone Gate 12.
- **Long-term modules**: E08 extraction; E11 central integration (standalone repo exists); then remaining M-series modules; SentinelMind inside M14; GraphRAG inside M03.

- Detail: [`12-roadmap-and-evolution/README.md`](12-roadmap-and-evolution/README.md)
- Final planning package: [`roadmap/part-10/README.md`](roadmap/part-10/README.md)

---

*Central knowledge map, created 2026-12-27. For the full migration record see [`MIGRATION_REGISTER.md`](MIGRATION_REGISTER.md) and the dated report [`reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md`](reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md).*
