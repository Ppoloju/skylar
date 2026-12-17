# Repository-to-module mapping

Access date: **2026-12-16**. This maps each verified reference repository to a SKYLAR module or to a deliberate reject/study decision. Integration complexity means the cost to adopt the repository as a runtime dependency; studying a pattern is always low cost and does not permit code copying.

## Mapping table

| Repository | Primary SKYLAR module(s) | Recommendation | Integration complexity if adopted | Concrete use in SKYLAR |
|---|---|---|---|---|
| `paperclipai/paperclip` | E02 | Adapt patterns; do not vendor | High | Task checkout, heartbeat, budgets, approval/governance, rollback, goal ancestry. |
| `open-jarvis/OpenJarvis` | E02, E03, E08 | Adapt patterns | Medium | Swappable engines/tools, hardware-aware model choice, resource-aware traces. Existing SKYLAR notes already took hybrid retrieval and TTFT/turn telemetry ideas. |
| `future-agi/future-agi` | E08, M02, M11 | Study / selective pattern | High | Trace→eval→simulate→improve loop; OTel and OpenAI-compatible interfaces. Too heavy for default laptop use. |
| `htr-tech/zphisher` | M15 (defensive awareness only) | Reject code | Not allowed | Study phishing page indicators and awareness-test consent rules only. No offensive functionality. |
| `FalkorDB/FalkorDB` | M03 optional adapter | Study / optional only | High | Graph backend adapter after SQLite prototype; licence and Valkey runtime must be approved. |
| `corsairdev/corsair` | E07 / future integrations | Study; adapt only if needed | Medium–High | Plugin-per-integration typed client and OAuth boundary; hosted service dependency is a concern. |
| `allenai/olmes` | M11, E08 | Study / adapt eval config | Low–Medium | Declarative task/model/suite configs and reproducible instance logs. |
| `vectorize-io/hindsight` | E04, M03 | Study / adapt pattern | High | Isolated memory banks, retain/recall/reflect, write-time enrichment, raw-fact retention. |
| `walidboulanouar/freefall` | E02, E07 | Adapt design only | Low (design) | Planner/decider split, explicit safety gate, pause/stop, graduated autonomy. Code is very new. |
| `dertin/code-system-graph` | M12 (DevPilot) | Adapt/study | Medium | Cross-repo API/event/schema/ownership graph; explicit ambiguous/unknown links; local SQLite and read-only MCP. |
| `unhield/limoxel` | M12 (DevPilot) | Study | Low | Deterministic discovery→analysis→knowledge pipeline and plugin capability manifests. |
| `repowise-dev/repowise` | M12 (DevPilot) | Study only (AGPL) | Not recommended | Five-layer incremental local index, AST/call resolution and cited answers. Do not copy due to AGPL. |
| `glato/emerge` | M12 (DevPilot) | Study / small pattern | Low | YAML-driven scans, metrics, GraphML/JSON/CSV and D3 visualisation. Low recent activity. |
| `Graphify-Labs/graphify` | M12 (DevPilot), M03 | Adapt patterns | Medium | AST-first deterministic graph, optional semantic pass, extracted vs inferred provenance, MCP query budget. |
| `SonarSource/sonarqube` | M12, E09 | Study / optional external dashboard | High | Quality/security dashboard and rule concepts. Community Build lacks PR analysis, taint detection and SCA; heavy Java stack. |
| `semgrep/semgrep` | M14, M12, E09 | Adapt optional scanner | Low | CE CLI with custom rules; public static-analysis adapter. CE has cross-function limitations. |
| `github/codeql` | M14, M12 | Study / optional for public repos | Medium–High | Deep SAST; private use needs GitHub Code Security. Sample queries can inform M12 rules. |
| `aquasecurity/trivy` | M14, M13 | Adopt as optional scanner | Low | Single binary for dependencies, containers, IaC, secrets, licences and SBOM. |
| `gitleaks/gitleaks` | E09, M14, M12 | Adopt (already in SKYLAR) | Low | Secret scanning in pre-commit and CI; use full history for historical checks. |
| `ossf/scorecard` | M14 supply chain | Optional / study | Low | Score external repositories or own public repos; GitHub-centric and limited for private repos. |
| `pytest-dev/pytest` | E08, M12, M15 | Adopt (already in SKYLAR) | Low | Unit/contract tests with JUnit XML, coverage, fixed seeds and repeat runs. |
| `renovatebot/renovate` | M13, M14 | Study / optional automation | Medium | Dependency update policy and configuration review; AGPL and repo execution trust. |
| `OWASP/ASVS` | M14 compliance | Adopt requirements | Low | ASVS 5.0.0 baseline for verification checklists and reports. |
| `OWASP/AISVS` | M14, M15, M12 | Adopt requirements | Low | AISVS 1.01 AI security verification requirements and agentic controls. |
| `dependency-check/DependencyCheck` | M14 | Optional / study | Medium | Java/NVD dependency checking; NVD key and cache required. |
| `juice-shop/juice-shop` | M15 test lab | Isolated lab only | Low (lab) | Safe deliberately vulnerable target for controlled scanner/agent tests. Never production. |
| `microsoft/autogen` | E02 | Reject dependency; study migration | Not recommended | Archived; no security fixes. Read successor migration guidance only. |
| `crewAIInc/crewAI` | E02 | Study | Medium | Deterministic Flow spine, typed state, saved/resumable state; do not adopt whole framework without need. |
| `langchain-ai/langgraph` | E02 | Study/adapt pattern | Medium–High | Checkpoint interface with SQLite/Postgres conformance tests; interrupts for approvals; replay re-executes nodes. |
| `strands-agents/sdk-python` (now `harness-sdk`) | E02 | Study | Low–Medium | Model-driven loop, native MCP and OpenTelemetry. Repository renamed and expanded; pin exact package. |
| `openai/openai-agents-python` | E02 | Study | Low–Medium | Agents-as-tools vs handoffs, guardrails outside model, trace tree. Tracing defaults on; opt out for local privacy. |
| `ComposioHQ/composio` | E07 / integrations | Study; adapter only | High | Auth/session/sandbox patterns; hosted dependency and enterprise-only self-host. |
| `getzep/graphiti` | M03 | Study / future adapter | Medium–High | Bi-temporal validity, episode provenance, hybrid vector+BM25+graph retrieval without LLM rerank. |
| `mem0ai/mem0` | E04, M03 | Study only | High | Fact extraction pipeline and memory API shape. Do not rely on OSS graph memory for relationships; verify current licence/feature split. |
| `topoteretes/cognee` | E04, M03 | Study | Medium | ECL pipeline and embedded graph/vector store defaults; check licence-gated features. |
| `HKUDS/LightRAG` | M03 | Study | Medium | Entity-relation graph and pluggable stores. In-memory defaults are not production storage. |
| `deepset-ai/haystack` | E05, M03 | Study | Medium | Components-and-pipelines decomposition; no need to adopt for SKYLAR's small RAG path. |
| `comet-ml/opik` | M02, E08 | Study / selective | High | Evaluator/trace concepts; self-host stack too large for laptop. |
| `AgentOps-AI/agentops` | M02 | Reject dependency | Not recommended | Stalled SDK and non-OSI app; study OTel span conventions only. |
| `Helicone/helicone` | M02 | Reject dependency | Not recommended | Multi-service stack, ownership changes and old releases. |
| `Arize-ai/phoenix` | M02 | Optional trace UI | Low–Medium (ELv2 review) | Single-container, SQLite trace viewer with OpenTelemetry/OpenInference spans. |
| `langfuse/langfuse` | M02, E08 | Study only | High | Trace/eval/prompt data model. Self-host needs 16 GiB+ RAM and several services. |
| `EleutherAI/lm-evaluation-harness` | M11, E08 | Adapt / optional | Medium | Reproducible lm-eval runs with pinned version, seeds, model revision and logs. Never report `--limit` as a benchmark score. |

