# Module hardware feasibility

Status: **proposed**, based on the Part 1 audit and `setup/environment.md`.

## 1. Documented laptop baseline

- Intel Core i3-7100U, 2 cores / 4 threads, 2.40 GHz.
- 16 GB RAM (about 6.66 GB free while measured).
- Intel HD Graphics 620, no CUDA or ROCm.
- Windows 11, native process, no containers.
- Measured useful limits: 1B model comfortable; 3B slow; 7B batch/one-shot only; local training not practical; one loaded model at a time is enforced in Ollama settings.
- The project is free-first. Cloud GPU is optional only for explicit experiments and must not carry private data by default.

## 2. Resource classes

| Class | Meaning on this laptop |
|---|---|
| Lightweight CPU | Runs alongside central SKYLAR with small RAM and short demo |
| Moderate CPU | Needs a short exclusive slot or small model; demo mode must stay bounded |
| Heavy CPU | Long-running; only one at a time; expect minutes or more |
| Optional GPU | Works on CPU in demo mode; real use benefits from a GPU |
| Cloud GPU recommended | Local demo is toy/synthetic; meaningful experiments use free cloud GPU with public/synthetic data |
| External service required | Main live capability needs a configured external service; offline demo must still exist |

## 3. Existing modules

| Module | Demo class | Heavy flag | Notes |
|---|---|---|---|
| E01 Chat | Lightweight CPU | No | Uses E03 model; model itself is the load |
| E02 Agent orchestration | Lightweight CPU | No | Depends on E03/E07; step and token budgets bound use |
| E03 LLM | Moderate CPU | No for router; model load can be heavy | Ollama handles model loading; one model at a time |
| E04 Memory | Lightweight CPU | No | Hashing embedder for demo; Ollama embedding for real use |
| E05 RAG | Moderate CPU | No for small documents | PDF parsing and embedding grow with corpus |
| E06 Voice | Moderate CPU | Optional model | Whisper tiny and Piper worker are CPU-friendly; models external |
| E07 Tools | Lightweight CPU | No | Command execution can be arbitrarily heavy; gate limits matter |
| E08 Evaluation | Lightweight CPU | No in fake mode | Live model benchmarks can be heavy; run on demand |
| E09 Security | Lightweight CPU | No | Cross-cutting; must stay fast and always available |
| E10 Data | Lightweight CPU | No | SQLite light; PostgreSQL external optional |
| E11 Research | Lightweight CPU | No in fixture mode | Live web fetch depends on network; bounded |

## 4. New specialised modules

| Module | Demo class | Heavy flag | Optional/real mode |
|---|---|---|---|
| M01 LLM optimisation | Moderate CPU | No in fixture demo | Optional GPU; cloud GPU recommended for large quantisation/benchmark runs |
| M02 Agent evaluation | Lightweight CPU | No | Replay traces; live eval depends on agent/model |
| M03 Adaptive memory | Moderate CPU | No for small graphs | Optional GPU for extraction; optional Neo4j not recommended on this laptop |
| M04 Multimodal | Moderate CPU demo | No | Optional GPU; heavy CPU for batches |
| M05 Federated learning | Lightweight CPU toy | No | Cloud GPU recommended for real training |
| M06 Industrial anomaly | Moderate CPU | No on tiny fixtures | Optional GPU for vision; heavy CPU for long histories |
| M07 Multilingual NLP | Moderate CPU demo | No | Optional GPU for larger models |
| M08 MLOps | Lightweight CPU tracking | No | Moderate CPU for tiny pipeline; cloud GPU recommended for training |
| M09 Explainable AI | Lightweight to moderate CPU | No | Optional GPU for large models |
| M10 RL decision | Lightweight CPU toy | No | Moderate CPU for small runs; cloud GPU recommended for larger |
| M11 LLM benchmarking | Lightweight CPU with fake model | No | External service required only for hosted comparison; moderate CPU with local model |
| M12 Software engineering | Lightweight CPU static mode | No | Moderate CPU with local LLM |
| M13 Cloud DevOps | Lightweight CPU static mode | No | External service required only for live cloud inspection; disabled by default |
| M14 Security compliance | Lightweight CPU scan | SentinelMind heavy only when started | SentinelMind Java + Python is heavy; mock-only |
| M15 Agent security | Lightweight CPU | No | Mock agents/tools only |
| M16 Video intelligence | Heavy CPU / optional GPU | Yes | CPU demo on a few frames; cloud GPU recommended for real-time/multi-camera |
| M17 Recommendation RL | Lightweight to moderate CPU | No | Cloud GPU recommended for LLM fine-tuning research; external LLM optional |

## 5. Platform scheduling rules

1. Modules start on demand. Idle modules stop after a configurable timeout.
2. Only one heavy workload runs at a time.
3. Ollama keeps one loaded model at a time on this laptop.
4. The scheduler reserves RAM/CPU estimates before starting a heavy task.
5. If a request cannot run, it returns `busy` or a bounded queued task, not an unbounded wait.
6. Long jobs use async tasks with status and cancellation.
7. Each module has a CPU demo mode that runs offline with small synthetic fixtures.
8. No module requires a GPU to pass its baseline test suite.
9. Cloud GPU jobs are explicit, opt-in and never default.
10. Do not run all modules at once.

## 6. Model and dataset storage

- Keep models and datasets outside Git, for example under a configured data drive.
- Document download source, size, licence and checksum.
- Prefer tiny CPU models for demo.
- On this laptop, 7B models are batch/one-shot only; 13B+ local models are out of scope.
- Vector databases, graph databases and JVM services consume RAM; they are optional and must start on demand. SQLite/in-memory prototypes come first.

## 7. Upgrade note

The documented baseline has no GPU upgrade path on this laptop body. The practical hardware upgrade is 32 GB RAM. A newer machine with a 6 GB+ NVIDIA GPU is the real unlock for local fine-tuning and faster 7B use. Until then, free cloud GPU jobs cover training experiments with public or synthetic data only.
