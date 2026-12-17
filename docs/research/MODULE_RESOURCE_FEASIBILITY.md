# Module resource feasibility

Status: **proposed**, based on `setup/environment.md` and the Part 2 hardware document. All 28 modules need a CPU-only demo on the documented laptop. None is implemented.

## 1. Laptop baseline

- Windows 11, Intel Core i3-7100U (2 cores / 4 threads), 16 GB RAM (~6.7 GB free measured).
- Intel HD Graphics 620, no CUDA/ROCm.
- D: drive about 700 GB free; C: about 50 GB free at measurement.
- Measured limits: 1B model comfortable, 3B slow, 7B batch/one-shot only, local training impractical, one loaded model at a time.
- No Docker/Kubernetes on the daily laptop (ADR-017).
- Free-tier constraints from Branch H: cloud is for bounded jobs, not always-on hosting; private data never goes to shared/cloud GPU.

Resource classes used below:

- **Lightweight CPU:** runs beside SKYLAR with small RAM and a short demo.
- **Moderate CPU:** needs a short exclusive slot or small model; demo stays bounded.
- **Heavy CPU:** long-running; only one at a time; seconds to minutes or more expected.
- **Optional GPU:** CPU demo exists; real use benefits from a GPU.
- **Cloud GPU recommended:** local demo is toy/synthetic; meaningful GPU experiments use free cloud with public/synthetic data.

## 2. Matrix for all 28 modules

| ID | Exact repository | Primary class | Additional real-mode class | Heavy flag | Demo footprint (estimate) | Required demo behaviour |
|---|---|---|---|---|---|---|
| E01 | `skylar-module-chat` | Lightweight CPU | Moderate CPU with local model via E03 | No | Low; fake model | Stream/history demo with fake provider |
| E02 | `skylar-module-agent-orchestration` | Lightweight CPU | Moderate CPU with local model via E03 | No | Low; fake model/tools | Bounded agent run with fake tools |
| E03 | `skylar-module-llm` | Moderate CPU | Model load can be Heavy CPU for 7B | Conditional | Low for fake/router; model dependent | Fake provider; optional tiny Ollama |
| E04 | `skylar-module-memory` | Lightweight CPU | — | No | Low; hashing embedder | Scoped memory + hybrid recall fixture |
| E05 | `skylar-module-rag` | Moderate CPU | — | No | Moderate for small PDF/DOCX | Ingest tiny synthetic docs + retrieve/cite |
| E06 | `skylar-module-voice` | Moderate CPU | Optional Whisper/Piper model | Conditional | Low fake; model dependent real | Fake STT/TTS demo; optional tiny models |
| E07 | `skylar-module-tools` | Lightweight CPU | Tool execution can be arbitrary | No (gate limits) | Low; fake tools/temp workspace | Approval + confinement demo |
| E08 | `skylar-module-evaluation` | Lightweight CPU | Model benchmarks can be Moderate CPU | No in fake mode | Low | Deterministic fake eval/report |
| E09 | `skylar-module-security` | Lightweight CPU | — | No | Low | Policy/audit/backup fixtures |
| E10 | `skylar-module-data` | Lightweight CPU | PostgreSQL optional service | No | Low (SQLite) | Temp SQLite migration/backup verify |
| E11 | `skylar-module-research` | Lightweight CPU | Live web depends on network | No | Low fixture; network bounded | Fake search + fixture pages/verify |
| M01 | `skylar-module-llm-optimisation` | Moderate CPU | **Optional GPU; Cloud GPU recommended** for large experiments | No in fixture demo | Low fake; model dependent | Recorded/fake benchmark + token ledger |
| M02 | `skylar-module-agent-evaluation` | Lightweight CPU | — | No | Low | Replay synthetic traces/report |
| M03 | `skylar-module-adaptive-memory` | Moderate CPU | **Optional GPU** for extraction | No for small graphs | Moderate small graph | SQLite/NetworkX synthetic notes |
| M04 | `skylar-module-multimodal` | Moderate CPU | **Optional GPU**; heavy CPU for batches | No demo | Low fake; moderate tiny model | Synthetic fixtures + fake encoder |
| M05 | `skylar-module-federated-learning` | Lightweight CPU (toy) | **Cloud GPU recommended** for real training | No demo | Low | 2–5 simulated clients, tiny tabular model |
| M06 | `skylar-module-industrial-anomaly` | Moderate CPU | **Optional GPU** for vision | No on tiny fixtures | Low–moderate | Synthetic sensor series + tiny images |
| M07 | `skylar-module-multilingual-nlp` | Moderate CPU (demo) | **Optional GPU** for larger models | No demo | Low–moderate | Synthetic phrase sets + rule/fake adapter |
| M08 | `skylar-module-mlops` | Lightweight CPU (tracking) | **Cloud GPU recommended** for training | No tracking | Low | SQLite experiment + tiny training demo |
| M09 | `skylar-module-explainable-ai` | Lightweight–Moderate CPU | **Optional GPU** for large models | No | Low | Synthetic tabular classifier/report |
| M10 | `skylar-module-rl-decision` | Lightweight CPU (toy) | **Cloud GPU recommended** for larger training | No toy | Low | Tiny grid-world/tabular policy |
| M11 | `skylar-module-llm-benchmarking` | Lightweight CPU (fake) | External service for hosted models; moderate CPU with local model | No fake | Low | Fake model + tiny versioned dataset |
| M12 | `skylar-module-software-engineering` | Lightweight CPU (static) | Moderate CPU with local LLM | No | Low–moderate on sample repo | Offline tiny repo scan + report |
| M13 | `skylar-module-cloud-devops` | Lightweight CPU | External cloud only if explicitly enabled | No | Low | Synthetic IaC/Dockerfile/CI fixtures |
| M14 | `skylar-module-security-compliance` | Lightweight CPU (base scan) | **Heavy CPU** for SentinelMind Python+Java; optional cloud GPU only for research training | **Yes for SentinelMind only** | Low base; heavy SentinelMind | Synthetic manifest/SBOM + mock-only SentinelMind guard |
| M15 | `skylar-module-agent-security` | Lightweight CPU | — | No | Low | Mock agent/tool injection suite |
| M16 | `skylar-module-video-intelligence` | **Heavy CPU** | **Optional GPU; Cloud GPU recommended** for real-time/multi-camera | **Yes** | Low on tiny clip (few frames) | Synthetic clip analysis, not real-time |
| M17 | `skylar-module-recommendation-rl` | Lightweight–Moderate CPU | **Cloud GPU recommended** for LLM fine-tuning | No demo | Low | Synthetic catalog + simulated feedback |

