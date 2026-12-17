# Module data ownership

Status: **proposed**. Ownership defines which component is authoritative for a data class and who may read or change it.

## 1. Core rules

1. Every data class has one **logical owner**.
2. Logical ownership is separate from physical storage. A module can use SQLite locally, while the central platform stores extracted module data through E10 adapters.
3. Modules never connect directly to the SKYLAR vault, central database or secret store.
4. A module reads another module's data only through that module's API or through a central adapter with explicit permission.
5. The central platform passes only the minimum data needed for one capability call.
6. Private data never goes to a cloud or shared service unless the user explicitly enables it.
7. Module local data lives under its own directory, for example `${SKYLAR_HOME}/modules/<id>`.
8. Deleting a module's local folder must not delete central user data.

## 2. Central platform data

| Data class | Owner | Storage | Notes |
|---|---|---|---|
| Master access token | Central platform | `backend/.env` secret, never in Git | Never sent to modules |
| Paired device token hashes | Central platform | Core DB | Plain token shown once |
| Central vault | Central platform | SQLite/PostgreSQL file or URL | Not directly open to modules |
| Module registry and module token hashes | Central platform | Config + core DB | Per-module scopes |
| Module permissions and egress allow-lists | Central platform + E09 | Config/policy | Default deny |
| Approval decisions and audit sink | Central platform + E09 | Core DB / audit store | Modules send events, do not own sink |
| User-facing settings UI state | Central platform | Core DB | Secrets stay in env |

## 3. Existing module logical owners

| Module | Owns | Does not own |
|---|---|---|
| E01 Chat | Conversations, messages, summaries, stop state, citation/memory snapshots | Memory rows, document chunks, model budget |
| E02 Agent orchestration | Tasks, runs, agent definitions, skills, delegation and budget counters | Tool gate, platform audit sink |
| E03 LLM | Provider catalogue, active routing preference, usage counters passed to it | API keys in module files; central secret store stays central |
| E04 Memory | Memory rows, scopes, status, embeddings, supersession and review state | Graph index (M03), document chunks |
| E05 RAG | Documents, chunks, page metadata, chunk embeddings, citation records | Memory scopes, web research cache |
| E06 Voice | Engine configuration, temporary audio, optional voice model paths | Chat messages, user recordings beyond the request |
| E07 Tools | Tool definitions, pending approvals, execution records, workspace files | Final platform audit log, user tokens |
| E08 Evaluation | Eval fixtures, results, benchmark reports, metric definitions | Private chats/documents |
| E09 Security | Policy definitions, audit schema, backup manifests, privacy metadata | Domain rows owned by other modules |
| E10 Data | DB engine, migration state, storage adapters, backup manifests | Semantic ownership of conversations, memories, documents, tasks |
| E11 Research | Search/fetch cache, source snapshots with TTL, citation verification data | User documents, chat history |

## 4. New module logical owners

| Module | Owns |
|---|---|
| M01 LLM optimisation | Benchmark measurements, compression profiles, resource/cost recommendations |
| M02 Agent evaluation | Agent traces, reliability metrics, failure reports |
| M03 Adaptive memory | Entity/relation graph, consolidation state, graph retrieval indexes |
| M04 Multimodal | Multimodal embeddings, cross-modal index, evaluation sets |
| M05 Federated learning | Simulated client data partitions, experiment configs, privacy-budget records |
| M06 Industrial anomaly | Sensor/vision datasets (public/synthetic), anomaly models, defect reports |
| M07 Multilingual NLP | Language models/caches, language-ID and translation evaluation data |
| M08 MLOps | Experiment metadata, artifact registry, model versions, drift reports |
| M09 Explainable AI | Attribution results, fairness/uncertainty reports |
| M10 RL decision | Environments, checkpoints, trajectory and policy-evaluation data |
| M11 LLM benchmarking | Versioned benchmark datasets, prompt suites, result reports |
| M12 Software engineering | Repository analysis outputs, review findings and proposed patches |
| M13 Cloud DevOps | Scan reports, IaC findings, deployment plans and cost reports |
| M14 Security compliance | Vulnerability findings, SBOMs, compliance maps, SentinelMind data |
| M15 Agent security | Red-team scenarios, synthetic test fixtures, security test reports |
| M16 Video intelligence | Local video metadata, event timelines, camera configs |
| M17 Recommendation RL | Synthetic catalogs, preference data, feedback logs, policy evaluations |

## 5. Physical storage during and after extraction

### Current state (existing)

All backend data is in one central database through `backend/api/skylar_api/db.py` and `models.py`. The vault database file is private user data and must not be shared with modules.

### Transition state

While existing modules are still inside the monorepo:

- Domain code moves behind repository interfaces.
- E10 provides storage adapters by domain namespace.
- No extracted module gets raw central DB credentials.
- A module may be tested standalone with its own local SQLite store.

### Target state

- A standalone module uses its own local store by default.
- When integrated, the central platform may provide E10 as a managed storage adapter for that module, scoped to its namespace.
- The module still owns its schema and data semantics.
- Cross-module joins are forbidden. Cross-module data goes through APIs.
- Export and delete-all in the central platform must enumerate module-owned data through registered adapters so a user's delete request covers the ecosystem.

## 6. Data sharing contract

Each module registry entry declares allowed data classes:

```yaml
data:
  send:
    - user_request_text
  receive:
    - analysis_summary
  retention:
    local_days: 30
  exportable: true
```

Rules:
- `send` and `receive` use named data classes, not wildcard access.
- Private data classes require explicit user permission and must not be sent to a cloud module without opt-in.
- The module must document retention, deletion and export support.
- Audit events contain metadata (who, what capability, when, result size), not raw private payloads.
- SentinelMind data is separate under its own folder and is public or synthetic only.

## 7. Deletion and export

- Central `export` includes platform data and asks registered module adapters for exportable data.
- Central `delete` requires explicit confirmation and calls module deletion hooks where supported.
- A module that cannot delete data on request must say so in `/capabilities`.
- Deleting a module repository or local folder is not a substitute for a central user-data delete.

## 8. Security boundaries for data

- No module reads `.env`, `backend/data/skylar.db`, `backend/backups`, `backend/voices` or central workspace unless the platform explicitly passes a path or data payload.
- Module env files contain only that module's settings and scoped token.
- Raw embeddings, model weights and datasets are not returned in API responses.
- Untrusted text keeps its untrusted marker through the contract.
- Logs and error messages never contain shared private content.
