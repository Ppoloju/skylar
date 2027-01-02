# Stage 5 — System Architecture

This stage owns system architecture, including AI/LLM architecture and the module ecosystem target design.

## Authoritative documents

| Document | Location | Subject |
|---|---|---|
| Master architecture | [`architecture/SKYLAR_MASTER_ARCHITECTURE.md`](../architecture/SKYLAR_MASTER_ARCHITECTURE.md) | Ecosystem, boundaries, trust zones, development stages |
| Architecture index | [`architecture/README.md`](../architecture/README.md) | Full list of architecture and standard documents |
| Existing module catalog | [`architecture/EXISTING_MODULE_CATALOG.md`](../architecture/EXISTING_MODULE_CATALOG.md) | E01–E11 boundaries, sources, contracts |
| Specialised module catalog | [`architecture/SPECIALISED_MODULE_CATALOG.md`](../architecture/SPECIALISED_MODULE_CATALOG.md) | M01–M17 scope, technology, boundaries |
| Module API standard | [`architecture/MODULE_API_STANDARD.md`](../architecture/MODULE_API_STANDARD.md) | Common HTTP contract, auth, errors, async |
| Module registry architecture | [`architecture/MODULE_REGISTRY_ARCHITECTURE.md`](../architecture/MODULE_REGISTRY_ARCHITECTURE.md) | Registry, discovery, routing, health, scheduling |
| Module token design | [`architecture/MODULE_TOKEN_DESIGN.md`](../architecture/MODULE_TOKEN_DESIGN.md) | Scoped tokens, rotation, revocation, storage |
| Module dependency matrix | [`architecture/MODULE_DEPENDENCY_MATRIX.md`](../architecture/MODULE_DEPENDENCY_MATRIX.md) | Required/optional dependencies and ownership |
| Module data ownership | [`architecture/MODULE_DATA_OWNERSHIP.md`](../architecture/MODULE_DATA_OWNERSHIP.md) | Data classes and sharing rules |
| Integration strategy | [`architecture/FINAL_INTEGRATION_STRATEGY.md`](../architecture/FINAL_INTEGRATION_STRATEGY.md) | Integration steps and central changes |
| Wave 0 foundation | [`architecture/WAVE_0_FOUNDATION.md`](../architecture/WAVE_0_FOUNDATION.md) | Frozen contract, templates, registry example |
| Frozen contract v1.0.0 | [`contracts/modules/v1/CONTRACT.md`](../../contracts/modules/v1/CONTRACT.md) | HTTP contract, schemas, fixtures, test kit |
| Module repository plan | [`architecture/MODULE_REPOSITORY_PLAN.md`](../architecture/MODULE_REPOSITORY_PLAN.md) | Repository names, contents, submodule proposal |

## High-level architecture

```text
Browser (React page)
        |
        v
FastAPI service (chat, memory, research, voice, agents, tools, audit)
        |
        +--> local Python packages (LLM, memory, tools, research, agents)
        +--> SQLite (default) or PostgreSQL
        +--> optional local services on 127.0.0.1
                Ollama, speech tools, E03 LLM module, M12 DevPilot module
```

- Central `skylar` owns the user token, vault, platform audit log, module registry, policy enforcement and module lifecycle.
- Modules are independent HTTP services on loopback with their own data folder and bearer token. They never read the central database or vault.
- Modules are off by default and need explicit flags and configuration.
- Modules communicate only through versioned contracts.

## AI / LLM architecture

- **Central current path:** `backend/packages/llm/` provides providers (fake, Ollama, optional cloud), router with timeout/retry/fallback/budget and model selection. Prompt files are versioned in `backend/prompts/` and loaded by `backend/packages/core/core/prompts.py`.
- **E03 module (`skylar-module-llm`):** independent provider/router/embedding service behind contract v1. Central chat uses E03 through its HTTP adapter when `USE_MODULE_LLM=1` and `SKYLAR_NETWORK_ALLOWED=1`; without that flag it uses central `packages/llm`.
- **Embeddings:** central `memory/embed.py` has `OllamaEmbedder` and `HashingEmbedder`; the E03 module also exposes embeddings. Moving embedding adapters behind E03 is remaining work.
- **Agents:** `backend/packages/agents/skylar_agents/` implements the agent loop, coordinator, task board, budgets and taint checks; the agent loop calls tools through the E07 permission gate.
- **Agent definitions and skills:** `backend/agents/*/AGENTS.md` (runtime product files) and `backend/skills/*/SKILL.md`.
- **Module AI:** M03 plans GraphRAG (not implemented); M11 plans LLM benchmarking; M01 plans optimisation experiments. None replaces E03 routing.

## Architecture status

**Target architecture with partial implementation.** Contract v1.0.0 frozen; registry loader, process helper, token management, gateway scope checks, thin M12/E03 adapters, health poller, on-demand scheduler, generic router with retry, fallback, circuit breakers and metrics, and the registry API exist. E11 `skylar-module-research` exists as a standalone module with Stage C passed and is registered as a submodule, but it has no central adapter and no enabled record yet; central `/api/research` still uses the monolith package. The E03 and M12 live loopback tests pass. Registering a module needs a token hash in `config/modules.yaml`; the generic `POST /api/modules/{module_id}/execute` and `GET /api/modules/{module_id}/status/{task_id}` routes call any enabled module, and central chat uses E03 when its flag and the network switch are on (else `backend/packages/llm`).

## Links

- **Upstream:** [Requirements and Scope](../03-requirements-and-scope/README.md), [Planning and Feasibility](../04-planning-and-feasibility/README.md)
- **Downstream:** [Engineering and Design](../06-engineering-and-design/README.md), [Modules and Integration](../08-modules-and-integration/README.md)