## 3. Scheduling and isolation rules

1. Start modules on demand. Stop idle modules after a configured timeout.
2. Run **only one heavy workload at a time**. Heavy: M16 real analysis, SentinelMind Java+Python services, large local model runs, training jobs.
3. Ollama keeps one loaded model at a time on this laptop.
4. A module declares `resources.class`, RAM estimate, GPU need, heavy flag and expected runtime in `/capabilities`.
5. If resources are unavailable, return `busy` or a bounded queued task, not an unbounded wait.
6. Long jobs are async with status/cancel and cleanup.
7. Every module passes tests offline in CPU demo mode. No GPU or model download is required for CI.
8. Cloud GPU runs are explicit, opt-in, bounded, and use public/synthetic data only.
9. Do not start all modules at once. The central registry manages slots and idle stop.
10. Heavy subprojects inside a module (SentinelMind in M14) are separately flagged and started only when requested.

## 4. CPU demo expectations

| Demo type | Target on laptop |
|---|---|
| Fake/model-free demo (most modules) | Seconds to under 1 minute |
| Tiny local model / parser / graph demo | A few seconds to a few minutes |
| Heavier CPU demo (a few video frames, small benchmark) | Bounded minutes; documented limits |
| SentinelMind / M16 real mode | On-demand only; not default; RAM/VRAM documented; one at a time |

## 5. Storage rules

- Code, SQLite databases, logs, caches and outputs stay under project or configured module data folder, never in Git.
- Model weights and datasets live outside Git (for example under D: or a configured external directory).
- Document source, licence, size and checksum for downloaded models/datasets.
- Default to tiny CPU models and synthetic fixtures.
- 13B+ local models are out of scope on this laptop; 7B is batch/one-shot only.
- Optional graph/observability databases are not part of the baseline.

## 6. Hardware upgrade note

The only practical RAM upgrade on the documented laptop is 32 GB. It gives more room, not more compute. Local fine-tuning and faster 7B use need a newer machine with a 6 GB+ NVIDIA GPU. Until then, free cloud GPU jobs cover bounded experiments with public/synthetic data.
