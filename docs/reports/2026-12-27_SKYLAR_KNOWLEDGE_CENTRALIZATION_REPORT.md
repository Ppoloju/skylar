# SKYLAR — Knowledge Centralization, Documentation Restructuring, Module Catalogue and Legacy Cleanup Report

**Date:** 2026-12-27
**Type:** Complete repository-wide knowledge audit, restructuring report and implementation status report (the single new report for this pass).
**Baseline:** `Ppoloju/skylar`, branch `main`, HEAD `9db8d86` (`Rewrite root README for general readers`).
**Scope:** Entire central repository (root, `idea/`, `docs/`, `backend/`, `frontend/`, `modules/`, `config/`, `scripts/`, `setup/`, `templates/`, `contracts/`), both nested module repositories (read-only), documentation architecture, module catalogue and governance.
**Protection:** `idea/` original records, application source, runtime configuration, APIs, tests, dependencies and the two nested module repositories were not modified. No `.gitmodules` was added. No push was done.
**Evidence rule:** A capability is called `Implemented` only when the prior verified audit or live repository evidence supports it. Planned scope is never stated as implemented.

---

## 1. Initial repository baseline

| Item | Observed state |
|---|---|
| Branch / HEAD | `main` @ `9db8d86` (`Rewrite root README for general readers`) |
| Tracked working tree | Clean |
| Untracked files | `modules/skylar-module-llm/`, `modules/skylar-module-software-engineering/` (nested independent Git repositories) |
| Central remote | `origin https://github.com/Ppoloju/skylar.git` |
| Nested repositories | E03 `modules/skylar-module-llm` (branch `main`, HEAD `3055dfc`, clean, remote `Ppoloju/skylar-module-llm`); M12 `modules/skylar-module-software-engineering` (branch `main`, HEAD `a265098`, clean, remote `Ppoloju/skylar-module-software-engineering`) |
| Git submodules | None: no `.gitmodules` |
| Recent history | `9db8d86` README rewrite; `f368f49` governance checks; `9459f61` gateway scope checks; `e627633` complete repository audit; `1b9c319` move rules to CONTRIBUTING.md |
| Tags | `v0.1-prototype` |
| `idea/` | Original specification, read-only; `part-06-implementation-plan.md` remains the only ledger |

No rebase, reset, force-checkout, force-push or branch change was used. Only documentation files were added or edited.

---

## 2. Complete original documentation inventory

The full source-to-destination mapping is in [`docs/MIGRATION_REGISTER.md`](../MIGRATION_REGISTER.md): **319 Markdown knowledge-bearing files** mapped, each with category, disposition, canonical destination and notes.

| Group | Files (approx.) | Classification | Disposition |
|---|---:|---|---|
| `idea/` | 12 (README + 10 parts + benchmarks README) | Original source record | Retained unchanged (protected) |
| `docs/architecture/` | 21 | Active canonical detail | Retained in place, owned via Lifecycle stages 05/06/08/10 |
| `docs/research/` | 38 | Supporting technical documentation | Retained in place, owned via stage 02 |
| `docs/roadmap/part-04/`, `part-10/` | 32 | Supporting/active planning | Retained in place, owned via stages 04/12 |
| `docs/roadmap/part-05/` … `part-09/` | 64 | Historical records | Archived (in place) via archive guide |
| `docs/reports/` | 30 (Part 1–10, final-project-audit, post-part-10, audit, index) | Historical evidence | Retained as dated evidence (this report adds one more) |
| `docs/SKYLAR_MASTER_BLUEPRINT.md` | 1 | Supporting summary | Retained; central map is `docs/PROJECT_KNOWLEDGE.md` |
| Root `README.md`, `CONTRIBUTING.md` | 2 | Active canonical | Updated |
| `docs/README.md` | 1 | Active canonical | Rewritten as central index |
| New lifecycle + module + governance files | 46 | Active canonical | Created 2026-12-27 |

Disposition counts from the register: Retain 177, Retain (historical) 30, Archive (in place) 64, New 45, Updated 2, Rewritten/Consolidated 1 (totals include new files created in this pass).

Additional documentation-bearing files inspected outside `docs/`: `modules/README.md`, `modules/sentinelmind/*` (spec), `modules/skylar-module-llm/*` and `modules/skylar-module-software-engineering/*` (read-only), `setup/*`, `config/README.md`, `contracts/modules/v1/CONTRACT.md` and `egress_policy.md`, `templates/*`, `backend/prompts/*`, `backend/agents/*/AGENTS.md`, `backend/skills/*`, `backend/tests/fixtures/*/README.md`.

