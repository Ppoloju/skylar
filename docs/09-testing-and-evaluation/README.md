# Stage 9 — Testing and Evaluation

This stage owns test evidence, benchmarks, evaluation tooling and verification records.

## Verification evidence

| Source | Location |
|---|---|
| Latest complete verification | [2026-12-26 audit §10](../reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md#10-testing-and-verification) |
| Centralization verification | [2026-12-27 report](../reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md) |
| Implementation ledger gates | [`idea/part-06-implementation-plan.md`](../01-idea-and-vision/idea/part-06-implementation-plan.md) |
| Testing and verification strategy | [`roadmap/part-05/TESTING_AND_VERIFICATION_STRATEGY.md`](../roadmap/part-05/TESTING_AND_VERIFICATION_STRATEGY.md) |
| Security and quality gates | [`roadmap/part-05/SECURITY_AND_QUALITY_GATES.md`](../roadmap/part-05/SECURITY_AND_QUALITY_GATES.md) |
| Final engineering and quality gates | [`roadmap/part-10/FINAL_ENGINEERING_AND_QUALITY_GATES.md`](../roadmap/part-10/FINAL_ENGINEERING_AND_QUALITY_GATES.md) |
| Simulation and acceptance plan | [`roadmap/part-08/PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md`](../roadmap/part-08/PART_09_SIMULATION_AND_ACCEPTANCE_PLAN.md) |
| Simulation master register | [`roadmap/part-09/PART_09_SIMULATION_MASTER_REGISTER.md`](../roadmap/part-09/PART_09_SIMULATION_MASTER_REGISTER.md) |

## How checks are run

- **Backend:** `cd backend && uv run python scripts/tasks.py check` runs repository governance, ruff check, ruff format check, mypy and pytest.
- **Frontend:** `cd frontend && npm test && npm run build && npm run e2e`.
- **Modules:** inside each module folder run ruff format check, ruff check, mypy and pytest.
- **PostgreSQL:** set `SKYLAR_TEST_DATABASE_URL` or `DATABASE_URL`.
- **Real-module browser streams:** set `SKYLAR_E2E_REAL_M12=1` and `SKYLAR_E2E_REAL_LLM=1`.

## Latest recorded results (2026-12-26/27)

- Backend `tasks.py check`: **838 passed, 4 skipped**; ruff/format clean on 219 files; mypy clean on 76 source files. Skips: 3 PostgreSQL tests (no test DB URL) and 1 Windows symlink test.
- E03 module: **113 passed**; M12 module: **100 passed**.
- Frontend Vitest: **62 passed**; build passed; Playwright: **24 passed, 2 skipped** (real-module stream tests gated by env flags).
- Live checks that ran: local Ollama chat and embeddings, Piper TTS and Whisper STT via the voice API, real M12 scan and E03 LLM browser streams, local self-signed HTTPS/TLSv1.3.
- Live checks not run: PostgreSQL in that pass, cloud provider, physical phone, real microphone/speaker hardware.

## Evaluation and benchmarking tooling

Scripts in `backend/scripts/`: `bench.py`, `eval_agents.py`, `eval_memory.py`, `eval_retrieval.py`, `agent_loop_eval.py`, `token_bench.py`, `prompt_curve.py`, `long_prompt_check.py`, `model_compare.py`, `voice_benchmark.py`, `retrieval_scan_bench.py`.

- Benchmark inventory: [`research/BENCHMARK_INVENTORY.md`](../research/BENCHMARK_INVENTORY.md)
- Raw benchmark data: [`idea/benchmarks/`](../01-idea-and-vision/idea/benchmarks/README.md)
- Evaluation fixtures: `backend/scripts/eval/`, `backend/tests/fixtures/`

## Evidence limits

Benchmarks come from one laptop with small samples and are not general claims. No continuous performance-regression gate exists. Tests cover tooling/parsers; live model benchmark runs were not repeated in the last audit.

## Links

- **Upstream:** [Implementation](../07-implementation/README.md)
- **Downstream:** [Releases and Current State](../11-releases-and-current-state/README.md)
