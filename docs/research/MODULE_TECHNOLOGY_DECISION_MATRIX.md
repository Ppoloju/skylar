# Module technology decision matrix

Status: **proposed technology choices for approval**. None of these stacks has been implemented for a module repository. No framework is added without a concrete need. Default stack is Python 3.12 + FastAPI + Pydantic + `uv` + pytest.

Effort codes: S = 6–10 focus-days, M = 10–15, L = 15–22, XL = 25–40 (full DevPilot). Focus-day = 2–3 hours. See [module profiles](module-research/README.md) for the 21-field detail.

## 1. Existing modules E01–E11

| ID | Exact repository | Proposed stack | Optional adapters/libraries | Primary references/tools | Hardware class | Complexity | Effort |
|---|---|---|---|---|---|---|---|
| E01 | `skylar-module-chat` | Python, FastAPI, Pydantic, SQLAlchemy/SQLite, SSE | E03 model, E04/E05 clients | Existing chat code; OpenJarvis context patterns | Lightweight CPU | Medium | M |
| E02 | `skylar-module-agent-orchestration` | Python, FastAPI, SQLite/in-memory store, fake model/tools | E03, E07, OTel-compatible spans | Paperclip, LangGraph, CrewAI, OpenAI Agents SDK, OpenJarvis, Freefall | Lightweight CPU | Medium–High | L |
| E03 | `skylar-module-llm` | Python, FastAPI, httpx, existing provider/router | Ollama; configured cloud provider; embedding adapters | Existing `llm` package; OpenJarvis engine choice | Moderate CPU | Medium | S–M |
| E04 | `skylar-module-memory` | Python, FastAPI, SQLAlchemy/SQLite, hashing embedder, BM25+dense+RRF | E03 embedder; E10 adapter; M03 | Existing memory code; Hindsight; Graphiti patterns | Lightweight CPU | Medium | M |
| E05 | `skylar-module-rag` | Python, FastAPI, SQLAlchemy/SQLite, PDF/DOCX parsers, hashing embedder | E03 embedder; E10; M04 | Existing `memory.documents`; Haystack components | Moderate CPU | Medium–High | M–L |
| E06 | `skylar-module-voice` | Python, FastAPI, existing voice package, fake engines | faster-whisper/Piper; separate Piper process | Existing voice code; ADR-013/014 | Moderate CPU | Low–Medium | S |
| E07 | `skylar-module-tools` | Python, FastAPI, SQLite approvals, fixed-arg subprocess, workspace guard | E09 audit/policy; E11 `open_url` | Existing tools/permission code; OWASP AI Agent Cheat Sheet; Freefall safety gate | Lightweight CPU | Medium–High | L |
| E08 | `skylar-module-evaluation` | Python, pytest, CLI/FastAPI, JSON/Markdown | lm-eval concepts; module HTTP adapters | Existing eval scripts/tests; lm-evaluation-harness; OLMES | Lightweight CPU | Low–Medium | S |
| E09 | `skylar-module-security` | Python, Pydantic, SQLite/JSONL audit, existing security helpers | E10 storage; cryptography | Existing headers/limits/audit/untrusted; OWASP ASVS/AISVS; Gitleaks | Lightweight CPU | High | L–XL |
| E10 | `skylar-module-data` | Python, SQLAlchemy async, Alembic, SQLite, optional Postgres | cryptography backups | Existing `db.py`/models/migrations; SQLAlchemy/Alembic | Lightweight CPU | High | L–XL |
| E11 | `skylar-module-research` | Python, FastAPI, existing research package, SQLite cache | SearXNG/fixture pages; E03 synthesis; E09 egress; E07 caller | Existing `research` package; OpenJarvis deep-research pattern | Lightweight CPU | Medium | S–M |

## 2. Specialised modules M01–M17

