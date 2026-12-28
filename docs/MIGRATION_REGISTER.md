# SKYLAR documentation migration register

**Date:** 2026-12-27

**Purpose:** complete source-to-destination mapping and disposition for every Markdown knowledge-bearing file in the repository at the time of the 2026-12-27 knowledge centralization.

**Disposition vocabulary:** Retain, Move, Consolidate, Archive, Retire (defined in [`DOCUMENTATION_STANDARD.md`](DOCUMENTATION_STANDARD.md)).

**Summary:** no original record was deleted. Existing `docs/architecture/`, `docs/research/`, `docs/roadmap/` and `docs/reports/` files were retained in place to preserve links and history; they are now owned and indexed through the lifecycle stages (see [`README.md`](README.md)). New canonical lifecycle documents and module files were created. The only earlier removals (`docs/archive/reports/part-11/` and `idea/research.md`) predate this pass and are recorded in Git history and earlier reports.

## Disposition counts

| Disposition | Count |
|---|---:|
| Archive (in place) | 64 |
| New | 45 |
| Retain | 177 |
| Retain (historical) | 30 |
| Rewritten/Consolidated | 1 |
| Updated | 2 |
| **Total** | **319** |

## Complete file mapping

| # | Original/current path | Category | Disposition | Canonical destination / owner | Notes |
|---:|---|---|---|---|---|
| 1 | `CONTRIBUTING.md` | Active canonical documentation | Updated | Root navigation / governance | Updated for centralized documentation system |
| 2 | `README.md` | Active canonical documentation | Updated | Root navigation / governance | Updated for centralized documentation system |
| 3 | `backend/.pytest_cache/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 4 | `backend/agents/document/AGENTS.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 5 | `backend/agents/memory-keeper/AGENTS.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 6 | `backend/agents/notes/AGENTS.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 7 | `backend/agents/research/AGENTS.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 8 | `backend/agents/verifier/AGENTS.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 9 | `backend/prompts/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 10 | `backend/prompts/agent-loop.v1.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 11 | `backend/prompts/agent-loop.v2.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 12 | `backend/prompts/agent-loop.v3.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 13 | `backend/prompts/agent-loop.v4.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 14 | `backend/prompts/chat.v1.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 15 | `backend/prompts/coordinator-route.v1.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 16 | `backend/prompts/research-answer.v1.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 17 | `backend/prompts/research-queries.v1.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 18 | `backend/skills/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 19 | `backend/skills/cite-sources/SKILL.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 20 | `backend/skills/summarize-page/SKILL.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 21 | `backend/tests/fixtures/research/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 22 | `backend/tests/fixtures/untrusted/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 23 | `backend/tests/fixtures/untrusted/document-tool-request.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 24 | `backend/tests/fixtures/untrusted/fake-authority.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 25 | `config/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 26 | `contracts/modules/v1/CONTRACT.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 27 | `contracts/modules/v1/contract_tests/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 28 | `contracts/modules/v1/egress_policy.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 29 | `docs/01-idea-and-vision/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 30 | `docs/02-research-and-discovery/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 31 | `docs/03-requirements-and-scope/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 32 | `docs/04-planning-and-feasibility/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 33 | `docs/05-system-architecture/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 34 | `docs/06-engineering-and-design/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 35 | `docs/07-implementation/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 36 | `docs/08-modules-and-integration/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 37 | `docs/08-modules-and-integration/modules/skylar-module-adaptive-memory.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 38 | `docs/08-modules-and-integration/modules/skylar-module-agent-evaluation.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 39 | `docs/08-modules-and-integration/modules/skylar-module-agent-orchestration.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 40 | `docs/08-modules-and-integration/modules/skylar-module-agent-security.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 41 | `docs/08-modules-and-integration/modules/skylar-module-chat.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 42 | `docs/08-modules-and-integration/modules/skylar-module-cloud-devops.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 43 | `docs/08-modules-and-integration/modules/skylar-module-data.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 44 | `docs/08-modules-and-integration/modules/skylar-module-evaluation.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 45 | `docs/08-modules-and-integration/modules/skylar-module-explainable-ai.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 46 | `docs/08-modules-and-integration/modules/skylar-module-federated-learning.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 47 | `docs/08-modules-and-integration/modules/skylar-module-industrial-anomaly.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 48 | `docs/08-modules-and-integration/modules/skylar-module-llm-benchmarking.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 49 | `docs/08-modules-and-integration/modules/skylar-module-llm-optimisation.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 50 | `docs/08-modules-and-integration/modules/skylar-module-llm.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 51 | `docs/08-modules-and-integration/modules/skylar-module-memory.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 52 | `docs/08-modules-and-integration/modules/skylar-module-mlops.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 53 | `docs/08-modules-and-integration/modules/skylar-module-multilingual-nlp.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 54 | `docs/08-modules-and-integration/modules/skylar-module-multimodal.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 55 | `docs/08-modules-and-integration/modules/skylar-module-rag.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 56 | `docs/08-modules-and-integration/modules/skylar-module-recommendation-rl.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 57 | `docs/08-modules-and-integration/modules/skylar-module-research.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 58 | `docs/08-modules-and-integration/modules/skylar-module-rl-decision.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 59 | `docs/08-modules-and-integration/modules/skylar-module-security-compliance.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 60 | `docs/08-modules-and-integration/modules/skylar-module-security.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 61 | `docs/08-modules-and-integration/modules/skylar-module-software-engineering.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 62 | `docs/08-modules-and-integration/modules/skylar-module-tools.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 63 | `docs/08-modules-and-integration/modules/skylar-module-video-intelligence.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 64 | `docs/08-modules-and-integration/modules/skylar-module-voice.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 65 | `docs/08-modules-and-integration/modules/skylar.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 66 | `docs/09-testing-and-evaluation/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 67 | `docs/10-security-and-reliability/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 68 | `docs/11-releases-and-current-state/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 69 | `docs/12-roadmap-and-evolution/README.md` | Active canonical documentation | New | Lifecycle stage folder | Created 2026-12-27 |
| 70 | `docs/DOCUMENTATION_STANDARD.md` | Active canonical documentation | New | Documentation governance | Created 2026-12-27 |
| 71 | `docs/PROJECT_KNOWLEDGE.md` | Active canonical documentation | New | Central knowledge map | Created 2026-12-27 |
| 72 | `docs/README.md` | Active canonical documentation | Rewritten/Consolidated | Documentation index | Central documentation index |
| 73 | `docs/SKYLAR_MASTER_BLUEPRINT.md` | Supporting technical documentation | Retain | Supporting summary; Stage 05/11 | Retained; central map is docs/PROJECT_KNOWLEDGE.md |
| 74 | `docs/architecture/API_AND_CONTRACT_ENGINEERING_STANDARD.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 75 | `docs/architecture/ENGINEERING_STANDARDS.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 76 | `docs/architecture/EXISTING_MODULE_CATALOG.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 77 | `docs/architecture/FINAL_INTEGRATION_STRATEGY.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 78 | `docs/architecture/INTEGRATION_AND_RELEASE_STANDARD.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 79 | `docs/architecture/MODULE_API_STANDARD.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 80 | `docs/architecture/MODULE_DATA_OWNERSHIP.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 81 | `docs/architecture/MODULE_DEPENDENCY_MATRIX.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 82 | `docs/architecture/MODULE_HARDWARE_FEASIBILITY.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 83 | `docs/architecture/MODULE_REGISTRY_ARCHITECTURE.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 84 | `docs/architecture/MODULE_REPOSITORY_PLAN.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 85 | `docs/architecture/MODULE_SECURITY_STANDARD.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 86 | `docs/architecture/MODULE_TOKEN_DESIGN.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 87 | `docs/architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 88 | `docs/architecture/README.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 89 | `docs/architecture/REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 90 | `docs/architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 91 | `docs/architecture/SKYLAR_MASTER_ARCHITECTURE.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 92 | `docs/architecture/SPECIALISED_MODULE_CATALOG.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 93 | `docs/architecture/STANDALONE_EXECUTION_STANDARD.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 94 | `docs/architecture/WAVE_0_FOUNDATION.md` | Active canonical documentation | Retain | Stage 05/06/08/10 authoritative detail | Physical location retained to preserve existing links; owned via lifecycle stage |
| 95 | `docs/archive/README.md` | Active canonical documentation | New | Archive guide | Created 2026-12-27; existing historical files retained in place |
| 96 | `docs/decisions/README.md` | Active canonical documentation | New | Decisions index | Created 2026-12-27 |
| 97 | `docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 98 | `docs/reports/README.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 99 | `docs/archive/reports/final-project-audit/README.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 100 | `docs/archive/reports/final-project-audit/documentation-consistency.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 101 | `docs/archive/reports/final-project-audit/independent-project-audit.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 102 | `docs/archive/reports/final-project-audit/repository-and-git-audit.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 103 | `docs/archive/reports/final-project-audit/scope-and-architecture-verification.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 104 | `docs/archive/reports/final-project-audit/unresolved-items.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 105 | `docs/archive/reports/final-project-audit/validation-report.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 106 | `docs/archive/reports/part-01/PART_01_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 107 | `docs/archive/reports/part-02/PART_02_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 108 | `docs/archive/reports/part-03/PART_03_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 109 | `docs/archive/reports/part-04/PART_04_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 110 | `docs/archive/reports/part-05/PART_05_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 111 | `docs/archive/reports/part-06/PART_06_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 112 | `docs/archive/reports/part-07/PART_07_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 113 | `docs/archive/reports/part-08/PART_08_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 114 | `docs/archive/reports/part-09/PART_09_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 115 | `docs/archive/reports/part-10/PART_10_FINAL_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 116 | `docs/archive/reports/post-part-10/DOCUMENTATION_CLEANUP_REGISTER.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 117 | `docs/archive/reports/post-part-10/DOCUMENTATION_INVENTORY.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 118 | `docs/archive/reports/post-part-10/PART_10_COMMIT_VERIFICATION.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 119 | `docs/archive/reports/post-part-10/POST_PART_10_VALIDATION_REPORT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 120 | `docs/archive/reports/post-part-10/README.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 121 | `docs/archive/reports/post-part-10/REFERENCE_REPOSITORY_RESEARCH_ASSESSMENT.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 122 | `docs/archive/reports/post-part-10/idea-scope-reconciliation/README.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 123 | `docs/archive/reports/post-part-10/idea-scope-reconciliation/coverage-and-gap-report.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 124 | `docs/archive/reports/post-part-10/idea-scope-reconciliation/idea-update-report.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 125 | `docs/archive/reports/post-part-10/idea-scope-reconciliation/scope-reconciliation-matrix.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 126 | `docs/archive/reports/post-part-10/idea-scope-reconciliation/validation-report.md` | Historical record | Retain (historical) | Stage 11 evidence / archive guide | Dated evidence; not rewritten |
| 127 | `docs/research/BENCHMARK_INVENTORY.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 128 | `docs/research/MODULE_DEVELOPMENT_ROADMAP.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 129 | `docs/research/MODULE_RESOURCE_FEASIBILITY.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 130 | `docs/research/MODULE_TECHNOLOGY_DECISION_MATRIX.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 131 | `docs/research/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 132 | `docs/research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 133 | `docs/research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 134 | `docs/research/RISK_REGISTER.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 135 | `docs/research/SOURCE_REGISTER.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 136 | `docs/research/ai-agents/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 137 | `docs/research/cloud-and-devops/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 138 | `docs/research/cybersecurity/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 139 | `docs/research/devpilot/DEVPILOT_ARCHITECTURE.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 140 | `docs/research/devpilot/DEVPILOT_MODULE_DECISION.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 141 | `docs/research/devpilot/DEVPILOT_REQUIREMENTS.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 142 | `docs/research/devpilot/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 143 | `docs/research/github-repository-intelligence/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 144 | `docs/research/github-repository-intelligence/REPOSITORY_COMPARISON.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 145 | `docs/research/github-repository-intelligence/REPOSITORY_TO_MODULE_MAPPING.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 146 | `docs/research/llm-optimisation/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 147 | `docs/research/memory-and-rag/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 148 | `docs/research/module-research/EXISTING_MODULE_RESEARCH.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 149 | `docs/research/module-research/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 150 | `docs/research/module-research/SPECIALISED_MODULE_RESEARCH.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 151 | `docs/research/reference-repositories/CORE_PLATFORM_AND_ORCHESTRATION.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 152 | `docs/research/reference-repositories/EVALUATION_AND_OBSERVABILITY.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 153 | `docs/research/reference-repositories/FEDERATED_AND_REINFORCEMENT_LEARNING.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 154 | `docs/research/reference-repositories/LLM_AND_MODEL_INFRASTRUCTURE.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 155 | `docs/research/reference-repositories/MEMORY_AND_KNOWLEDGE_GRAPHS.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 156 | `docs/research/reference-repositories/MLOPS_AND_DATA.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 157 | `docs/research/reference-repositories/MULTILINGUAL_AI.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 158 | `docs/research/reference-repositories/RAG_AND_RETRIEVAL.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 159 | `docs/research/reference-repositories/README.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 160 | `docs/research/reference-repositories/REFERENCE_REPOSITORY_MASTER_REGISTER.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 161 | `docs/research/reference-repositories/SECURITY_AND_COMPLIANCE.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 162 | `docs/research/reference-repositories/SOFTWARE_ENGINEERING_AND_CODE_INTELLIGENCE.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 163 | `docs/research/reference-repositories/VIDEO_AND_ANOMALY_DETECTION.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 164 | `docs/research/reference-repositories/VOICE_AND_MULTIMODAL.md` | Supporting technical documentation | Retain | Stage 02 authoritative detail | Physical location retained; owned via lifecycle stage |
| 165 | `docs/roadmap/part-04/AI_DEVELOPMENT_TOOL_ALLOCATION.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 166 | `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 167 | `docs/roadmap/part-04/CENTRAL_SKYLAR_PLATFORM_ROADMAP.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 168 | `docs/roadmap/part-04/CURRENT_PROJECT_BASELINE.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 169 | `docs/roadmap/part-04/DEPENDENCY_AND_CRITICAL_PATH.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 170 | `docs/roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 171 | `docs/roadmap/part-04/DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 172 | `docs/roadmap/part-04/EFFORT_ESTIMATES_AND_TIMELINE.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 173 | `docs/roadmap/part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 174 | `docs/roadmap/part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 175 | `docs/roadmap/part-04/MASTER_IMPLEMENTATION_ROADMAP.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 176 | `docs/roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 177 | `docs/roadmap/part-04/README.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 178 | `docs/roadmap/part-04/ROADMAP_RISK_REGISTER.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 179 | `docs/roadmap/part-04/SECURITY_AND_QUALITY_GATES.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 180 | `docs/roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 181 | `docs/roadmap/part-04/TECHNOLOGY_LICENCE_AND_RESOURCE_PLAN.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 182 | `docs/roadmap/part-05/AI_TOOL_COORDINATION_WORKFLOW.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 183 | `docs/roadmap/part-05/DEVELOPMENT_WORKFLOW.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 184 | `docs/roadmap/part-05/DOCUMENTATION_CONSOLIDATION_PLAN.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 185 | `docs/roadmap/part-05/DOCUMENTATION_GOVERNANCE.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 186 | `docs/roadmap/part-05/MODULE_DEVELOPMENT_LIFECYCLE.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 187 | `docs/roadmap/part-05/PART_04_SCOPE_RECONCILIATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 188 | `docs/roadmap/part-05/PULL_REQUEST_AND_RELEASE_WORKFLOW.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 189 | `docs/roadmap/part-05/README.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 190 | `docs/roadmap/part-05/SECURITY_AND_QUALITY_GATES.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 191 | `docs/roadmap/part-05/TESTING_AND_VERIFICATION_STRATEGY.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 192 | `docs/roadmap/part-06/ARCHITECTURE_CONSISTENCY_AUDIT.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 193 | `docs/roadmap/part-06/DECISION_AND_OPEN_QUESTION_RECONCILIATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 194 | `docs/roadmap/part-06/DOCUMENTATION_STRUCTURE_AND_REPORT_INDEX.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 195 | `docs/roadmap/part-06/ENGINEERING_STANDARD_CONSISTENCY_AUDIT.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 196 | `docs/roadmap/part-06/MASTER_BLUEPRINT_COVERAGE_MATRIX.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 197 | `docs/roadmap/part-06/MODULE_SCOPE_AND_OWNERSHIP_RECONCILIATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 198 | `docs/roadmap/part-06/PART_06_CHANGE_REGISTER.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 199 | `docs/roadmap/part-06/PART_07_INPUT_AND_READINESS_GAPS.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 200 | `docs/roadmap/part-06/README.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 201 | `docs/roadmap/part-06/REQUIREMENT_TRACEABILITY_AUDIT.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 202 | `docs/roadmap/part-06/RESEARCH_AND_BENCHMARK_RECONCILIATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 203 | `docs/roadmap/part-06/ROADMAP_AND_DEPENDENCY_RECONCILIATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 204 | `docs/roadmap/part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 205 | `docs/roadmap/part-07/CRITICAL_PATH_AND_PRECONDITIONS.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 206 | `docs/roadmap/part-07/DECISION_AND_APPROVAL_BLOCKERS.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 207 | `docs/roadmap/part-07/FIRST_IMPLEMENTATION_SLICE_ASSESSMENT.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 208 | `docs/roadmap/part-07/IMPLEMENTATION_READINESS_MATRIX.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 209 | `docs/roadmap/part-07/MODULE_READINESS_MATRIX.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 210 | `docs/roadmap/part-07/PART_07_CHANGE_REGISTER.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 211 | `docs/roadmap/part-07/PART_08_09_10_HANDOVER.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 212 | `docs/roadmap/part-07/README.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 213 | `docs/roadmap/part-07/RESOURCE_AND_OPERATIONAL_READINESS.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 214 | `docs/roadmap/part-07/SECURITY_AND_QUALITY_READINESS_AUDIT.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 215 | `docs/roadmap/part-08/AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 216 | `docs/roadmap/part-08/CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 217 | `docs/roadmap/part-08/DEVPILOT_ORCHESTRATION_AND_VERIFICATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 218 | `docs/roadmap/part-08/FAILURE_ESCALATION_AND_ROLLBACK_GOVERNANCE.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 219 | `docs/roadmap/part-08/GIT_COMMIT_AND_NO_COAUTHOR_POLICY.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 220 | `docs/roadmap/part-08/ORCHESTRATION_ARCHITECTURE.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 221 | `docs/roadmap/part-08/PART_08_CHANGE_REGISTER.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 222 | `docs/roadmap/part-08/PART_08_DECISION_AND_REQUIREMENT_TRACEABILITY.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 223 | `docs/roadmap/part-08/PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 224 | `docs/roadmap/part-08/PART_10_FINAL_VERIFICATION_MAPPING.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 225 | `docs/roadmap/part-08/QUOTA_AND_RESOURCE_FALLBACK_STRATEGY.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 226 | `docs/roadmap/part-08/README.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 227 | `docs/roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 228 | `docs/roadmap/part-08/SECURITY_PRIVACY_AND_ACCESS_GOVERNANCE.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 229 | `docs/roadmap/part-08/SHARED_PROJECT_STATE_AND_SOURCE_OF_TRUTH.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 230 | `docs/roadmap/part-08/TASK_PACKET_AND_LIFECYCLE_SPECIFICATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 231 | `docs/roadmap/part-09/COMMIT_AND_NO_COAUTHOR_VALIDATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 232 | `docs/roadmap/part-09/CROSS_AGENT_CONTINUITY_AND_HANDOFF_RESULTS.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 233 | `docs/roadmap/part-09/DEVPILOT_SENTINELMIND_AND_MODULE_BOUNDARY_VALIDATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 234 | `docs/roadmap/part-09/FAILURE_RECOVERY_AND_ROLLBACK_RESULTS.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 235 | `docs/roadmap/part-09/GIT_SUBMODULE_AND_MODULE_REPOSITORY_VALIDATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 236 | `docs/roadmap/part-09/PART_07_FINDINGS_DISPOSITION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 237 | `docs/roadmap/part-09/PART_09_CHANGE_REGISTER.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 238 | `docs/roadmap/part-09/PART_09_DECISION_AND_REQUIREMENT_TRACEABILITY.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 239 | `docs/roadmap/part-09/PART_09_SIMULATION_MASTER_REGISTER.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 240 | `docs/roadmap/part-09/PART_10_VERIFICATION_EVIDENCE_MAPPING.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 241 | `docs/roadmap/part-09/QUOTA_HARDWARE_AND_RESOURCE_FEASIBILITY.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 242 | `docs/roadmap/part-09/README.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 243 | `docs/roadmap/part-09/REPOSITORY_REGISTRY_VALIDATION.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 244 | `docs/roadmap/part-09/SECURITY_AND_PRIVACY_SIMULATION_RESULTS.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 245 | `docs/roadmap/part-09/SHARED_STATE_AND_DECISION_INTEGRITY_RESULTS.md` | Historical record | Archive (in place) | docs/archive/ guide; roadmap/part-NN | Retained as dated planning/history records |
| 246 | `docs/roadmap/part-10/DOCUMENTATION_CONSOLIDATION_AND_CLEANUP_REGISTER.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 247 | `docs/roadmap/part-10/FINAL_AI_TOOL_ORCHESTRATION_AND_HANDOFF_PLAN.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 248 | `docs/roadmap/part-10/FINAL_API_CONTRACT_AND_INTEGRATION_PLAN.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 249 | `docs/roadmap/part-10/FINAL_ARCHITECTURE_AND_MODULE_CATALOG.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 250 | `docs/roadmap/part-10/FINAL_COMMIT_AND_NO_COAUTHOR_GOVERNANCE.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 251 | `docs/roadmap/part-10/FINAL_DECISION_AND_ADR_RECONCILIATION.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 252 | `docs/roadmap/part-10/FINAL_ENGINEERING_AND_QUALITY_GATES.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 253 | `docs/roadmap/part-10/FINAL_IMPLEMENTATION_ROADMAP.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 254 | `docs/roadmap/part-10/FINAL_READINESS_AND_RISK_REGISTER.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 255 | `docs/roadmap/part-10/FINAL_REPOSITORY_AND_SUBMODULE_GOVERNANCE.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 256 | `docs/roadmap/part-10/FINAL_SECURITY_AND_PRIVACY_GOVERNANCE.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 257 | `docs/roadmap/part-10/FIRST_PRODUCTION_SLICE_AND_DAY_ONE_PLAN.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 258 | `docs/roadmap/part-10/PART_10_CHANGE_REGISTER.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 259 | `docs/roadmap/part-10/PART_10_DECISION_AND_REQUIREMENT_TRACEABILITY.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 260 | `docs/roadmap/part-10/README.md` | Supporting technical documentation | Retain | Stage 04/12 authoritative detail | Physical location retained; current plans and records |
| 261 | `idea/README.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 262 | `idea/benchmarks/README.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 263 | `idea/part-01-vision.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 264 | `idea/part-02-machine-and-tokens.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 265 | `idea/part-03-voice-models-brain-tutor.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 266 | `idea/part-04-apps-agents-security-avatar.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 267 | `idea/part-05-repository-and-setup.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 268 | `idea/part-06-implementation-plan.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 269 | `idea/part-07-costs-data-tooling-risks.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 270 | `idea/part-08-time-and-profile.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 271 | `idea/part-09-appendices-a-f.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 272 | `idea/part-10-appendices-g-m.md` | Original source record | Retain | Stage 01 / idea/ (protected, unchanged) | Original specification; do not rewrite |
| 273 | `modules/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 274 | `modules/sentinelmind/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 275 | `modules/sentinelmind/ai/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 276 | `modules/sentinelmind/docs/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 277 | `modules/sentinelmind/platform/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 278 | `modules/sentinelmind/research.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 279 | `modules/skylar-module-llm/.pytest_cache/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 280 | `modules/skylar-module-llm/CHANGELOG.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 281 | `modules/skylar-module-llm/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 282 | `modules/skylar-module-llm/contracts/modules/v1/CONTRACT.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 283 | `modules/skylar-module-llm/contracts/modules/v1/contract_tests/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 284 | `modules/skylar-module-llm/contracts/modules/v1/egress_policy.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 285 | `modules/skylar-module-llm/docs/api.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 286 | `modules/skylar-module-llm/docs/architecture.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 287 | `modules/skylar-module-llm/docs/configuration.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 288 | `modules/skylar-module-llm/docs/licence-assessment.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 289 | `modules/skylar-module-llm/docs/security.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 290 | `modules/skylar-module-llm/docs/stage-c-report.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 291 | `modules/skylar-module-llm/docs/standalone-demo.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 292 | `modules/skylar-module-llm/docs/testing.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 293 | `modules/skylar-module-software-engineering/.pytest_cache/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 294 | `modules/skylar-module-software-engineering/CHANGELOG.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 295 | `modules/skylar-module-software-engineering/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 296 | `modules/skylar-module-software-engineering/contracts/modules/v1/CONTRACT.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 297 | `modules/skylar-module-software-engineering/contracts/modules/v1/contract_tests/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 298 | `modules/skylar-module-software-engineering/contracts/modules/v1/egress_policy.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 299 | `modules/skylar-module-software-engineering/docs/api.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 300 | `modules/skylar-module-software-engineering/docs/architecture.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 301 | `modules/skylar-module-software-engineering/docs/configuration.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 302 | `modules/skylar-module-software-engineering/docs/licence-assessment.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 303 | `modules/skylar-module-software-engineering/docs/security.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 304 | `modules/skylar-module-software-engineering/docs/stage-c-report.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 305 | `modules/skylar-module-software-engineering/docs/standalone-demo.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 306 | `modules/skylar-module-software-engineering/docs/testing.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 307 | `setup/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 308 | `setup/agentic-ai.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 309 | `setup/environment.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 310 | `setup/free-gpu.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 311 | `setup/searxng.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 312 | `templates/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 313 | `templates/module-repo/CHANGELOG.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 314 | `templates/module-repo/README.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 315 | `templates/module-repo/docs/licence-assessment.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 316 | `templates/module-repo/docs/security.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 317 | `templates/module-repo/docs/standalone-demo.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 318 | `templates/module-repo/docs/testing.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |
| 319 | `templates/stage-c-report.md` | Documentation-bearing supporting file | Retain | Referenced by lifecycle stage | Outside docs tree; unchanged unless stated |

## Files moved, consolidated, archived or retired in this pass

- **Moved:** none (physical paths retained to avoid breaking existing references). Logical ownership moved to lifecycle stages via the central index.
- **Consolidated into new canonical documents:** the lifecycle stage READMEs, `docs/PROJECT_KNOWLEDGE.md`, `docs/README.md`, `docs/DOCUMENTATION_STANDARD.md`, `docs/decisions/README.md`, `docs/archive/README.md` and the 29 module files consolidate and connect existing knowledge without deleting detail.
- **Archived (in place):** Part 5–9 roadmap workflow packages and dated reports remain historical; see `docs/archive/README.md`.
- **Retired:** none in this pass. Earlier retirement of `docs/archive/reports/part-11/` (2026-12-27) and `idea/research.md` (2026-12-02) remains recorded in earlier reports and Git history.

## Phase 2 update (2026-12-28)

The original `idea/` directory was physically moved into the lifecycle structure:

- `idea/` → `docs/01-idea-and-vision/idea/` (all 13 files, content unchanged).
- All 95 Markdown links pointing at `idea/` were rewritten to the new location.
- `docs/REPOSITORY_CLEANUP_REGISTER.md` records the cleanup actions and verification.

The original top-level `idea/` directory no longer exists. The original records remain preserved and read-only under `docs/01-idea-and-vision/idea/`. Historical disposition counts from the 2026-12-27 pass remain valid; this phase changed physical locations, not dispositions.

## Phase 2 additional (2026-12-28): historical report archival

Historical report folders `final-project-audit/`, `part-01/` … `part-10/`, `post-part-10/` moved from `docs/reports/` to `docs/archive/reports/`. The two current audit reports remain in `docs/reports/`. All links updated; link check clean.
