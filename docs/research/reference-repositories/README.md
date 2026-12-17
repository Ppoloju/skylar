# SKYLAR external open-source reference-repository catalogue

Status: **research catalogue only**. These repositories are external projects studied for ideas, architecture patterns, evaluation methods, security controls and module research. They are not SKYLAR repositories, dependencies, approved adoptions or integrated components.

Access date for new entries in this cleanup: **2026-12-17**. Part 3 research remains dated **2026-12-16** and is preserved unchanged.

## Purpose

- Preserve the Part 3 open-source research.
- Add the eight repositories selected by the user from their GitHub Stars.
- Separate user interest, technical evaluation and formal adoption.
- Give every module implementation task a durable reference-research starting point.

## Required status vocabulary

| Status | Meaning |
|---|---|
| `USER_STARRED_REFERENCE` | Selected by the user for research. It does not imply approval, audit, licence approval, dependency approval or integration. |
| `RESEARCH_ONLY` | Studied for ideas or patterns. No code reuse is approved. |
| `UNDER_EVALUATION` | Being compared against SKYLAR requirements. |
| `APPROVED_FOR_REUSE` | Approved for conceptual or code reuse after documented evaluation. Requires documented approval. |
| `ADOPTED` | Actually used as a dependency or integrated. Requires implementation evidence. |
| `REJECTED` | Not suitable for reuse. Defensive lessons may still be retained. |
| `ARCHIVED_OR_UNMAINTAINED` | No longer maintained or unsuitable for dependency use. |

No entry in this catalogue is `APPROVED_FOR_REUSE` or `ADOPTED` unless a separate evaluation and approval record exists.

## Security restriction for Zphisher

Zphisher is recorded for defensive security research only. Do not run the toolkit, deploy phishing pages, collect credentials, capture tokens, create credential-harvesting infrastructure, provide operational phishing instructions or use it against real users or systems.

## Files

| File | Purpose |
|---|---|
| [REFERENCE_REPOSITORY_MASTER_REGISTER.md](REFERENCE_REPOSITORY_MASTER_REGISTER.md) | Master register of external reference repositories |
| [CORE_PLATFORM_AND_ORCHESTRATION.md](CORE_PLATFORM_AND_ORCHESTRATION.md) | Agent orchestration, task governance and platform control-plane references |
| [LLM_AND_MODEL_INFRASTRUCTURE.md](LLM_AND_MODEL_INFRASTRUCTURE.md) | Model, engine and provider references |
| [MEMORY_AND_KNOWLEDGE_GRAPHS.md](MEMORY_AND_KNOWLEDGE_GRAPHS.md) | Memory, graph and knowledge references |
| [RAG_AND_RETRIEVAL.md](RAG_AND_RETRIEVAL.md) | Retrieval, document and graph RAG references |
| [EVALUATION_AND_OBSERVABILITY.md](EVALUATION_AND_OBSERVABILITY.md) | Evaluation, tracing and observability references |
| [VOICE_AND_MULTIMODAL.md](VOICE_AND_MULTIMODAL.md) | Voice, speech and multimodal references |
| [SECURITY_AND_COMPLIANCE.md](SECURITY_AND_COMPLIANCE.md) | Security, compliance, scanning and defensive references |
| [SOFTWARE_ENGINEERING_AND_CODE_INTELLIGENCE.md](SOFTWARE_ENGINEERING_AND_CODE_INTELLIGENCE.md) | Code intelligence, repository analysis and DevPilot references |
| [MLOPS_AND_DATA.md](MLOPS_AND_DATA.md) | MLOps, data, feature and pipeline references |
| [VIDEO_AND_ANOMALY_DETECTION.md](VIDEO_AND_ANOMALY_DETECTION.md) | Video, tracking and anomaly references |
| [FEDERATED_AND_REINFORCEMENT_LEARNING.md](FEDERATED_AND_REINFORCEMENT_LEARNING.md) | Federated and reinforcement learning references |
| [MULTILINGUAL_AI.md](MULTILINGUAL_AI.md) | Multilingual and Indic AI references |

## Related sources

- [Part 3 research package](../README.md)
- [Open-source repository intelligence](../github-repository-intelligence/README.md)
- [Repository-to-module mapping](../github-repository-intelligence/REPOSITORY_TO_MODULE_MAPPING.md)
- [Repository comparison](../github-repository-intelligence/REPOSITORY_COMPARISON.md)
- [Master blueprint](../../SKYLAR_MASTER_BLUEPRINT.md)