| ID | Exact repository | Proposed stack | Optional adapters/libraries | Primary references/tools | Hardware class | Complexity | Effort |
|---|---|---|---|---|---|---|---|
| M01 | `skylar-module-llm-optimisation` | Python, FastAPI, CLI, JSON/Markdown, NumPy/SciPy stats | llama.cpp/ONNX Runtime; E03/E08/M11 | Existing benchmark scripts; OpenJarvis metrics; lm-eval/OLMES | Moderate CPU; optional GPU | Medium–High | M |
| M02 | `skylar-module-agent-evaluation` | Python, FastAPI, SQLite/JSONL, OTel-compatible trace schema | Phoenix adapter (ELv2 review); E02/E08 | OpenJarvis traces; OpenAI Agents trace tree; Phoenix; OTel GenAI | Lightweight CPU | Medium | S–M |
| M03 | `skylar-module-adaptive-memory` | Python, FastAPI, SQLite, optional NetworkX | E03 embeddings; E04/E05 adapters; optional Neo4j/FalkorDB later | Graphiti, Hindsight, LightRAG/Cognee (study), GraphRAG papers | Moderate CPU; optional GPU | High | L |
| M04 | `skylar-module-multimodal` | Python, FastAPI, SQLite/JSON, deterministic fake encoder | Small ONNX encoder, Pillow, E05/M03 | Existing E05; M03; approved small model only | Moderate CPU; optional GPU | Medium–High | M–L |
| M05 | `skylar-module-federated-learning` | Python, FastAPI, NumPy/scikit-learn, JSON/SQLite | PyTorch on GPU later; M08 | No direct repo in library; evaluate Flower/Opacus separately | Lightweight CPU demo; cloud GPU real | High | M |
| M06 | `skylar-module-industrial-anomaly` | Python, FastAPI/CLI, NumPy, scikit-learn, optional statsmodels | Pillow/ONNX vision; M08/M09 | No direct repo in library; M09/M08 | Moderate CPU; optional GPU | Medium–High | M–L |
| M07 | `skylar-module-multilingual-nlp` | Python, FastAPI, SQLite/JSON, JSON fixtures | Small ONNX/Transformers CPU model; E03/E06/M04 | No direct repo in library; separate model/dataset licence review | Moderate CPU; optional GPU | High | L |
| M08 | `skylar-module-mlops` | Python, FastAPI, SQLite/JSON, hashlib, file artifact store | scikit-learn toy; M05/M06/M10; optional MLflow-compatible adapter | No direct repo in library; later adapter review | Lightweight CPU tracking; cloud GPU training | Medium–High | M–L |
| M09 | `skylar-module-explainable-ai` | Python, FastAPI, NumPy, scikit-learn, JSON | Optional SHAP/fairlearn; M06/M17; E09 audit | scikit-learn baselines; separate XAI library review | Lightweight–Moderate CPU; optional GPU | Medium | S–M |
| M10 | `skylar-module-rl-decision` | Python, FastAPI/CLI, NumPy, SQLite/JSON, toy env | Gymnasium/RL library later; M08/M09 | No direct repo in library; M17 consumer | Lightweight CPU toy; cloud GPU larger | Medium–High | M–L |
| M11 | `skylar-module-llm-benchmarking` | Python, FastAPI/CLI, SQLite/JSON/CSV | lm-eval adapter; E03/OpenAI-compatible adapter | lm-evaluation-harness, OLMES, Opik/Future AGI patterns | Lightweight CPU (fake); external model optional | Medium | S–M |
| M12 | `skylar-module-software-engineering` | Python, FastAPI, CLI, tree-sitter, read-only Git, SQLite/JSONL | E03 local LLM; pytest/Semgrep/Gitleaks/Trivy adapters | Graphify, Code System Graph, Repowise (study), Limoxel, Emerge | Lightweight CPU static; moderate with LLM | High | XL (MVP M) |
| M13 | `skylar-module-cloud-devops` | Python, FastAPI/CLI, YAML/Dockerfile parsers, SQLite/JSON | Trivy CLI adapter, Semgrep; M14 | Trivy, Semgrep, Renovate/Scorecard study, ASVS/AISVS | Lightweight CPU | Medium–High | M |
| M14 | `skylar-module-security-compliance` | Python, FastAPI, SQLite/JSON, SARIF/SBOM; SentinelMind: Python + Java Spring Boot | Trivy/Gitleaks/Semgrep/Dependency-Check adapters; E09/E11 | Trivy, Gitleaks, Semgrep, ASVS/AISVS/OWASP 2026, SentinelMind spec | Lightweight CPU base; SentinelMind heavy on demand | Medium–High; SentinelMind High | L + 40–70 fd SentinelMind |
| M15 | `skylar-module-agent-security` | Python, FastAPI/CLI, pytest, JSON/SQLite, mock harness | E07 policy contract; E02 trace; M02; E09 audit | OWASP Agentic/LLM 2026, AI Agent/MCP Cheat Sheets, AISVS | Lightweight CPU | Medium | S–M |
| M16 | `skylar-module-video-intelligence` | Python, FastAPI/CLI, OpenCV, SQLite/JSON | Small ONNX detector; M04/M08 | No direct repo in library; OpenCV + optional model review | Heavy CPU; optional GPU; cloud GPU for real-time | High | L–XL |
| M17 | `skylar-module-recommendation-rl` | Python, FastAPI/CLI, NumPy/scikit-learn, SQLite/JSON | M10, M09, E03 local LLM | M10/M09; no direct repo in library | Lightweight–Moderate CPU; cloud GPU fine-tuning | Medium–High | M–L |

## 3. Cross-cutting technology rules

1. **Do not force one ML framework on every module.** Add PyTorch, ONNX Runtime, OpenCV, etc. only when a concrete demo or experiment needs it.
2. **SQLite and JSONL first.** No Neo4j, FalkorDB, Redis, ClickHouse, Elasticsearch or vector DB on the laptop for the baseline.
3. **No heavy observability stack.** M02 uses SQLite/JSONL and OTel-compatible spans. Phoenix is an optional external UI; Opik/Langfuse full stacks are not adopted.
4. **Java only where required.** SentinelMind's Spring Boot platform stays inside M14. Other modules stay Python/FastAPI.
5. **CLI + HTTP.** M12, M13, M14 and M01/M08/M10/M11 benefit from a CLI for local use; the common HTTP wrapper is still required for integration.
6. **Licence check before dependency adoption.** AGPL/SSPL/Elastic/split enterprise licences need review.
7. **Local LLM optional.** M01/M03/M04/M07/M09/M12/M17 can optionally use E03-compatible local models but must pass tests without them.
8. **Model weights and datasets outside Git.** Download steps are explicit and not run on import.
9. **Framework patterns, not wholesale adoption.** No AutoGen (archived), Paperclip, CrewAI, LangGraph, Composio, Opik or Langfuse as default dependencies.
10. **All technology decisions await approval.** This matrix is a proposal, not an approval record.
