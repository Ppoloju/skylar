# SKYLAR Master Development — Part 4: Implementation Roadmap, Dependencies and Feasibility

**Date:** 2026-12-16
**Status:** **Planning and architecture-delivery stage only. No implementation, repository creation, code extraction, ledger edit or commit has been performed.**
**Authoritative scope source:** [`idea/README.md`](../../01-idea-and-vision/idea/README.md)
**Only official implementation ledger:** [`idea/part-06-implementation-plan.md`](../../01-idea-and-vision/idea/part-06-implementation-plan.md) (unchanged)

---

## Purpose

Part 4 transforms the Part 1 audit, Part 2 modular architecture (`docs/architecture/`), Part 3 technical research (`docs/research/`), and the verified current repository state (`main` @ `72edc70`) into an executable, dependency-aware, ₹0/month implementation roadmap for:

1. **Roadmap A — Existing SKYLAR Stabilisation:** Restoring the prescribed quality gate, resolving documentation drift, deciding research wiring, and honestly closing Phase 6B and Phase 12 gates without discarding uncommitted work.
2. **Roadmap B — Modular Ecosystem Development:** Staged extraction of existing boundaries (`E01–E11`) and development of the proposed specialised modules (`M01–M17`), plus central platform evolution (`skylar`), DevPilot inside `M12`, and SentinelMind inside `M14`.

---

## Document index (`docs/roadmap/part-04/`)

| # | Document | Purpose |
|---:|---|---|
| 1 | [README.md](README.md) | This Part 4 index, reading guide, and placement note |
| 2 | [CURRENT_PROJECT_BASELINE.md](CURRENT_PROJECT_BASELINE.md) | Current verified starting condition (table across 14 areas, evidence classification, working-tree inventory) |
| 3 | [EXISTING_SKYLAR_STABILISATION_ROADMAP.md](EXISTING_SKYLAR_STABILISATION_ROADMAP.md) | Roadmap A: existing application stabilisation, Phase 6B/12 closure, and interaction with Roadmap B |
| 4 | [MASTER_IMPLEMENTATION_ROADMAP.md](MASTER_IMPLEMENTATION_ROADMAP.md) | Dual-track strategy (Roadmap A + Roadmap B), repository count evaluation (28+1=29), staged creation, and execution rules |
| 5 | [MODULE_BY_MODULE_ROADMAP.md](MODULE_BY_MODULE_ROADMAP.md) | All 28 module execution profiles (`E01–E11`, `M01–M17`) with all 32 required fields + module repository standard |
| 6 | [DEPENDENCY_AND_CRITICAL_PATH.md](DEPENDENCY_AND_CRITICAL_PATH.md) | 10 dependency types, full 28-module dependency matrix, critical path, Mermaid graph, and overlap ownership |
| 7 | [DEVELOPMENT_WAVES_AND_MILESTONES.md](DEVELOPMENT_WAVES_AND_MILESTONES.md) | Waves 0–4 sequencing, work packages, Stage A–F gates, ledger alignment, and Wave 1A evaluation |
| 8 | [STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md](STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md) | Standalone-first execution model, central integration model, and 5-layer contract/compatibility policy |
| 9 | [CENTRAL_SKYLAR_PLATFORM_ROADMAP.md](CENTRAL_SKYLAR_PLATFORM_ROADMAP.md) | Central `skylar` evolution across 21 platform capabilities (existing vs needed, now vs later, boundaries) |
| 10 | [ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md](ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md) | Wave 0 deliverables (20 foundation items), approval split, contract additions, and verification templates |
| 11 | [AI_DEVELOPMENT_TOOL_ALLOCATION.md](AI_DEVELOPMENT_TOOL_ALLOCATION.md) | High-level allocation and conflict-prevention design for the 6 fixed tools (Freebuff, Devin, Copilot, Codespaces, Antigravity, Jules) |
| 12 | [DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md](DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md) | DevPilot inside `M12`: 18 capabilities, 5 evidence levels, read-only guardrails, and 6-tool support |
| 13 | [SECURITY_AND_QUALITY_GATES.md](SECURITY_AND_QUALITY_GATES.md) | 21 security controls, E09/M14/M15 split, ASVS/AISVS/OWASP 2026 baseline, and module/central gates |
| 14 | [TECHNOLOGY_LICENCE_AND_RESOURCE_PLAN.md](TECHNOLOGY_LICENCE_AND_RESOURCE_PLAN.md) | Tech stacks, dependency/licence audit, hardware baseline, ₹0/month workflow, and per-wave resource table |
| 15 | [EFFORT_ESTIMATES_AND_TIMELINE.md](EFFORT_ESTIMATES_AND_TIMELINE.md) | Module/wave/integration estimates, Part 3 arithmetic evaluation, milestones, and 3 scenarios |
| 16 | [APPROVAL_DECISION_REGISTER.md](APPROVAL_DECISION_REGISTER.md) | Full review of D1–D10, Q1–Q12, and new Part 4 questions (Q13–Q17); all unapproved decisions left pending |
| 17 | [ROADMAP_RISK_REGISTER.md](ROADMAP_RISK_REGISTER.md) | 18-item Part 4 risk register with probability, impact, triggers, mitigations, contingencies, and closure evidence |
| 18 | [PART_04_FINAL_REPORT.md](../../archive/reports/part-04/PART_04_FINAL_REPORT.md) | Consolidated Part 4 Final Report (Sections A–M) — placed in `docs/archive/reports/part-04/` per Section 19 to avoid duplicate final reports |

### Placement Note (Item 18)

Per the Part 4 deliverable instructions, the consolidated final report (`PART_04_FINAL_REPORT.md`) is stored in a single canonical location at [`docs/archive/reports/part-04/PART_04_FINAL_REPORT.md`](../../archive/reports/part-04/PART_04_FINAL_REPORT.md) rather than duplicated inside `docs/roadmap/part-04/`. **Part 6 update:** all part reports now use the canonical `docs/reports/part-NN/PART_NN_FINAL_REPORT.md` layout — Parts 1–3 were moved into `docs/archive/reports/part-01/`, `part-02/` and `part-03/` (content unchanged); links updated.

---

## Non-Negotiable Constraints Preserved

1. **No implementation performed:** Zero source code, tests, dependencies, migrations, configs, ADRs, or ledger statuses were modified. Zero repositories were created. Zero commits were made.
2. **Scope & Ledger Authority:** `idea/` remains the scope source of truth; [`idea/part-06-implementation-plan.md`](../../01-idea-and-vision/idea/part-06-implementation-plan.md) remains the sole implementation-status ledger.
3. **Uncommitted User Work Preserved:** Modified `idea/benchmarks/agent_eval_llama3.2_1b.json`, modified `idea/part-10-appendices-g-m.md` (ADR-019..026), and untracked `backend/logs/`, `backend/scripts/eval/memories.json`, `backend/scripts/eval_memory.py`, `backend/scripts/model_compare.py`, and `idea/benchmarks/model_compare.json` were inspected only and left untouched.
4. **Hardware & Budget Ceiling:** ₹0/month recurring infrastructure budget; Dell Vostro 14-3468 baseline (Intel Core i3-7100U 2 cores / 4 threads, 16 GB RAM, Intel HD 620, no CUDA, Windows 11, native process per ADR-009/ADR-017).
5. **SentinelMind & DevPilot Boundaries:** SentinelMind remains a mock-only, public/synthetic-data subproject inside `M14` (`sentinelmind/`); DevPilot remains a read-only subsystem inside `M12` (`Option B`, pending D4 approval).