## Diagram

```mermaid
flowchart LR
  subgraph REF["Reference repositories"]
    P[Paperclip]
    O[OpenJarvis]
    G[Graphify / Code System Graph]
    L[LangGraph / CrewAI / OpenAI Agents SDK]
    H[Hindsight / Graphiti / LightRAG]
    T[Trivy / Semgrep / Gitleaks / pytest]
    E[Phoenix / lm-eval-harness / OLMES]
    F[Freefall]
    R[Reject: AutoGen / Zphisher / AgentOps / Helicone / Composio]
  end

  P --> E02[E02 Agent orchestration]
  L --> E02
  F --> E02
  F --> E07[E07 Tools]
  O --> E02
  O --> E03[E03 LLM]
  O --> E08[E08 Evaluation]
  G --> M12[M12 DevPilot]
  H --> E04[E04 Memory]
  H --> M03[M03 Adaptive memory]
  T --> M14[M14 Security compliance]
  T --> M15[M15 Agent security]
  T --> M13[M13 Cloud DevOps]
  E --> M11[M11 LLM benchmarking]
  E --> M02[M02 Agent evaluation]
  E --> E08
  R -. rejected as dependency .-> X[Patterns only / no code reuse]
```

## Ownership rule after mapping

A repository's presence in this map does not make it a dependency. SKYLAR keeps ownership by module:

- E02 owns agent orchestration; the central registry owns module orchestration.
- E04 owns memory records; E05 owns document chunks and citations; M03 adds graph indexes; M04 adds multimodal indexes.
- E03 owns runtime model routing; M01 optimises and recommends; E08 owns SKYLAR regression evals; M11 owns public benchmarks; M02 owns agent traces/reliability.
- E09 owns platform security enforcement; M14 owns vulnerability/compliance assessment; M15 owns controlled agent security tests; M13 owns static cloud/DevOps configuration analysis.
- M12 owns DevPilot. It can call security or test tools as read-only adapters, but it does not replace E09/M14/M15/E08.
