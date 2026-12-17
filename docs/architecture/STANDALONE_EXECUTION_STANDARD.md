# Standalone execution standard

Status: **proposed**. Every module repository must meet this standard before central integration.

## 1. Definition of standalone

A module is standalone when a user can run its main capability without cloning, importing or running the central `skylar` repository and without access to the central vault, database or secrets.

## 2. Required user flow

1. Clone the module repository.
2. Read `README.md`.
3. Install dependencies with the repository's own lock file.
4. Copy `.env.example` to `.env` and set local values.
5. Start the module with one documented command.
6. Call `GET /health`, `GET /capabilities` and at least one capability.
7. Run the module test suite.
8. Read logs and task status in the module's own local folder.
9. Stop the module with one documented command.

This flow must be shown in `docs/standalone-demo.md` with exact commands for the module's stack.

## 3. Standard commands and configuration

Python modules use `uv`. Example only:

```bash
cp .env.example .env
uv sync
uv run skylar-module-example
```

Tests:

```bash
uv run pytest
```

Configuration names use the module prefix, for example `MODULE_EXAMPLE_PORT`, `MODULE_EXAMPLE_DATA_DIR`. Do not reuse central secret names. `.env.example` contains names and safe defaults only.

Default port allocation is documented per module. Ports must be configurable and bound to `127.0.0.1` by default.

## 4. Demo modes

Every module provides a **lightweight CPU-compatible demo mode**:

- Uses synthetic or tiny public fixtures.
- Does not require a GPU.
- Does not download large models or datasets during the default test run.
- Runs in a few seconds to a few minutes on the documented laptop.
- Shows a clear output and, where useful, a sample API request.

Optional heavier modes are clearly marked:

- Local model mode.
- GPU mode.
- Cloud GPU mode.
- Live external service mode.

Heavy or external modes must require explicit configuration and must not be the default.

## 5. Repository independence

Forbidden inside a module repository:

- Imports from `skylar`, `skylar_api`, `core`, `llm`, `memory`, `tools`, `voice`, `research`, `skylar_agents`, `presence`, or another module repository.
- Reading `${SKYLAR_HOME}` central paths.
- Reading the central `backend/.env` or `backend/data/skylar.db`.
- Assuming the SKYLAR backend is running.
- Depending on the central `openapi.json` without a pinned contract copy.

Allowed:
- Its own packages and source.
- The common HTTP contract, copied or pinned as a contract test fixture.
- Optional external services that the module documents and that are disabled by default.

## 6. Process, logs and status

- Each module runs as its own process.
- Logs go to stdout or a module-local file.
- Local runtime data goes to a configured data directory, never into Git.
- Status is visible through `/health`, `/capabilities` and `/v1/status/{task_id}`.
- Stop is graceful: stop accepting work, cancel or finish active tasks safely, close workers and release models.
- A module process must not stop or restart other modules.

## 7. Model and dataset handling

- Do not commit model weights, large datasets, voice files or private data.
- Provide download scripts or documented external paths.
- Pin model version and licence in documentation.
- Validate checksums where practical.
- Make network download an explicit step, not automatic on import.
- Test suites use fake or tiny fixtures, not live model downloads.

## 8. Resource declarations

Each module declares its resource class and needs in `/capabilities` and `docs/hardware.md`. See [MODULE_HARDWARE_FEASIBILITY.md](MODULE_HARDWARE_FEASIBILITY.md).

The declaration includes:
- CPU cores suggested and minimum.
- RAM estimate for demo and heavy modes.
- GPU requirement: none, optional or required.
- Heavy flag.
- Expected runtime for the demo.
- External network or service needs.

## 9. Standalone verification checklist

A module passes Stage C only when all are true:

- [ ] Clean clone installs from its own lock file.
- [ ] `.env.example` is complete and contains no secrets.
- [ ] `/health` returns 200 without loading a heavy model.
- [ ] `/capabilities` matches the common contract.
- [ ] At least one capability runs in CPU demo mode.
- [ ] One async task can start, poll status and cancel.
- [ ] Errors use the common envelope.
- [ ] Auth rejects missing/wrong token where enabled.
- [ ] Unit and contract tests pass offline.
- [ ] No private data, models or secrets are in Git.
- [ ] Logs can be located and contain no secret values.
- [ ] Stop command exits cleanly and releases child processes.
- [ ] README identity statement is present.
- [ ] Hardware needs and optional heavy modes are documented.

## 10. Stage C output

For each module, record:
- Repository URL and commit/tag tested.
- OS and Python/tool versions.
- Commands run and results.
- Resource use in demo mode.
- Known limits and prerequisites.
- Contract version tested.