Missing documentation identified: no module-level per-module specification file existed (now created for all 29); no single central knowledge map existed (now created); no documentation standard or migration register existed (now created).

---

## 3. Complete `idea/` inventory (original idea phase)

| File | Main topic | Class | Disposition |
|---|---|---|---|
| `idea/README.md` | Specification index, reading guide, scope vocabulary | Original record | Retain unchanged |
| `idea/part-01-vision.md` | Vision, R01–R38 requirements, decisions | Original record | Retain unchanged |
| `idea/part-02-machine-and-tokens.md` | Laptop profile, workspace, tokens | Original record | Retain unchanged |
| `idea/part-03-voice-models-brain-tutor.md` | Voice, models, brain, tutor | Original record | Retain unchanged |
| `idea/part-04-apps-agents-security-avatar.md` | Apps, agents, security, avatar | Original record | Retain unchanged |
| `idea/part-05-repository-and-setup.md` | Repository, module rules, setup, module-division addendum | Original record | Retain unchanged |
| `idea/part-06-implementation-plan.md` | Phase plan and **only implementation ledger** | Original record / ledger | Retain unchanged |
| `idea/part-07-costs-data-tooling-risks.md` | Costs, data stores, tooling, risks | Original record | Retain unchanged |
| `idea/part-08-time-and-profile.md` | Schedule, profile, T1–T6 token track | Original record | Retain unchanged |
| `idea/part-09-appendices-a-f.md` | SentinelMind, original vision, chat history, architecture, scope, security, ADR-001–018 log | Original record | Retain unchanged |
| `idea/part-10-appendices-g-m.md` | Tool audit, task board, avatar, ADR-019–027 log, environment, benchmarks, reference notes | Original record | Retain unchanged |
| `idea/benchmarks/README.md` + 6 JSON files | Raw measured benchmark data | Supporting evidence | Retain unchanged |

**Preserved:** original vision, problem statement, feature ideas, research, requirements, architectural concepts, rejected/deferred ideas, milestones, ledger. **Not rewritten** to match current implementation. The `idea/` folder was not physically reorganized to avoid breaking internal links and to protect the original records. Earlier changes recorded in `idea/README.md` (2 Dec 2026 ten-part split; `idea/research.md` retired then; 17 Dec scope addendum) remain part of its history.

---

## 4. Final documentation architecture

```text
SKYLAR/
├── README.md                         # concise introduction
├── CONTRIBUTING.md                   # rules + documentation workflow
├── docs/
│   ├── README.md                     # central documentation index
│   ├── PROJECT_KNOWLEDGE.md          # central knowledge map
│   ├── DOCUMENTATION_STANDARD.md     # permanent governance
│   ├── MIGRATION_REGISTER.md         # complete source-to-destination mapping
│   ├── 01-idea-and-vision/README.md
│   ├── 02-research-and-discovery/README.md
│   ├── 03-requirements-and-scope/README.md
│   ├── 04-planning-and-feasibility/README.md
│   ├── 05-system-architecture/README.md
│   ├── 06-engineering-and-design/README.md
│   ├── 07-implementation/README.md
│   ├── 08-modules-and-integration/
│   │   ├── README.md                 # module ecosystem + index
│   │   └── modules/                  # 29 files, one per repository name
│   ├── 09-testing-and-evaluation/README.md
│   ├── 10-security-and-reliability/README.md
│   ├── 11-releases-and-current-state/README.md
│   ├── 12-roadmap-and-evolution/README.md
│   ├── decisions/README.md
│   ├── archive/README.md
│   ├── architecture/  research/  roadmap/  reports/   # detailed existing records retained
├── idea/                             # protected original specification
├── backend/ frontend/ modules/ config/ scripts/ contracts/ setup/ templates/
```

Design choice: each lifecycle stage has **one canonical README** that states purpose, authoritative links and status. Detailed previously-existing documents stay in their original folders (to keep 1,300+ internal links valid) and are owned through the lifecycle stage that links them. No duplicate master specification was created; `docs/PROJECT_KNOWLEDGE.md` is a map, not a copy.

---

## 5. Files retained

