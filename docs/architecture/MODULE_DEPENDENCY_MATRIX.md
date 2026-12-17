# Module dependency matrix

Status: **proposed**.

Legend: **R** = required at runtime for that module's main capability; **O** = optional integration; **-** = none. Dependencies are calls through the common HTTP contract or a versioned local adapter during extraction. No module imports another module's source code.

## 1. Existing modules

| Module | Required | Optional | Owns | Must not duplicate |
|---|---|---|---|---|
| E01 Chat | E03 | E04, E05, E02, E09 | Conversations, messages, context | Memory, document storage, model providers |
| E02 Agent orchestration | E03, E07 | E04, E01, E09, E08 | Agent loop, tasks, runs, skills | Tool permission gate, final audit sink |
| E03 LLM | - | - | Providers, routing, model catalogue, embedding runtime | Optimisation research (M01), public benchmarks (M11) |
| E04 Memory | E03 | E10, E09, M03 | Memory rows, scopes, ranking policy | Graph knowledge store (M03), document chunks |
| E05 RAG | E03 | E04, E10, M04 | Documents, chunks, citations | Memory scopes, web research |
| E06 Voice | - | E03 | STT/TTS engines and audio interfaces | Chat orchestration, multimodal retrieval |
| E07 Tools | E09 | E11 | Tool registry, gate, approvals | Platform auth, security policy ownership |
| E08 Evaluation | - | E02, E03, E04, E05, E06, E11 | Existing SKYLAR eval suites and runner | Agent trace analytics (M02), public LLM benchmark suites (M11) |
| E09 Security | - | E10 | Policy, audit schema, privacy helpers, backup policy | Vulnerability scanning (M14), red-team scenarios (M15) |
| E10 Data | - | - | DB engine, migrations, storage adapter | Domain meaning of rows owned by E01–E05, E02, E07 |
| E11 Research | E09 policy | E03, E07 | Search, fetch, research pipeline, verification | Document RAG, tool gate |

## 2. New specialised modules

| Module | Required | Optional | Owns | Overlap control |
|---|---|---|---|---|
| M01 LLM optimisation | E03 (adapter) | E08, M11 | Quantisation/compression experiments, token optimisation | Recommends policies; E03 executes runtime routing |
| M02 Agent evaluation | - | E02, E08, M11, E09 | Agent traces, reliability metrics, multi-agent eval | Consumes E08 runner; E08 keeps built-in regression suites |
| M03 Adaptive memory | E04 (data adapter) | E05, E03, M04 | Graph indexes, entity/relations, consolidation | E04 remains canonical memory store; M03 adds graph layer |
| M04 Multimodal | - | E03, E05, M03 | Multimodal embeddings and cross-modal search | Does not replace E05 document citations |
| M05 Federated learning | - | M08 | Federated simulations and privacy experiments | No production privacy claims |
| M06 Industrial anomaly | - | M09, M08 | Sensor/image anomaly models and reports | Reuses M09 for explanation instead of duplicating |
| M07 Multilingual NLP | - | E03, E06, M04 | Language ID, translation adapters, multilingual embeddings | E08/E11 may call it; it does not own research or evals |
| M08 MLOps | - | M05, M06, M10, M16 | Experiment tracking, model registry, drift | Runs training pipelines; does not own domain models |
| M09 Explainable AI | - | M06, M17, E09 | Attribution, fairness, uncertainty, review reports | Generic explanation service, not domain-specific detection |
| M10 RL decision | - | M08, M09 | RL algorithms, environments, policy evaluation | M17 consumes RL methods for recommendation |
| M11 LLM benchmarking | E03 or compatible adapter | E08, M01 | Versioned public/synthetic benchmark datasets and comparisons | E08 owns internal SKYLAR regression evals |
| M12 Software engineering | - | E03, E11 | Repo analysis, review proposals, test suggestions | E11 handles web fetch; E09 handles platform security |
| M13 Cloud DevOps | - | M14 | IaC/config/container analysis and deployment plans | M14 owns vulnerability/compliance findings; no live changes by default |
| M14 Security compliance | - | E09, E11, M13 | Vulnerability assessment, compliance mapping, SentinelMind | E09 owns platform security controls; M15 owns agent red-team |
| M15 Agent security | E07 model contract | E02, E09, M02 | Injection/permission/tool-abuse test scenarios | Defensive testing only; no real exploitation |
| M16 Video intelligence | - | M04, M08 | Video/event detection, camera registry, summaries | M04 handles cross-modal embeddings, not video pipelines |
| M17 Recommendation RL | - | M10, M09, E03 | Product catalogs, preference models, offline policy evaluation | M10 provides RL algorithms, not recommendation domain logic |

