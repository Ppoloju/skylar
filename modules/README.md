# Modules

Optional, isolated sub-modules of the master project. The rules are Section 15.10 of
[`../idea/README.md`](../idea/README.md).

- No imports between a module and the core apps, or between modules.
- The core never needs a module to run; deleting the folder must not break SKYLAR.
- Each module keeps its data under `SKYLAR_HOME/modules/<name>` and never gets the vault or
  the core database.
- A module declares its permissions and resources in `module.yaml`; the core enforces them.
- Anything that changes something is mock-only until a human approves each action.

`modules/sentinelmind` is specified but not implemented. Empty directories are not committed,
so each folder has a short README saying what belongs there.
