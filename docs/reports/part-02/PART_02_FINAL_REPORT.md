Part 2 is complete. I created the proposed architecture set in `docs/architecture/` and added ADR-019 to ADR-026 to the existing ADR log. I did not change application code, source files, the Phase ledger, or Git history. No repositories were created.

Checks run: all 14 architecture files exist, no placeholder text remains, the repository plan has 11 existing and 17 specialised module repositories, and ADR-019 to ADR-026 appear in the ADR log. Runtime tests were not needed because only documentation changed.

## A. Architecture condition

**Designed architecture**
- Central `skylar` platform is the orchestrator, UI, policy gateway and audit owner.
- Existing capabilities become independent module repositories E01–E11.
- Seventeen new specialised modules M01–M17 each get an independent repository.
- Modules communicate through a versioned HTTP contract with health, capabilities, execute, status and cancel endpoints.
- Modules run standalone and never read the central vault, database or secrets directly.

**How it builds on existing SKYLAR**
- The current modular monolith, FastAPI backend, React page, agents, memory, RAG, voice, tools, evaluation, security controls and database stay as the foundation.
- Existing package boundaries and tests are the starting point.
- Stage B–E describe extraction, verification, integration and the final ecosystem.

**Unchanged**
- `idea/part-06-implementation-plan.md` remains the only implementation ledger.
- Existing specifications, ADRs, security rules, permissions, approvals, kill switch and untrusted-content rules remain in force.
- No current functionality is removed or rewritten.

**Needs approval**
- Proposed existing module count: 11, not 10. The audit found a separate implemented `research` package, so E11 Web Research and Verification is proposed as a new existing module.
- Total proposed count: 28 module repositories plus central `skylar` = 29 repositories.
- SentinelMind stays inside M14 as a mock-only subproject.
- API contract, registry, extraction order and repository names need approval.

## B. Existing module separation

| ID / repository | Current function and extraction | Remaining work | Standalone feasibility | Dependencies | Complexity |
|---|---|---|---|---|---|
| **E01 `skylar-module-chat`** | Conversations, messages, streaming, context and summaries. Extract chat service, context builder and conversation data. Keep chat UI and gateway auth central. | Split routes from `main.py`; add store adapter; standalone server. | Not yet | E03; optional E04, E05, E02 | Medium |
| **E02 `skylar-module-agent-orchestration`** | Agent loop, registry, skills, coordinator, task board, runs and budgets. Extract orchestration rules. Keep agent UI and central scheduling. | Add store and tool-gate ports; extract task/run routes. | Not yet | E03, E07; optional E04, E09 | Medium–High |
| **E03 `skylar-module-llm`** | Providers, router, fallback, retry, budget and model selection. Move embedding adapters behind E03. Keep keys and cloud policy central. | Add HTTP wrapper, usage callback and shared embedding interface. | Partly | None core | Medium |
| **E04 `skylar-module-memory`** | Scoped memory, hybrid retrieval, review, expiry and export. Extract memory service and ranking. Keep review UI central. | Split `memory` package from document code; add store port. | Not yet | E03; optional E10 | Medium |
| **E05 `skylar-module-rag`** | PDF/DOCX ingestion, chunks, embeddings, retrieval and citations. Keep upload UI and central limits. | Separate `documents.py`; parser/embedder ports; standalone store. | Not yet | E03; optional E10, E04 | Medium–High |
| **E06 `skylar-module-voice`** | Whisper STT, Piper TTS, resident worker and audio interfaces. Extract voice package. Keep microphone/playback UI central. | Add standalone API, config and fake-engine demo. | Partly | None core | Low–Medium |
| **E07 `skylar-module-tools`** | Tool registry, built-in tools, workspace confinement, permission gate and approvals. Keep approval UI and central policy gate. | Add approval/audit ports; extract routes; standalone store. | Not yet | E09; optional E11 | Medium–High |
| **E08 `skylar-module-evaluation`** | Evaluation scripts for agents, memory, retrieval, voice, prompts and tokens. Keep product run/activity views central. | Fix lint/format in untracked scripts; package runner and HTTP/CLI contract. | Partly | Optional E02–E06, E11 | Low–Medium |
| **E09 `skylar-module-security`** | Security policy, audit schema, redaction, untrusted wrapper, backup helpers. Keep gateway auth, middleware and kill switch central. | Define policy/audit interfaces; move only non-gateway helpers first. | No, cross-cutting | None core | High |
| **E10 `skylar-module-data`** | DB engine, migrations, persistence adapters, backup and export. Domain modules keep ownership of row meaning. | Split `db.py` by domain; define storage ports; namespace isolation. | No, tightly coupled | None core | High |
| **E11 `skylar-module-research`** | Existing search, page fetch, research pipeline, claim verification and cache. Keep research UI on central platform. | Add standalone wrapper and contract tests; later add central API/UI after approval. | Partly | E09 policy; optional E03, E07 | Medium |

