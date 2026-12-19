# Standalone CPU demo

<Module name> runs without central SKYLAR, the central database and the vault.
This demo proves the module answers on its own, offline, on CPU, in under two
minutes on the baseline laptop (i3-7100U, 16 GB RAM, no GPU).

## Exact commands

```bash
git clone <repo-url> skylar-module-<name>
cd skylar-module-<name>
cp .env.example .env
uv sync --frozen
uv run python scripts/demo.py
```

The demo starts the module on `127.0.0.1:<port>` with a test token, then calls
the contract endpoints in order and prints the results.

## Expected output

Replace the placeholders when the module is built.

```text
health: {"status": "ok", "service": "skylar-module-<name>", ...}
capabilities: <N> capabilities: <namespace.verb>, ...
execute (sync): {"status": "succeeded", "output": {...}, ...}
execute (async): {"status": "accepted", "task_id": "tsk_...", ...}
status: {"status": "succeeded", ...}
cancel: {"task_id": "tsk_...", "status": "cancelling"}
demo finished in <X.X> s, peak RAM about <N> MB
```

## Rules

- No network calls: `MODULE_<NAME>_ALLOWED_HOSTS` stays empty.
- No model download on import or on `/health`.
- Synthetic or public data only; data stays under `${SKYLAR_HOME}/modules/<name>`.
- The same run is repeated on a clean clone for the Stage C report
  (`docs/stage-c-report.md`).
- Record the measured time and peak RAM in `docs/standalone-demo.md` and the
  Stage C report.
