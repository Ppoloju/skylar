# Stage 8 — Modules and Integration

This stage owns the module ecosystem: the central platform, the 28 module boundaries and all integration records. Every module has one dedicated specification file named after its planned repository.

## Module ecosystem at a glance

| Series | Count | Meaning | Status |
|---|---:|---|---|
| E-series (E01–E11) | 11 | Existing capabilities extracted from the central monolith into independent repositories | E03 implemented with thin adapter; E11 standalone repository implemented, central route still monolith, no adapter yet; E01–E02 and E04–E10 remain central monolith code |
| M-series (M01–M17) | 17 | New specialised intelligence and engineering modules | M12 implemented (DevPilot MVP); 16 proposed |
| Central (`skylar`) | 1 | Integration, orchestration, registry, policy and audit platform | Working prototype |
| **Total** | **29** | 28 module repositories + 1 central repository | 3 module repos exist |

**Important distinction:**
- **Standalone module implementation:** code and tests live in the module's own repository (currently E03, M12 and E11).
- **Optional adapter:** a thin central adapter that calls a module behind a default-off flag (E03 and M12 have one; E11 has none yet).
- **Fully integrated capability:** the feature works through the central app by default and is verified end-to-end. None of the 28 modules is fully integrated.

SentinelMind is **not** a separate module or repository. It is a mock-only research subproject inside M14 (`modules/sentinelmind/`, `mode: mock_only`, `allowed_hosts: []`), specification only.

## Module files (one per repository name)

### Central platform

- [`skylar.md`](modules/skylar.md) — central SKYLAR platform (`skylar`)

### E-series (E01–E11)

| ID | Module | Repository file | Status |
|---|---|---|---|
| E01 | Chat and Conversation Intelligence | [`skylar-module-chat.md`](modules/skylar-module-chat.md) | Proposed repo; central implemented |
| E02 | AI Agent Orchestration and Routing | [`skylar-module-agent-orchestration.md`](modules/skylar-module-agent-orchestration.md) | Proposed repo; central implemented |
| E03 | Local LLM and Model Management | [`skylar-module-llm.md`](modules/skylar-module-llm.md) | **Implemented** independent repo + thin adapter |
| E04 | Memory and Knowledge Intelligence | [`skylar-module-memory.md`](modules/skylar-module-memory.md) | Proposed repo; central implemented |
| E05 | Document Intelligence and RAG | [`skylar-module-rag.md`](modules/skylar-module-rag.md) | Proposed repo; central implemented |
| E06 | Voice Intelligence | [`skylar-module-voice.md`](modules/skylar-module-voice.md) | Proposed repo; central implemented |
| E07 | Tool Execution and Permission Management | [`skylar-module-tools.md`](modules/skylar-module-tools.md) | Proposed repo; central implemented |
| E08 | AI Evaluation and Observability | [`skylar-module-evaluation.md`](modules/skylar-module-evaluation.md) | Proposed repo; central scripts implemented |
| E09 | Security, Privacy and Audit Intelligence | [`skylar-module-security.md`](modules/skylar-module-security.md) | Proposed repo; central enforced; stays central longer |
| E10 | Data Management and Persistence | [`skylar-module-data.md`](modules/skylar-module-data.md) | Proposed repo; central implemented; stays central longer |
| E11 | Web Research and Verification | [`skylar-module-research.md`](modules/skylar-module-research.md) | **Implemented** standalone repo (Stage C passed); central `/api/research` still uses monolith; no adapter yet |

### M-series (M01–M17)

| ID | Module | Repository file | Status |
|---|---|---|---|
| M01 | Hardware-Aware AI Model Optimisation and Token Economy | [`skylar-module-llm-optimisation.md`](modules/skylar-module-llm-optimisation.md) | Proposed |
| M02 | AI Agent Evaluation and Observability | [`skylar-module-agent-evaluation.md`](modules/skylar-module-agent-evaluation.md) | Proposed |
| M03 | Adaptive Memory and GraphRAG Intelligence | [`skylar-module-adaptive-memory.md`](modules/skylar-module-adaptive-memory.md) | Proposed |
| M04 | Multimodal AI and Cross-Modal Retrieval | [`skylar-module-multimodal.md`](modules/skylar-module-multimodal.md) | Proposed |
| M05 | Privacy-Preserving Federated Learning | [`skylar-module-federated-learning.md`](modules/skylar-module-federated-learning.md) | Proposed |
| M06 | Industrial Anomaly Detection and Defect Intelligence | [`skylar-module-industrial-anomaly.md`](modules/skylar-module-industrial-anomaly.md) | Proposed |
| M07 | Multilingual NLP and Indian Language Intelligence | [`skylar-module-multilingual-nlp.md`](modules/skylar-module-multilingual-nlp.md) | Proposed |
| M08 | Automated ML and MLOps Intelligence | [`skylar-module-mlops.md`](modules/skylar-module-mlops.md) | Proposed |
| M09 | Explainable and Trustworthy AI | [`skylar-module-explainable-ai.md`](modules/skylar-module-explainable-ai.md) | Proposed |
| M10 | Reinforcement Learning Decision Intelligence | [`skylar-module-rl-decision.md`](modules/skylar-module-rl-decision.md) | Proposed |
| M11 | LLM Benchmarking and Prompt Evaluation | [`skylar-module-llm-benchmarking.md`](modules/skylar-module-llm-benchmarking.md) | Proposed |
| M12 | Software Engineering Intelligence (DevPilot) | [`skylar-module-software-engineering.md`](modules/skylar-module-software-engineering.md) | **Implemented** independent repo + thin adapter |
| M13 | Cloud and DevOps Intelligence | [`skylar-module-cloud-devops.md`](modules/skylar-module-cloud-devops.md) | Proposed |
| M14 | Intelligent Vulnerability Assessment and Security Compliance (SentinelMind) | [`skylar-module-security-compliance.md`](modules/skylar-module-security-compliance.md) | Proposed; SentinelMind spec only |
| M15 | AI Agent Security Testing and Protection Framework | [`skylar-module-agent-security.md`](modules/skylar-module-agent-security.md) | Proposed |
| M16 | Multi-Environment Intelligent Video Analytics and Event Intelligence | [`skylar-module-video-intelligence.md`](modules/skylar-module-video-intelligence.md) | Proposed |
| M17 | LLM-Augmented Reinforcement Learning for Product Recommendation | [`skylar-module-recommendation-rl.md`](modules/skylar-module-recommendation-rl.md) | Proposed |