E11 is proposed because the current repository has `backend/packages/research` with real functionality, but the API imports only `PageFetcher` and has no research route or UI.

## C. Seventeen specialised modules

All are proposed. Default technology is Python 3.12 + FastAPI + Pydantic + `uv`. API names below are capability families under the common contract.

| Module / repository | Purpose and main features | Technology | Dependencies | Hardware | Standalone and tests | Complexity |
|---|---|---|---|---|---|---|
| **M01 `skylar-module-llm-optimisation`** | Quantisation, hardware-aware selection, profiling, token cost, prompt compression, optimisation benchmarks. API: `optimise`, `benchmark`, `token`, `compress`. | Python; ONNX/llama.cpp adapters optional | E03; optional E08, M11 | Moderate CPU; optional/cloud GPU | Static fixtures and tiny model; test policy constraints, token accounting, compression round trip | Medium–High |
| **M02 `skylar-module-agent-evaluation`** | Agent traces, task scoring, tool accuracy, failure analysis, latency/cost, multi-agent evaluation. API: `trace`, `evaluation`, `report`, `failure`. | Python; JSONL/SQLite trace store | E02/E08 optional; M11 optional | Lightweight CPU | Synthetic trace replay; test metrics, regression thresholds, redaction | Medium |
| **M03 `skylar-module-adaptive-memory`** | Graph memory, entity/relation extraction, temporal retrieval, consolidation, GraphRAG evaluation. API: `graph`, `memory`, `retrieval`. | Python; SQLite/NetworkX first; Neo4j optional | E04 required data adapter; E05/E03 optional | Moderate CPU | Synthetic notes and small graph; test temporal queries, idempotence, cycles | High |
| **M04 `skylar-module-multimodal`** | Text/image/audio embeddings, cross-modal search, image/document understanding. API: `embed`, `search`, `understand`, `evaluation`. | Python; small ONNX models | E03/E05 optional | Moderate CPU demo; optional GPU | Tiny synthetic fixtures; test modality adapters, ranking, missing modality | Medium–High |
| **M05 `skylar-module-federated-learning`** | Federated simulations, non-IID splits, differential privacy and secure aggregation research. API: `experiment`, `evaluation`. | Python; scikit-learn/PyTorch small models | M08 optional | Lightweight CPU toy; cloud GPU recommended | Synthetic tabular clients; test aggregation, privacy budget, reproducibility | High |
| **M06 `skylar-module-industrial-anomaly`** | Sensor/time-series anomaly detection, visual defects, fault classification, maintenance and explanations. API: `detect`, `classify`, `explain`, `benchmark`. | Python; scikit-learn/statsmodels; small vision model optional | M09/M08 optional | Moderate CPU; optional GPU | Synthetic sensor series and tiny images; test thresholds, missing data, explanation shape | Medium–High |
| **M07 `skylar-module-multilingual-nlp`** | Language ID, translation adapters, multilingual embeddings, code-mixed handling, regional evaluation. API: `language`, `translate`, `embed`, `evaluate`. | Python; small open models | E03/E06/M04 optional | Moderate CPU; optional GPU | Synthetic phrase set; test language ID, code-mix cases, missing model fallback | High |
| **M08 `skylar-module-mlops`** | Experiment tracking, pipelines, model registry, drift, reproducibility, monitoring and ML CI/CD. API: `experiment`, `pipeline`, `model`, `drift`, `monitor`. | Python; local SQLite/file store; MLflow adapter optional | M05/M06/M10 optional | Lightweight CPU tracking; cloud GPU for training | Tiny training demo; test seeds, artifact hashes, versioning, drift | Medium–High |
| **M09 `skylar-module-explainable-ai`** | Attribution, interpretability, fairness, uncertainty, explanation quality and review reports. API: `explain`, `fairness`, `uncertainty`, `review`. | Python; model-agnostic adapters | M06/M17/E09 optional | Lightweight–moderate CPU | Synthetic classifier; test attribution shape, fairness fixture, uncertainty | Medium |
| **M10 `skylar-module-rl-decision`** | RL algorithms, toy environments, reward design, policy evaluation, safe exploration. API: `environment`, `train`, `policy`, `experiment`. | Python; Gymnasium-compatible environment | M08/M09 optional | Lightweight CPU toy; cloud GPU recommended | Built-in toy environment; test seed, policy improvement, safety constraint | Medium–High |
| **M11 `skylar-module-llm-benchmarking`** | Prompt evaluation, zero/few-shot tests, role/structured prompts, model comparison, versioned datasets. API: `benchmark`, `prompt`, `model`, `dataset`. | Python; provider adapters; JSON/CSV results | E03 or compatible adapter; E08 optional | Lightweight CPU; external service only for hosted models | Fake deterministic model and tiny fixture dataset; test scoring, pinning, token accounting | Medium |
| **M12 `skylar-module-software-engineering`** | Repo analysis, code review, quality checks, test proposals, docs analysis, maintenance reports. API: `repo`, `code`, `tests`, `docs`. | Python; parser/tree-sitter; optional local LLM | E03/E11 optional | Lightweight CPU static mode | Sample mini-repo; test parsers, path safety, redaction, deterministic findings | Medium–High |
| **M13 `skylar-module-cloud-devops`** | IaC/config/CI analysis, container checks, deployment plans, monitoring and cost suggestions. API: `iac`, `container`, `config`, `cost`, `deployment`. | Python; static analysis first; scanner adapters optional | M14 optional | Lightweight CPU; external service only for live cloud inspection | Synthetic Terraform/Docker/CI fixtures; test rules, no network by default, approval gate | Medium–High |
| **M14 `skylar-module-security-compliance`** | Vulnerability assessment, SCA, dependency/config checks, compliance mapping, risk reports, defensive intelligence. SentinelMind subproject inside `sentinelmind/`. API: `vulnerability`, `compliance`, `risk`, `report`. | Python API; optional scanner adapters; SentinelMind Python + Java Spring Boot | E09/E11/M13 optional | Lightweight CPU scan; SentinelMind heavy when started | Synthetic manifest/SBOM and SentinelMind mock-only demo; test adapters, scoring, mock guard | Medium–High |
| **M15 `skylar-module-agent-security`** | Prompt-injection tests, threat models, tool-abuse and permission-boundary tests, controlled exfiltration simulations, policy validation. API: `scenario`, `policy`, `report`. | Python; mock agents/tools | E07 contract; E02/E09 optional | Lightweight CPU | Mock agent and synthetic fake secrets; test injection, denied bypass, safety scope | Medium |
| **M16 `skylar-module-video-intelligence`** | Object/event detection, temporal analysis, multi-camera correlation, video retrieval, summaries, cross-environment evaluation. API: `video`, `event`, `camera`, `evaluation`. | Python; OpenCV; small detector optional | M04/M08 optional | Heavy CPU or optional GPU; cloud GPU recommended | Synthetic clip; test timelines, camera isolation, retention guard | High |
| **M17 `skylar-module-recommendation-rl`** | Preference models, conversational recommendations, feedback ranking, explanations, offline policy evaluation. API: `recommend`, `feedback`, `policy`, `explanation`. | Python; synthetic catalog and RL simulation | M10/M09/E03 optional | Lightweight–moderate CPU | Synthetic catalog and simulated feedback; test logging, offline eval, reproducibility | Medium–High |

