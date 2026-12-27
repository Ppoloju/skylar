# Stage 6 — Engineering and Design

This stage owns engineering standards and implementation-level design rules. Detailed standards remain in `docs/architecture/`.

## Authoritative documents

| Document | Location | Subject |
|---|---|---|
| Engineering standards | [`architecture/ENGINEERING_STANDARDS.md`](../architecture/ENGINEERING_STANDARDS.md) | Language, tooling, coding, config, dependency conventions |
| Repository and module structure standard | [`architecture/REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md`](../architecture/REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md) | Normative module repository layout |
| API and contract engineering standard | [`architecture/API_AND_CONTRACT_ENGINEERING_STANDARD.md`](../architecture/API_AND_CONTRACT_ENGINEERING_STANDARD.md) | Contract engineering rules |
| Module API standard | [`architecture/MODULE_API_STANDARD.md`](../architecture/MODULE_API_STANDARD.md) | Common HTTP contract |
| Module versioning and release policy | [`architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md`](../architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md) | Versioning, compatibility, deprecation |
| Integration and release standard | [`architecture/INTEGRATION_AND_RELEASE_STANDARD.md`](../architecture/INTEGRATION_AND_RELEASE_STANDARD.md) | Stage E integration gates and rollback |
| Standalone execution standard | [`architecture/STANDALONE_EXECUTION_STANDARD.md`](../architecture/STANDALONE_EXECUTION_STANDARD.md) | Running a module without the central repo |
| Security and privacy engineering standard | [`architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md`](../architecture/SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md) | Implementation-level security rules |
| Module security standard | [`architecture/MODULE_SECURITY_STANDARD.md`](../architecture/MODULE_SECURITY_STANDARD.md) | Boundaries, permissions, egress, audit |
| Repository naming and description registry | [`roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`](../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) | Canonical proposed names and descriptions |
| Workflow and governance records | [`roadmap/part-05/README.md`](../roadmap/part-05/README.md) | Development workflow, testing strategy, PR/release workflow |
| Repository templates | [`templates/README.md`](../../templates/README.md) | Module repository and Stage C report templates |
| Contribution rules | [`CONTRIBUTING.md`](../../CONTRIBUTING.md) | Commits, checks, layout, naming/tool-independence policy |
| Documentation standard | [`DOCUMENTATION_STANDARD.md`](../DOCUMENTATION_STANDARD.md) | Documentation ownership and workflow |

## Core engineering conventions

- **Backend:** Python 3.12, FastAPI, Pydantic, SQLAlchemy, Alembic, `uv` workspace.
- **Frontend:** React, TypeScript, Vite, served from the API origin; OpenAPI types generated from `frontend/openapi.json`.
- **Checks:** `cd backend && uv run python scripts/tasks.py check` runs governance, ruff check, ruff format check, mypy and pytest.
- **Modules:** independent repository with own tests, docs, `.env.example`, `module.yaml`, contract tests and CI; no imports from central or other modules.
- **Commits:** short, specific, one logical change; no co-author or AI-attribution trailers.
- **Naming policy:** neutral project-owned names; no AI-tool-specific folders or rule files; shared instructions live only in `CONTRIBUTING.md`.

## Key design boundaries

- Central UI stays central; modules own domain logic and data.
- E09/E10 enforcement and storage stay central longer.
- E08 owns regression evaluation; M02 owns agent trace analysis; M11 owns LLM benchmarking.
- E04 owns canonical memory; M03 owns derived graph indexes.
- E05 owns documents and citations.
- DevPilot is read-only inside M12; SentinelMind is mock-only inside M14.

## Links

- **Upstream:** [System Architecture](../05-system-architecture/README.md)
- **Downstream:** [Implementation](../07-implementation/README.md), [Security and Reliability](../10-security-and-reliability/README.md)
