# Modules

Optional, isolated sub-modules of the master project. The rules are Section 15.10 of
[`../idea/README.md`](../idea/README.md) and [`../docs/architecture/README.md`](../docs/architecture/README.md).

- No imports between a module and the core apps, or between modules.
- The core never needs a module to run; deleting the folder must not break SKYLAR.
- Each module keeps its data under `SKYLAR_HOME/modules/<name>` and never gets the vault or
  the core database.
- A module declares its permissions and resources in `module.yaml`; the core enforces them.
- Anything that changes something is mock-only until a human approves each action.

Current contents:

- `modules/sentinelmind/` — specification only, not runnable. It is the research subproject planned inside M14 (`mode: mock_only`, `allowed_hosts: []`).
- `modules/skylar-module-llm/` — independent Git repository for E03 (`Ppoloju/skylar-module-llm`, version 0.1.0, contract v1.0.0).
- `modules/skylar-module-software-engineering/` — independent Git repository for M12 (`Ppoloju/skylar-module-software-engineering`, version 0.1.0, contract v1.0.0) with the read-only DevPilot subsystem.

The two `skylar-module-*` folders match the approved repository names. They are untracked nested Git repositories in the central checkout and are **not** registered Git submodules: the central repository has no `.gitmodules`. The central application does not need either module to run. See the [complete audit](../docs/reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md).
