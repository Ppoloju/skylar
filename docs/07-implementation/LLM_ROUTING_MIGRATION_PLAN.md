# LLM Routing Migration Plan (ADR-028)

Central `backend/packages/llm` is the losing side. E03 (`skylar-module-llm`) owns LLM routing. This plan moves central chat onto E03 behind the `USE_MODULE_LLM` flag and retires the legacy package.

## Current state

- Central chat uses `packages/llm` (`FakeProvider`, `OllamaProvider`, `CloudProvider`, `Router`).
- E03 is optional and is reached only through `backend/api/skylar_api/adapters/llm.py`.
- `USE_MODULE_LLM=0` keeps the legacy path as the default.

## Migration steps

1. **Flag on in dev.** Set `USE_MODULE_LLM=1` with E03 running. Confirm health and stream routes work.
2. **Parity tests.** Add tests that run the same chat scenarios through both paths and compare output shape and error handling.
3. **Down-module test.** Stop E03 and assert central returns a clean 503 without crashing.
4. **Switch default.** Change the default to `USE_MODULE_LLM=1` once parity evidence is recorded.
5. **Deprecate.** Mark `packages/llm` as deprecated in code and docs. Allow only bug fixes.
6. **Remove.** Delete `packages/llm` and its tests only after one full release cycle with the flag on by default.

## Exit criteria

- All backend tests pass with `USE_MODULE_LLM=1`.
- Frontend build passes.
- Down-module case verified.
- Parity evidence recorded in this document.

## Rollback

Set `USE_MODULE_LLM=0` to return to the legacy path. No data migration is needed.