All existing detailed documents were retained. Key retained-and-indexed items: `docs/architecture/` (21), `docs/research/` (38), `docs/roadmap/part-04` and `part-10` active planning records, `docs/reports/` dated evidence, `docs/SKYLAR_MASTER_BLUEPRINT.md`, `idea/` (12), module READMEs and docs, `setup/`, `config/README.md`, `contracts/`. None was deleted.

## 6. Files moved

**None physically moved** in this pass. Logical ownership was centralized through the new lifecycle index, `docs/PROJECT_KNOWLEDGE.md` and the migration register. Reason: moving ~190 linked files would break references and risk information loss; the required centralization, ownership and traceability are achieved without physical relocation.

## 7. Files consolidated

New consolidated/connecting documents created from existing knowledge (no detail lost): `docs/README.md` (index), `docs/PROJECT_KNOWLEDGE.md` (lifecycle narrative map), twelve stage READMEs, `docs/decisions/README.md` (ADR + D/Q index), `docs/archive/README.md`, `docs/DOCUMENTATION_STANDARD.md`, `docs/MIGRATION_REGISTER.md`, and 29 module files. Root `README.md` §17, `CONTRIBUTING.md` and `docs/reports/README.md` were updated.

## 8. Files archived

Historical roadmap workflow packages (`docs/roadmap/part-05` to `part-09`) and dated reports remain as historical records, now explicitly classified as archive/historical through `docs/archive/README.md` and the migration register. No file was moved into an archive folder; the archive guide maps them.

## 9. Files retired and reasons

**None in this pass.** Earlier retirements, preserved in Git history and prior reports: `docs/archive/reports/part-11/` removed 2026-12-27 (duplicated `final-project-audit/`, unique facts consolidated into the 2026-12-26 audit; recoverable at `1b9c319`); `idea/research.md` retired 2026-12-02 (content moved to Part 8; data kept in `idea/benchmarks/`).

## 10. Complete source-to-destination mapping

See [`docs/MIGRATION_REGISTER.md`](../MIGRATION_REGISTER.md) — table of all 319 Markdown files with original path, category, disposition, canonical destination and notes.

---

## 11. Original ideas preserved

All original ideas remain accessible in `idea/`. Never-implemented and deferred ideas are represented: GraphRAG (M03), SentinelMind (inside M14), Android companion and real-phone Gate 12, Gmail/Google app linking, wake word, Figma avatar artwork, pgvector (deferred), MCP (optional/off). The original vision, R01–R38 requirements, feasibility notes, rejected alternatives (containers/Kubernetes, paid APIs) and ADR log are intact.

## 12. Research and requirements preserved

- Research: all branches A–H, reference-repository catalogue, module research profiles, source register, risk register, technology decision matrix, resource feasibility, benchmark inventory — all retained and linked from stage 02.
- Requirements: R01–R38 in `idea/part-01`, phase ledger in `idea/part-06`, derived per-module requirements in module files and roadmaps, user decisions D1–D10 and Q1–Q17 via `decisions/README.md`.
- Scope conflict recorded: the 17 Dec addendum in `idea/part-05` uses older E/M titles that conflict with the canonical catalogs. Both are preserved; canonical module files use catalog/registry titles; the discrepancy is recorded in stage 03 and this report.

## 13. Architecture and implementation history preserved

Central monolith architecture, package boundaries, contract v1.0.0, registry/token design, integration strategy, Wave 0 record, engineering standards, Part 1–10 planning/report history, phase ledger, audit evidence and commit progression are all preserved and connected through stages 05, 06, 07, 11 and `docs/roadmap/` / `docs/reports/`.

## 14. Module documentation preserved

All existing E03 and M12 specifications and independent repository boundaries are preserved; nested repositories were read only and not modified. SentinelMind specification stays in `modules/sentinelmind/`. Proposed modules are never shown as implemented. Per-module requirement to create one file named after the planned repository is met: 29 files in `docs/08-modules-and-integration/modules/`.

### 14a. E-series and M-series explanation

The SKYLAR plan contains **28 module boundaries: 11 E-series and 17 M-series**, plus the central `skylar` repository = **29 repositories total**. They are intended to become independently maintained `skylar-module-*` repositories, separate from external reference repositories.

**E-series (E01–E11) — existing capability boundaries extracted from the central platform:**

