# SKYLAR Part 3 research package

Status: **research and architecture validation only**. No module repository has been created, no application code has been moved or changed, and no ledger box has been ticked. The only implementation ledger remains [`idea/part-06-implementation-plan.md`](../01-idea-and-vision/idea/part-06-implementation-plan.md).

Research access date: **2026-12-16**. Web findings are point-in-time observations. Repository activity, release versions, free-tier quotas and prices can change; re-check the official source before a decision or purchase.

## Scope and method

1. Read the existing specification, Part 2 architecture documents, current backend/frontend stacks and hardware notes.
2. Check official GitHub repository pages, GitHub API metadata, official documentation and selected papers or standards. No reference repository was cloned and no third-party code was copied.
3. Separate **existing** facts from **proposed** architecture and from **unverified** claims.
4. Convert findings into decisions, module research profiles, staged extraction order, risks and open questions.
5. Stop before implementation. Part 2 decisions and new Part 3 recommendations remain unapproved until the user approves them.

## Branch completion

| Branch | Topic | Status | Main output |
|---|---|---|---|
| A | Master architecture validation | Completed with limitations | `RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md`, `PART_03_FINAL_REPORT.md` section D |
| B | Open-source repository intelligence | Completed with limitations (activity is a snapshot; ambiguous names are marked) | `github-repository-intelligence/` |
| C | DevPilot research and ownership | Completed | `devpilot/` |
| D | AI agent architecture and orchestration | Completed | `ai-agents/README.md` |
| E | Memory, RAG and knowledge intelligence | Completed | `memory-and-rag/README.md` |
| F | Token efficiency and LLM optimisation | Completed | `llm-optimisation/README.md` |
| G | Cybersecurity and software security | Completed | `cybersecurity/README.md` |
| H | Cloud, DevOps and hardware feasibility | Completed with time-sensitive quota caveat | `cloud-and-devops/README.md`, `MODULE_RESOURCE_FEASIBILITY.md` |

No branch is blocked. Limitations are listed in each document and in the final report.

## Document index

| Document | Purpose |
|---|---|
| [github-repository-intelligence/README.md](github-repository-intelligence/README.md) | Method, licence policy, ambiguous-name resolution and reference priorities |
| [github-repository-intelligence/REPOSITORY_COMPARISON.md](github-repository-intelligence/REPOSITORY_COMPARISON.md) | Verified repository comparison table |
| [github-repository-intelligence/REPOSITORY_TO_MODULE_MAPPING.md](github-repository-intelligence/REPOSITORY_TO_MODULE_MAPPING.md) | Repository-to-module mapping and integration complexity |
| [devpilot/README.md](devpilot/README.md) | DevPilot overview and recommended ownership |
| [devpilot/DEVPILOT_REQUIREMENTS.md](devpilot/DEVPILOT_REQUIREMENTS.md) | All 18 capability areas, evidence rules and acceptance criteria |
| [devpilot/DEVPILOT_ARCHITECTURE.md](devpilot/DEVPILOT_ARCHITECTURE.md) | Internal architecture, data model, read-only boundary and diagrams |
| [devpilot/DEVPILOT_MODULE_DECISION.md](devpilot/DEVPILOT_MODULE_DECISION.md) | Options A/B/C, impact and recommendation |
| [REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md](REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md) | Current versus proposed structure, exact names and module templates |
| [ai-agents/README.md](ai-agents/README.md) | Branch D findings and E02/central boundary |
| [memory-and-rag/README.md](memory-and-rag/README.md) | Branch E findings and E04/E05/M03/M04 ownership |
| [llm-optimisation/README.md](llm-optimisation/README.md) | Branch F findings and M01 experiment plan |
| [cybersecurity/README.md](cybersecurity/README.md) | Branch G findings, tools, standards and safety boundaries |
| [cloud-and-devops/README.md](cloud-and-devops/README.md) | Branch H free-first development/deployment strategy |
| [module-research/README.md](module-research/README.md) | Module profile method and common criteria |
| [module-research/EXISTING_MODULE_RESEARCH.md](module-research/EXISTING_MODULE_RESEARCH.md) | Profiles for E01–E11 |
| [module-research/SPECIALISED_MODULE_RESEARCH.md](module-research/SPECIALISED_MODULE_RESEARCH.md) | Profiles for M01–M17 |
| [MODULE_TECHNOLOGY_DECISION_MATRIX.md](MODULE_TECHNOLOGY_DECISION_MATRIX.md) | Proposed stack and key reference for every module |
| [MODULE_DEVELOPMENT_ROADMAP.md](MODULE_DEVELOPMENT_ROADMAP.md) | Staged extraction order, priority matrix and schedule estimates |
| [MODULE_RESOURCE_FEASIBILITY.md](MODULE_RESOURCE_FEASIBILITY.md) | Resource class matrix for all 28 modules |
| [RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md](RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md) | Approval decision register and open questions |
| [RISK_REGISTER.md](RISK_REGISTER.md) | Research, architecture, delivery and security risks |
| [SOURCE_REGISTER.md](SOURCE_REGISTER.md) | Source URLs, access dates and limitations |
| [BENCHMARK_INVENTORY.md](BENCHMARK_INVENTORY.md) | Index of all benchmark files in `idea/benchmarks/` — data, dates, git state, limitations |
| [../archive/reports/part-03/PART_03_FINAL_REPORT.md](../archive/reports/part-03/PART_03_FINAL_REPORT.md) | Part 3 report, checkpoint and ChatGPT handover |