Important safety limits:
- SentinelMind is mock-only, uses public or synthetic data, and stays inside M14.
- M15 uses controlled mock environments only, with no real credential theft or exploitation.
- M05 does not claim production privacy without formal evaluation.
- M17 does not claim recommendation improvement without reproducible experiments.

## D. Repository strategy

**Total proposed repositories**
- 11 existing module repositories.
- 17 specialised module repositories.
- 1 central repository.
- **29 repositories total**; 28 are module repositories.
- SentinelMind adds no repository because it is inside M14.

**Full repository list**

Existing:
```text
skylar-module-chat
skylar-module-agent-orchestration
skylar-module-llm
skylar-module-memory
skylar-module-rag
skylar-module-voice
skylar-module-tools
skylar-module-evaluation
skylar-module-security
skylar-module-data
skylar-module-research
```

Specialised:
```text
skylar-module-llm-optimisation
skylar-module-agent-evaluation
skylar-module-adaptive-memory
skylar-module-multimodal
skylar-module-federated-learning
skylar-module-industrial-anomaly
skylar-module-multilingual-nlp
skylar-module-mlops
skylar-module-explainable-ai
skylar-module-rl-decision
skylar-module-llm-benchmarking
skylar-module-software-engineering
skylar-module-cloud-devops
skylar-module-security-compliance
skylar-module-agent-security
skylar-module-video-intelligence
skylar-module-recommendation-rl
```