| ID | Module | Planned repository | Status |
|---|---|---|---|
| E01 | Chat and Conversation Intelligence | `skylar-module-chat` | Central implemented; repo proposed |
| E02 | AI Agent Orchestration and Routing | `skylar-module-agent-orchestration` | Central implemented; repo proposed |
| E03 | Local LLM and Model Management | `skylar-module-llm` | **Implemented** standalone repo + thin adapter |
| E04 | Memory and Knowledge Intelligence | `skylar-module-memory` | Central implemented; repo proposed |
| E05 | Document Intelligence and RAG | `skylar-module-rag` | Central implemented; repo proposed |
| E06 | Voice Intelligence | `skylar-module-voice` | Central implemented; repo proposed |
| E07 | Tool Execution and Permission Management | `skylar-module-tools` | Central implemented; repo proposed |
| E08 | AI Evaluation and Observability | `skylar-module-evaluation` | Central scripts implemented; repo proposed |
| E09 | Security, Privacy and Audit Intelligence | `skylar-module-security` | Central enforced; stays central longer |
| E10 | Data Management and Persistence | `skylar-module-data` | Central implemented; stays central longer |
| E11 | Web Research and Verification | `skylar-module-research` | Central wired; repo proposed |

**M-series (M01–M17) — new specialised intelligence and engineering modules:**

| ID | Module | Planned repository | Status |
|---|---|---|---|
| M01 | Hardware-Aware AI Model Optimisation and Token Economy | `skylar-module-llm-optimisation` | Proposed |
| M02 | AI Agent Evaluation and Observability | `skylar-module-agent-evaluation` | Proposed |
| M03 | Adaptive Memory and GraphRAG Intelligence | `skylar-module-adaptive-memory` | Proposed (GraphRAG not built) |
| M04 | Multimodal AI and Cross-Modal Retrieval | `skylar-module-multimodal` | Proposed |
| M05 | Privacy-Preserving Federated Learning | `skylar-module-federated-learning` | Proposed |
| M06 | Industrial Anomaly Detection and Defect Intelligence | `skylar-module-industrial-anomaly` | Proposed |
| M07 | Multilingual NLP and Indian Language Intelligence | `skylar-module-multilingual-nlp` | Proposed |
| M08 | Automated ML and MLOps Intelligence | `skylar-module-mlops` | Proposed |
| M09 | Explainable and Trustworthy AI | `skylar-module-explainable-ai` | Proposed |
| M10 | Reinforcement Learning Decision Intelligence | `skylar-module-rl-decision` | Proposed |
| M11 | LLM Benchmarking and Prompt Evaluation | `skylar-module-llm-benchmarking` | Proposed |
| M12 | Software Engineering Intelligence (DevPilot) | `skylar-module-software-engineering` | **Implemented** standalone repo + thin adapter |
| M13 | Cloud and DevOps Intelligence | `skylar-module-cloud-devops` | Proposed |
| M14 | Intelligent Vulnerability Assessment and Security Compliance (SentinelMind) | `skylar-module-security-compliance` | Proposed; SentinelMind spec only |
| M15 | AI Agent Security Testing and Protection Framework | `skylar-module-agent-security` | Proposed |
| M16 | Multi-Environment Intelligent Video Analytics and Event Intelligence | `skylar-module-video-intelligence` | Proposed |
| M17 | LLM-Augmented Reinforcement Learning for Product Recommendation | `skylar-module-recommendation-rl` | Proposed |

**Clarifications:** E01 and E02 in the module catalogue are **not** the two capstone project ideas described earlier; those capstone ideas are separate project concepts. **M13 is confirmed as Cloud and DevOps Intelligence** (not "not confirmed") by the canonical catalog and registry. SentinelMind is not an 18th module: it is a mock-only research subproject inside M14. DevPilot is not a separate module: it is the implemented read-only subsystem inside M12. `idea/part-05`'s older addendum uses different titles (see §12 conflict note).