## 3. Shared capability ownership

| Capability | Owner | Consumers |
|---|---|---|
| User auth and device tokens | Central platform | All central routes/adapters |
| Platform audit sink | E09 + central enforcement | E07, E02, registry and all modules via adapter |
| Tool permission gate and approvals | E07 | E02, central UI, modules needing approved tools |
| Model provider and routing | E03 | E01, E02, E11, M01, M11, M12, M17 |
| Embedding runtime | E03 | E04, E05, M03, M04, M07 |
| Memory records and scopes | E04 | E01, E02, M03 |
| Document chunks and citations | E05 | E01, M03, M04 |
| Web search/fetch and verification | E11 | E07 (`open_url` adapter), central research UI later |
| Evaluation runner | E08 | M02, M11, CI |
| Persistence engine and migrations | E10 | Central and extracted existing modules via adapters |
| Resource scheduling and process lifecycle | Central registry | All modules |

## 4. Key overlap decisions

### Existing evaluation (E08) versus M02 and M11

- **E08** stays the runner and fixture home for SKYLAR's own regression checks (agent loop, retrieval, memory, voice, prompt/token benchmarks).
- **M02** owns specialised agent reliability and observability: trace schema, failure analysis, multi-agent evaluation, cost/latency comparison.
- **M11** owns public or versioned LLM/prompt benchmark suites and model comparison reports.
- M02 and M11 may consume E08 outputs or invoke it through its API. E08 does not copy their specialised features.

### Existing memory (E04) versus M03

- **E04** owns memory records, scopes, review and basic retrieval.
- **M03** owns graph extraction, graph storage/indexes, consolidation policies and graph reasoning experiments.
- M03 reads/writes through E04 contracts or a dedicated graph adapter. It does not access the central DB.

### Existing model management (E03) versus M01

- **E03** owns the runtime provider/router and the active model selection.
- **M01** runs optimisation experiments, compression analysis and produces recommendations. E03 may apply an approved routing policy, but M01 does not replace E03.

### Existing RAG (E05) versus M03/M04

- **E05** owns document ingestion, chunks, page citations and document retrieval.
- **M03** adds graph relations over chunks and memories; it does not re-ingest documents.
- **M04** adds multimodal embeddings and cross-modal search; E05 keeps the canonical citation record.

### Existing web research (E11) versus M12/M13

- **E11** owns general web search/fetch/verification with strict egress rules.
- **M12** analyses local code/repositories and may call E11 only when external docs are explicitly allowed.
- **M13** analyses local IaC/config and may fetch public advisories only through an approved allow-list or via M14. Neither fetches arbitrary web pages with its own network stack.

### Existing security (E09) versus M14/M15

- **E09** owns platform security enforcement: auth, policy, audit, privacy helpers and backup policy.
- **M14** owns defensive vulnerability assessment, SCA, compliance mapping and SentinelMind.
- **M15** owns controlled agent security testing and policy validation against SKYLAR's permission model.
- None of them takes over the central gateway's enforcement point.

### Existing orchestration (E02) versus the central scheduler

- **E02** owns agent-level orchestration: loop, task board, delegation and run budgets.
- **Central registry/scheduler** owns module-level orchestration: which module handles a request, process lifecycle, resource slots and timeouts.
- E02 is a module called by the platform; it does not manage module processes.

## 5. Circular dependency risks

1. E01 -> E02 -> E07 -> E11 -> E09 must not call back into E01. Keep conversations owned by E01 and pass only needed context.
2. E04/E05 and M03/M04 must not import each other directly. Use directional contracts.
3. E07 approval audit flows to E09; E09 must not call E07 synchronously for policy decisions.
4. Central registry calls modules; modules never call the registry control plane. Module-to-module calls use explicit registered routes only.
5. M08 may track M10 experiments; M10 must not require M08 to run.

## 6. Shared datasets and model dependencies

- No large datasets or model weights go in Git repositories.
- Eval fixtures that are small, synthetic or public may be versioned.
- Each module documents dataset source, licence and download step.
- Shared models are fetched per module into a local cache outside Git.
- SentinelMind uses public or synthetic data under its own data folder only.
- Private SKYLAR chats, memories and documents are never used as shared evaluation data.

## 7. Dependency rules

- Required runtime dependencies are listed explicitly in the registry and module docs.
- A module must still start in a degraded or demo mode when optional dependencies are absent.
- Missing required dependency means the capability is unavailable with a clear error, not a platform crash.
- Modules may call another module only through a versioned contract; no shared database joins across module ownership boundaries.