Central:
```text
skylar
```

**Naming and independence**
- Naming rule: `skylar-module-<short-name>`.
- Each repository states that it is an independent project in the SKYLAR ecosystem and follows the module contract.
- Each has its own README, architecture, install/configuration/API docs, dependency lock, env example, tests, security policy, licence assessment, changelog, CI and standalone demo.
- Module repositories are canonical. SKYLAR keeps only adapters, registry entries, configuration, UI and orchestration.
- Versions use semantic versioning per module, with a separate common contract version and pinned version in the central registry.

## E. Integration strategy

1. Publish the common contract schemas in the central repository.
2. Add a thin HTTP adapter for each module.
3. Add a registry entry with version, contract range, permissions, data classes and resource class.
4. Wire UI and workflow features through the central API.
5. Add async task tracking, cancellation, scheduling and health monitoring.
6. Verify permissions, failure isolation, rollback and clean-environment startup.
7. For existing modules, extract one module at a time behind a feature flag; keep old behavior until regression tests pass.

**Central SKYLAR changes needed later**
- Module registry loader and config file.
- HTTP adapter, contract validation and contract tests.
- Module token creation, hashing, scopes, rotation and revocation.
- Health monitor and module status view.
- Async task proxy and cancellation.
- Resource scheduler with on-demand start and one-heavy-workload limit.
- Policy/egress integration with E09.
- Audit integration for module calls.
- UI for module status and capabilities.
- Extraction adapters for E01–E11.

Module source code does not need rewriting just because SKYLAR uses it. A module change is a normal versioned module release; the central repository updates its pin.

## F. Dependency and overlap assessment

**Core dependencies**
- E01 -> E03; optional E04, E05, E02.
- E02 -> E03, E07; optional E04, E09.
- E04 -> E03.
- E05 -> E03.
- E07 -> E09; optional E11.
- E11 -> E09 policy; optional E03, E07.
- M03 -> E04; optional E05.
- M01 -> E03; M11 -> E03 or compatible adapter; M15 -> E07 contract.
- M17 -> optional M10, M09, E03.
- M14 -> optional E09, E11, M13.
- Central registry calls modules; modules never call the registry. E02 handles agent orchestration, while the central registry handles module orchestration.

**Overlap ownership**
- E08 owns existing SKYLAR regression suites and runner. M02 owns agent traces and reliability analytics. M11 owns public/versioned LLM benchmark suites.
- E04 owns memory records and scopes. M03 owns graph indexes and consolidation.
- E03 owns runtime routing. M01 produces optimisation recommendations and experiments.
- E05 owns documents, chunks and citations. M03/M04 add graph or multimodal layers without replacing E05 records.
- E11 owns web search/fetch. M12 and M13 must use E11 or an approved allow-list instead of their own arbitrary web fetch.
- E09 owns platform security enforcement. M14 owns vulnerability/compliance assessment. M15 owns agent red-team tests.
- E02 owns the agent loop and task board. Central scheduling owns module processes and resources.