**Per-module files (29):** `skylar.md`, `skylar-module-chat.md`, `skylar-module-agent-orchestration.md`, `skylar-module-llm.md`, `skylar-module-memory.md`, `skylar-module-rag.md`, `skylar-module-voice.md`, `skylar-module-tools.md`, `skylar-module-evaluation.md`, `skylar-module-security.md`, `skylar-module-data.md`, `skylar-module-research.md`, `skylar-module-llm-optimisation.md`, `skylar-module-agent-evaluation.md`, `skylar-module-adaptive-memory.md`, `skylar-module-multimodal.md`, `skylar-module-federated-learning.md`, `skylar-module-industrial-anomaly.md`, `skylar-module-multilingual-nlp.md`, `skylar-module-mlops.md`, `skylar-module-explainable-ai.md`, `skylar-module-rl-decision.md`, `skylar-module-llm-benchmarking.md`, `skylar-module-software-engineering.md`, `skylar-module-cloud-devops.md`, `skylar-module-security-compliance.md`, `skylar-module-agent-security.md`, `skylar-module-video-intelligence.md`, `skylar-module-recommendation-rl.md` — all under `docs/08-modules-and-integration/modules/`.

## 15. Traceability established

`idea/` (IDEA/REQ) → stage 02 (RESEARCH branches) → stage 03 (REQ/scope) → stage 04 (ROADMAP/waves) → stage 05 (ARCH) → `decisions/` (ADR/D/Q) → stage 07 (IMP/ledger) → stage 08 (MOD/IMP) → stage 09 (TEST) → stage 11 (current state) → stage 12 (roadmap). Identifiers preserved: R01–R38, ADR-001–027, D1–D10, Q1–Q17, E01–E11, M01–M17, A1–A9, C1–C3. Unknown per-idea research IDs and per-module requirement IDs are explicitly marked unresolved; no relationship was invented.

## 16. Duplicate information consolidated

Redundant statements about tests, module status, research wiring, contract state and documentation navigation were consolidated into the central index, knowledge map and stage pages while keeping the detail in one owner per subject. Known conflicting statements (module titles, module count wording, research wiring, A1 status, SentinelMind boundary) are recorded with resolution notes rather than silently overwritten. Historical documents were not rewritten.

## 17. Outstanding documentation gaps

- `idea/part-05` module-division titles conflict with canonical catalogs; left as original record, resolution recorded.
- Per-module `REQ-###`, `RESEARCH-###`, `IMP-###`, `TEST-###` identifiers were not present historically; only existing IDs are used.
- E03 adapter environment names are already listed in `backend/.env.example` (USE_MODULE_LLM, SKYLAR_MODULE_LLM_URL/TOKEN/DATA_DIR); only timeout/retry settings are not separately exposed (code finding, not changed here).
- No module code exists for 26 planned repositories; their verification status is "not implemented".
- GitHub-hosted CI results were not observed.

---

## 18. Implemented versus to-be-implemented (complete summary)

### Implemented (verified evidence from the 2026-12-26/27 audit; no code changed in this pass)

- Central FastAPI service and React/TypeScript web app; SSE streaming chat with stop and history; context summaries; model selection.
- Model routing and providers: fake, optional Ollama, optional cloud with budget guard.
- Voice: faster-whisper STT, Piper TTS (separate-process licence boundary); live checks ran in the improvement pass.
- Scoped memory, hybrid BM25 + dense retrieval (RRF), review workflow, edit/delete/export.
- PDF/DOCX text-layer document Q&A with citations.
- Web research pipeline, `/api/research`, Research mode; SearXNG default with DuckDuckGo fallback; bounded fetch; claim verification; cache.
- Five agents, task board, coordinator routing, budgets, taint checks, run records.
- Tool registry and built-in tools with argument-bound single-use approvals, command allow-list, workspace confinement, audit trail.
- Security controls: bearer/device tokens, kill switch, headers, rate/size limits, untrusted-text fencing, secret redaction, TLS settings, HSTS with TLS.
- Audit log/export, AES-256-GCM encrypted backups, export/delete, kill switch, PWA app shell.
- Evaluation and benchmark scripts, run telemetry; raw benchmarks in `idea/benchmarks/`.
- Module HTTP contract v1.0.0 (schemas, fixtures, contract test kit) frozen 19 Dec 2026.
- Central hash-only registry loader/validation, module process start/stop helper, token rotation/revocation/audit, gateway scope checks for enabled registry records, typed M12/E03 settings, E03 audit wiring.
- E03 `skylar-module-llm` v0.1.0: independent repo, 113 tests, health/capabilities/stream/routing/embeddings/batch/reset, prompt guard, scoped tokens, encrypted task store option.
- M12 `skylar-module-software-engineering` v0.1.0: independent repo, 100 tests, DevPilot read-only MVP (static repo scans, Git facts, dependency/config/shell/container checks, advisory checks, redaction, reports JSON/Markdown/SARIF, compare, `repo.next`, session analysis, static `contract.check`, optional adapters).
- Central thin adapters/routes/UI for M12 and E03 behind default-off flags; module token API and Modules view.
- Documentation system: central knowledge map, lifecycle index, 29 module specifications, documentation standard, migration register, updated README/CONTRIBUTING.