## Key conclusions to approve or reject

1. The Part 2 architecture is sound in direction, but it is **not implementation-ready** until the contract gaps and ownership overlaps in the decision register are resolved.
2. Keeping **28 module repositories** as the target is possible only with a strict staged approach. It is too much to build at once for one student working 2–3 focused hours a day. Recommend approving the count as a target, while limiting early work to low-coupling modules and DevPilot.
3. **Approve E11 `skylar-module-research`** as the eleventh existing boundary. The separate research package, egress risks and verification pipeline justify a separate owner; folding it into E05 mixes web acquisition with document RAG.
4. **Keep SentinelMind inside M14** as a mock-only subproject. Do not create a separate repository now.
5. **Choose Option B for DevPilot**: DevPilot is the named product/subsystem inside M12 `skylar-module-software-engineering`. Repository count stays 28. A separate repository is not justified yet.
6. Keep **E09** and **E10** in the central platform for longer. Move only non-enforcement policy/audit helpers and storage adapters after interfaces exist. Central enforcement and vault ownership must stay authoritative.
7. Use the common versioned HTTP contract, with added streaming, idempotency, scoped-token, untrusted-content and contract-test rules. **MCP stays optional.**
8. Start memory/RAG work with SQLite plus NetworkX/JSON prototypes. Do not require Neo4j, FalkorDB or another graph server on the documented laptop.
9. Adopt CPU-first static tools and small libraries: pytest, Gitleaks, Trivy, Semgrep CE and standards such as OWASP ASVS 5.0.0, AISVS 1.01 and the OWASP LLM/Agentic 2026 lists. Avoid heavy observability stacks and archived agent frameworks.
10. The ₹0 development strategy is local-first plus bounded free cloud jobs: GitHub Codespaces for occasional clean Linux/Java checks, GitHub Actions for CI, Kaggle for optional GPU work on public/synthetic data. Do not depend on AWS trial credits or an always-on free server.

## Part 5 additions (2026-12-16)

- [BENCHMARK_INVENTORY.md](BENCHMARK_INVENTORY.md) — canonical index of all benchmark files in `idea/benchmarks/` (added by Part 5 documentation consolidation).
- Fixed a broken link to the Part 3 final report (now `../archive/reports/part-03/PART_03_FINAL_REPORT.md`). **Part 6 update:** all part reports now live in `docs/reports/part-NN/PART_NN_FINAL_REPORT.md`; Parts 1–3 were moved into their numbered subfolders (content unchanged).

## What did not change

- No module repository was created or checked for existence beyond the central `skylar` repository.
- No application source, test, dependency, configuration or ADR was changed.
- No existing file was moved or renamed.
- No implementation status changed in the Phase ledger.
- No secret value was read into a report. Sensitive files remain identified by path only.

## External reference repositories

Canonical catalogue: [`reference-repositories/README.md`](reference-repositories/README.md). Master register: [`reference-repositories/REFERENCE_REPOSITORY_MASTER_REGISTER.md`](reference-repositories/REFERENCE_REPOSITORY_MASTER_REGISTER.md).