No module reads another module's database. Shared datasets and model weights stay outside Git.

## G. Risks

- **Count change:** E11 raises the target from 27 to 28 module repositories. Approval is needed.
- **Extraction risk:** E09, E10 and E02 are tightly coupled to the current API. A rushed split could weaken security or change behavior.
- **Documentation drift:** Part 1 found README and plan contradictions. Research is claimed as working end to end, but no route/UI exists.
- **Check baseline:** `tasks.py check` is currently blocked by lint/format failures in untracked scripts.
- **Hardware limits:** The laptop has 2 cores, 16 GB RAM and no CUDA. Many modules cannot run together or use real models in demos.
- **Dependency and licence risk:** Python ML dependencies may be heavy or have different licences. Piper already needs a GPL process boundary.
- **Overlap risk:** M02/M11, M03/E04, M01/E03, M14/M15 and E11/M12/M13 can duplicate work if ownership is not enforced.
- **Security risk:** Scoped tokens, egress allow-lists, approvals, untrusted input fencing and audit must be tested before integration.
- **Maintenance risk:** 28 module repositories are a large maintenance load. Start with the cleanest boundaries and keep a staged order.

## H. Documentation report

Created under `docs/architecture/`:
- `README.md`
- `SKYLAR_MASTER_ARCHITECTURE.md`
- `EXISTING_MODULE_CATALOG.md`
- `SPECIALISED_MODULE_CATALOG.md`
- `MODULE_REPOSITORY_PLAN.md`
- `MODULE_API_STANDARD.md`
- `MODULE_REGISTRY_ARCHITECTURE.md`
- `MODULE_DEPENDENCY_MATRIX.md`
- `MODULE_DATA_OWNERSHIP.md`
- `STANDALONE_EXECUTION_STANDARD.md`
- `FINAL_INTEGRATION_STRATEGY.md`
- `MODULE_SECURITY_STANDARD.md`
- `MODULE_HARDWARE_FEASIBILITY.md`
- `MODULE_VERSIONING_AND_RELEASE_POLICY.md`

Updated:
- `idea/part-10-appendices-g-m.md`: added ADR-019 to ADR-026 to the existing ADR log.

Not changed:
- `idea/part-06-implementation-plan.md`
- Application source code
- Existing specifications
- Git commits or remote repositories

## I. SKYLAR MASTER DEVELOPMENT CHECKPOINT

- Master project: SKYLAR MASTER DEVELOPMENT.
- Current part: Part 2 of 5.
- Part 1 status: Completed.
- Part 2 status: Completed.
- Existing modules identified: 11 (E01–E11; E11 is a proposed split and needs approval).
- New specialised modules defined: 17.
- Proposed total module repositories: 28 (11 existing + 17 new), plus central `skylar` = 29 total repositories.
- Architecture design status: Stage A design complete; proposed only.
- Repository strategy status: Complete proposed plan; no repositories created.
- Independent execution design status: Standard defined; not implemented.
- Integration design status: Strategy defined; not implemented.
- Existing functionality preserved: Yes. No source code, data, configuration or ledger was changed.
- Important unresolved decisions: Approve E11 and the 28-module count; confirm SentinelMind stays inside M14; approve repository names; approve API contract and auth model; choose extraction order and tech stacks for each module; decide whether MCP is needed for any module.
- Risks requiring attention: E09/E10 extraction coupling; hardware limits; overlapping modules; documentation drift; untracked script lint failures; licence and dependency review; security boundary testing.
- Is Part 3 ready to begin? Yes, after you approve this architecture and the E11 repository split. Part 3 can then build on this document set.
- Is module implementation approved? No.

## J. ChatGPT handover report

**Project:** SKYLAR MASTER DEVELOPMENT, Part 2 of 5. Part 1 audit is complete. Part 2 designed the modular ecosystem as proposed architecture only.