### Partially implemented

- Central module integration: registry loader/process/token pieces exist; no live `config/modules.yaml`, no health poller, no on-demand scheduler, no generic capability router, no registry API, no circuit breaker, no cross-module export/delete. Central scoped-token enforcement applies only when an enabled registry record exists. Central chat still uses `packages/llm` rather than E03. E03 adapter lives in `backend/api/skylar_api/adapters/llm.py`.
- Module governance: E03 and M12 exist as untracked nested repositories; submodule registration is proposed and awaits approval.
- Some live checks not repeated: PostgreSQL in the last pass, cloud provider, physical phone, real microphone/speaker hardware.

### To be implemented (planned/proposed, not built)

- Live `config/modules.yaml` workflow; health poller; on-demand start/idle stop; resource mutex; generic router; registry API; circuit breaker; cross-module export/delete (central increments C1–C3).
- LLM boundary decision and parity tests (central still uses `packages/llm`; E03 adapter is at `backend/api/skylar_api/adapters/llm.py`).
- Submodule registration for E03 and M12 (approval needed).
- E08 evaluation extraction; E11 `skylar-module-research` repository; E01, E02, E04, E05, E06, E07, E09, E10 independent repositories (extraction/staged).
- All other 16 specialised modules: M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11, M13, M14, M15, M16, M17 repositories and code.
- GraphRAG inside M03; runnable SentinelMind inside M14 (mock-only rules); DevPilot roadmap breadth (not all 18 planned areas, basic symbol extraction only for several languages, no full JS/TS AST).
- Android companion (Phase 12.7) and Gate 12 real-phone check.
- Gmail/Google app linking.
- Optional deferred items: pgvector (reopen at 1,000 rows or 100 ms p95), Figma avatar artwork, wake word, MCP integration (off by default).

---

## 19. Verification results and protected-directory integrity

| Check | Result |
|---|---|
| Markdown link check across `docs/`, `idea/`, root and `modules/README.md` | Re-run 2026-12-27: 1,581 relative links checked, 3 broken links, all in protected `idea/part-02-machine-and-tokens.md` (PowerShell `$_` code text, false positives). |
| `idea/` integrity | `git status -- idea` shows no changes |
| Nested module repositories | `git -C modules/skylar-module-llm status` clean; `git -C modules/skylar-module-software-engineering status` clean; no file modified; no `.gitmodules` added |
| Application source / tests / config / dependencies | No changes |
| `git diff --check` | Passed (see §20) |
| Module files created | 29 of 29 |
| Migration register rows | 319 Markdown files mapped |

Protected boundaries held: original idea-phase records preserved completely; project ledger untouched; original records not rewritten; E03 and M12 repositories untouched; no submodule registered; no branch reset or force-push; no files staged outside this documentation change.

## 20. Final Git changes and repository state

Documentation-only changes, committed locally in logical commits after this report was written (no push):

- **New:** `docs/PROJECT_KNOWLEDGE.md`, `docs/DOCUMENTATION_STANDARD.md`, `docs/MIGRATION_REGISTER.md`, `docs/reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md`, lifecycle folders `docs/01-idea-and-vision/` through `docs/12-roadmap-and-evolution/` (one README each), `docs/decisions/README.md`, `docs/archive/README.md`, 29 files under `docs/08-modules-and-integration/modules/`.
- **Modified:** `README.md` (§17 documentation links), `CONTRIBUTING.md` (documentation workflow and layout), `docs/README.md` (central index), `docs/reports/README.md` (report index).
- **Untouched:** `idea/`, application code, tests, dependencies, lockfiles, configuration, module repositories, Git history of nested repos.
- **Pre-existing untracked directories remain:** `modules/skylar-module-llm/`, `modules/skylar-module-software-engineering/` (not staged).

No commit was pushed. No information was deleted.

---

*End of report. Central entry point: [`docs/PROJECT_KNOWLEDGE.md`](../PROJECT_KNOWLEDGE.md). Migration record: [`docs/MIGRATION_REGISTER.md`](../MIGRATION_REGISTER.md).*