## Integration records

| Record | Location |
|---|---|
| Module catalogs | [`architecture/EXISTING_MODULE_CATALOG.md`](../architecture/EXISTING_MODULE_CATALOG.md), [`architecture/SPECIALISED_MODULE_CATALOG.md`](../architecture/SPECIALISED_MODULE_CATALOG.md) |
| Repository naming registry | [`roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`](../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |
| Repository plan (29 count, standard contents, submodule proposal §11) | [`architecture/MODULE_REPOSITORY_PLAN.md`](../architecture/MODULE_REPOSITORY_PLAN.md) |
| Module dependency matrix | [`architecture/MODULE_DEPENDENCY_MATRIX.md`](../architecture/MODULE_DEPENDENCY_MATRIX.md) |
| Module data ownership | [`architecture/MODULE_DATA_OWNERSHIP.md`](../architecture/MODULE_DATA_OWNERSHIP.md) |
| Integration strategy | [`architecture/FINAL_INTEGRATION_STRATEGY.md`](../architecture/FINAL_INTEGRATION_STRATEGY.md) |
| Frozen contract v1.0.0 | [`contracts/modules/v1/CONTRACT.md`](../../contracts/modules/v1/CONTRACT.md) |
| Registry example and notes | [`config/README.md`](../../config/README.md) |
| Modules folder rule | [`modules/README.md`](../../modules/README.md) |
| E03 module docs | [`modules/skylar-module-llm.md`](modules/skylar-module-llm.md) |
| M12 module docs | [`modules/skylar-module-software-engineering.md`](modules/skylar-module-software-engineering.md) |
| E11 module docs | [`modules/skylar-module-research.md`](modules/skylar-module-research.md) |
| SentinelMind specification | [`modules/sentinelmind/README.md`](../../modules/sentinelmind/README.md) |

## Integration status (verified 2027-01-02)

- Contract v1.0.0 frozen 19 December 2026.
- E03 and M12 are independent repositories with thin optional central adapters behind default-off flags. E11 (`skylar-module-research`) is an independent standalone repository v0.1.0 with contract v1.0.0, 5 capabilities and Stage C clean-clone passed on 2027-01-02; it has no central adapter and no enabled record in `config/modules.yaml`, so the central `/api/research` route still uses `packages/research`.
- All three are **registered Git submodules** in `.gitmodules`, pinned to commits in the central index; see `MODULE_REPOSITORY_PLAN.md` §11.
- Central registry loader, process helper, token rotation/revocation and gateway scope checks for enabled registry records exist. `config/modules.yaml` has enabled `llm` and `m12` records with token hashes, scopes and checkouts at `${SKYLAR_HOME}/modules/llm` and `${SKYLAR_HOME}/modules/m12` (local directory junctions to the two nested module repositories). A registry-path test on 2026-12-31 started both modules from the live file and called `llm.route`, `llm.complete` and `m12 contract.check`; scope checks denied missing scopes.
- Health poller, on-demand scheduler with idle stop and dependency order, generic router with retry, fallback, capability index and circuit breakers, per-module rate limits, metrics, audit events and the registry API exist in `backend/api/skylar_api/modules/`.
- Live loopback tests start both E03 and M12 real modules and pass: module health, token rotation and revocation. E11 has Stage C loopback evidence with the offline fake provider; no central live test exists yet.
- Central chat uses E03 through its HTTP adapter when `USE_MODULE_LLM=1` and `SKYLAR_NETWORK_ALLOWED=1`; without that flag it uses central `backend/packages/llm` as the legacy fallback (ADR-028).
- The generic module routes `POST /api/modules/{module_id}/execute` and `GET /api/modules/{module_id}/status/{task_id}` call any enabled registry module with the module's recorded scopes, and audit denied scopes.

## Module repository naming conflict

`idea/part-05-repository-and-setup.md` (17 Dec addendum) lists older module titles that differ from the canonical catalogs and registry. The module files use the canonical catalog/registry titles. See [Stage 3](../03-requirements-and-scope/README.md) and the [2026-12-27 report](../reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md).