**Baseline:** Existing monorepo is `Ppoloju/skylar`. It has a FastAPI backend, React/TypeScript frontend, modular packages, agents, memory, document RAG, voice, tools, evaluation scripts and a separate research package. Research exists but is not wired into the API or UI. Hardware baseline: Intel i3-7100U, 16 GB RAM, Intel HD 620, no CUDA, Windows 11.

**Architecture:** Central `skylar` is the orchestrator, gateway, UI, registry, policy and audit owner. Independent module repositories own their logic, tests, docs, data and releases. Modules communicate over a versioned HTTP contract: `GET /health`, `GET /capabilities`, `POST /v1/execute`, `GET /v1/status/{task_id}` and task cancellation. Long work is asynchronous. MCP is optional. Modules never access the central vault, database, master token or secrets.

**Existing modules and repositories:**
- E01 `skylar-module-chat`
- E02 `skylar-module-agent-orchestration`
- E03 `skylar-module-llm`
- E04 `skylar-module-memory`
- E05 `skylar-module-rag`
- E06 `skylar-module-voice`
- E07 `skylar-module-tools`
- E08 `skylar-module-evaluation`
- E09 `skylar-module-security`
- E10 `skylar-module-data`
- E11 `skylar-module-research` — proposed new existing boundary from the audit.

**New modules and repositories:**
- M01 `skylar-module-llm-optimisation`
- M02 `skylar-module-agent-evaluation`
- M03 `skylar-module-adaptive-memory`
- M04 `skylar-module-multimodal`
- M05 `skylar-module-federated-learning`
- M06 `skylar-module-industrial-anomaly`
- M07 `skylar-module-multilingual-nlp`
- M08 `skylar-module-mlops`
- M09 `skylar-module-explainable-ai`
- M10 `skylar-module-rl-decision`
- M11 `skylar-module-llm-benchmarking`
- M12 `skylar-module-software-engineering`
- M13 `skylar-module-cloud-devops`
- M14 `skylar-module-security-compliance`
- M15 `skylar-module-agent-security`
- M16 `skylar-module-video-intelligence`
- M17 `skylar-module-recommendation-rl`

**Count:** 11 existing + 17 new = 28 module repositories. Central `skylar` makes 29 total repositories. SentinelMind is a mock-only subproject inside M14 (`sentinelmind/`), not an 18th module and not a separate repository in this proposal.

**Key dependencies:** E01 needs E03; E02 needs E03 and E07; E04/E05 need E03; E07 needs E09; E11 uses E09 policy; M03 consumes E04; M01 consumes E03; M11 uses E03 or an adapter; M15 uses E07's permission model. Central registry orchestrates modules; E02 orchestrates agents only.

**Overlap decisions:** E08 keeps SKYLAR regression evaluation; M02 owns agent traces and reliability; M11 owns public LLM benchmarks. E04 owns memories; M03 owns graph indexes. E03 owns runtime routing; M01 owns optimisation experiments. E05 owns document RAG; M04 adds multimodal retrieval. E09 owns platform security; M14 owns vulnerability/compliance; M15 owns agent security testing.

**Security and data:** Default-deny egress; per-module scoped tokens; no master token or vault access for modules; local data per module; named data-sharing classes; human approvals for write/external/destructive actions; untrusted-content fencing; audit without secrets. SentinelMind remains mock-only with public/synthetic data. M15 uses mock environments only.

**Hardware:** Resource classes are defined for all modules. Every module must have a lightweight CPU demo using synthetic or small public data. Heavy workloads run one at a time. GPU and cloud GPU modes are optional and explicit. No large models or datasets in Git.

**Integration:** Modules run standalone first and pass clean-clone verification. SKYLAR then adds thin adapters, registry entries, auth, timeouts, scheduling, health, audit and UI wiring. Module code stays canonical in its own repository. Central changes are listed in `docs/architecture/FINAL_INTEGRATION_STRATEGY.md`.

**Unresolved decisions:** Approve E11 and the 28-module count; confirm SentinelMind stays inside M14; approve repository names, contract, auth model, module technologies and extraction order; decide whether any module needs MCP.

**Status:** Part 2 architecture design complete and proposed. Part 3 can begin after approval. No module repository has been created. No implementation or integration has started.
