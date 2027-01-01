# Modules

Optional, isolated sub-modules of the master project. The rules are Section 15.10 of
[`../idea/README.md`](../docs/01-idea-and-vision/idea/README.md) and [`../docs/architecture/README.md`](../docs/architecture/README.md).

- No imports between a module and the core apps, or between modules.
- The core never needs a module to run; deleting the folder must not break SKYLAR.
- Each module keeps its data under `SKYLAR_HOME/modules/<repo>` and never gets the vault or
  the core database.
- A module declares its permissions and resources in `module.yaml`; the core enforces them.
- Anything that changes something is mock-only until a human approves each action.

Current contents:

- `modules/sentinelmind/` — specification only, not runnable. It is the research subproject planned inside M14 (`mode: mock_only`, `allowed_hosts: []`).
- `modules/skylar-module-llm/` — independent Git repository for E03 (`Ppoloju/skylar-module-llm`, version 0.1.0, contract v1.0.0).
- `modules/skylar-module-software-engineering/` — independent Git repository for M12 (`Ppoloju/skylar-module-software-engineering`, version 0.1.0, contract v1.0.0) with the read-only DevPilot subsystem.

The two `skylar-module-*` folders match the approved repository names and are Git submodules registered in the central `.gitmodules`. The central application does not need either module to run. Exact paths, remotes and pinned commits are in [`MODULE_REPOSITORY_PLAN.md`](../docs/architecture/MODULE_REPOSITORY_PLAN.md) §11. See the [complete audit](../docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md).

The central app configures both optional modules through typed `Settings` and `backend/.env.example`: `USE_MODULE_M12`, `SKYLAR_MODULE_M12_URL`, `SKYLAR_MODULE_M12_TOKEN`, the M12 timeout/retry settings and data folder, and the matching `USE_MODULE_LLM`, `SKYLAR_MODULE_LLM_URL`, `SKYLAR_MODULE_LLM_TOKEN` and data folder. Tokens stay empty in the example; rotate real tokens with `backend/scripts/module_tokens.py`. `config/modules.yaml` has enabled `llm` and `m12` records with checkouts at `${SKYLAR_HOME}/modules/skylar-module-llm` and `${SKYLAR_HOME}/modules/skylar-module-software-engineering` (`SKYLAR_HOME` defaults to the repository root). Their `auth.token_hash` values are `${SKYLAR_MODULE_LLM_TOKEN_HASH}` and `${SKYLAR_MODULE_M12_TOKEN_HASH}` placeholders, resolved from the shell or `backend/.env`, so no token hash is stored in tracked files. The central gateway checks each record's `auth.scopes` before calling the module, and the scheduler starts the module process from its `start` block. Each module's ignored `.env` file holds its settings and token hash; the plain runtime token stays in the ignored runtime token directory. All paths follow the repository naming policy in [`CONTRIBUTING.md`](../CONTRIBUTING.md).
