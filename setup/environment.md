# This laptop, measured

Everything below was read from the machine on **2 December 2026**, not copied
from a product page. If you change hardware, re-measure before trusting it.

## The hardware

| Item | Measured value | What it decides |
|---|---|---|
| Model | Dell Vostro 14-3468 | A 2017-era 14" office laptop |
| CPU | Intel Core i3-7100U, 2 cores / 4 threads, 2.40 GHz, 3 MB cache | Every token is generated on these two cores |
| RAM | 16 GB (2 × 8 GB DDR4-2667, both slots full) | One 7B model at a time, or a 1B model plus the app |
| GPU | Intel HD Graphics 620, 1 GB shared | No CUDA, no ROCm, no usable acceleration |
| OS | Windows 11 Home, build 10.0.26200 | Native Windows first (ADR-009) |
| WSL | WSL 2 with Ubuntu installed | Available, but the microphone and the desktop sprite belong to native Windows |
| Disk | C: 239 GB total / 50 GB free · D: 759 GB total / **700 GB free** · E: 241 GB / 226 GB free | Code, models, datasets and the database go on **D:** |
| Free RAM while writing this | **6.66 GB of 15.87 GB** | The headroom a model actually has |

## What that means, in one paragraph

This is a two-core, no-GPU machine with 16 GB of RAM. It runs a **1B model
comfortably**, a **3B model slowly**, and a **7B model for batch work only**.
Everything that needs a GPU — training, fine-tuning, large-model inference,
batch embeddings over thousands of files — happens on a free cloud GPU
(see [`free-gpu.md`](free-gpu.md)). Nothing in SKYLAR's design requires a GPU
on this laptop; the design was chosen around this machine.

## The measured numbers that drive the choices

Chat, 160 output tokens, from Appendix L of `idea/part-10-appendices-g-m.md`:

| Model | Size on disk | First token | Speed | 160 tokens |
|---|---|---|---|---|
| `llama3.2:1b` | 1.3 GB | 0.47 s | **12.1 tok/s** | 8.6 s |
| `llama3.2:3b` | 2.0 GB | — | ~5.5 tok/s | ~29 s |
| `gemma3n` | 7.5 GB | 1.66 s | 4.3 tok/s | 18.1 s |
| `qwen2.5-coder:7b` | 4.7 GB | 1.44 s | 3.6 tok/s | 24.7 s |
| `codegemma` | 5.0 GB | 2.48 s | 2.9 tok/s | 19.3 s |

Voice, measured end to end: 2.5 s from question to first spoken word against a
5 s target; Whisper `tiny.en` transcribes a 2 s clip in ~1.2 s on two threads;
the resident Piper worker speaks at real-time factor 0.18.

Prompt length, measured with `scripts/prompt_curve.py` (the T2 track):

| Model | Prompt | Time to first token | Cost per 1k input tokens |
|---|---|---|---|
| `llama3.2:3b` | 318 tok | 26.3 s | 45.2 s |
| `llama3.2:3b` | 1,000 tok | 55.9 s | 48.4 s |
| `llama3.2:3b` | 1,972 tok | 102.0 s | 48.6 s |
| `qwen2.5-coder:7b` | 321 tok | 53.8 s | 104.0 s |
| `qwen2.5-coder:7b` | 1,969 tok | 237.9 s | 111.4 s |

**The single most important number here:** on this CPU a 1,000-token prompt costs
about **48 seconds of prefill on a 3B model** before a single token appears. That
is why the project is graph-first and prompt-frugal (Part 2, Section 5) and why
`llama3.2:1b` is the default rather than the "better" 3B. Prompt size is not a
style preference on this machine; it is the latency budget.

## Decisions taken from these numbers

| Decision | Choice | Reason |
|---|---|---|
| Default chat model | `llama3.2:1b` (Q4) | Only model that feels like conversation: ~0.5 s to first token |
| Quality model | `llama3.2:3b` | Better answers, ~5.5 tok/s; use for one-shot questions, not voice |
| Coding helper | `qwen2.5-coder:7b` | Slow, but used for isolated questions outside the chat loop |
| Embeddings | `nomic-embed-text` | 274 MB, 5–9 embeddings/s, fully local |
| Speech in | faster-whisper `tiny.en`, 2 threads | 1.2 s per clip; 4 threads measured slower |
| Speech out | Piper `en_US-ljspeech-medium` (public domain; replaced Lessac on 19 Dec 2026), resident worker | 0.3–0.6 s per reply instead of 2.4–4.0 s per CLI call |
| Database | SQLite file on D: | One user, one process; PostgreSQL only through `DATABASE_URL` |
| Containers | None | Docker would take RAM the model needs (ADR-017) |
| Loaded models | 1 at a time | Two large models made Ollama return HTTP 500 on 16 GB |
| Where data lives | `D:\skylar\backend\data`, `workspace`, `voices` | 700 GB free; C: has 50 GB |

Ollama settings that follow from the RAM limit (already in Part 5, Section 15.8):

```
OLLAMA_MAX_LOADED_MODELS=1
OLLAMA_NUM_PARALLEL=1
OLLAMA_KEEP_ALIVE=2m
OLLAMA_MODELS=D:\SkylarData\ollama
```

## What is installed today

| Tool | Version | Note |
|---|---|---|
| Python | 3.12.13 | Always through `uv`, never globally |
| uv | 0.11.19 | Installs and runs every Python task |
| Node.js / npm | 24.12.0 / 11.6.2 | Builds and tests the page |
| Ollama | 0.40.19 | Models: `llama3.2:1b`, `llama3.2:3b`, `gemma3n`, `qwen2.5-coder:7b`, `codegemma`, `nomic-embed-text` |
| Git | 2.56.0.windows.2 | Git Bash supplies `bash` for the scripts |
| WSL 2 | Ubuntu | Optional; not the project's target |

Gaps worth closing, in order of value:

1. **RAM.** 2 × 16 GB DDR4-2667 SO-DIMMs would take this to 32 GB for the price
   of two sticks, and make a 7B model usable for chat (memory is the ceiling, not
   compute). It does not add speed, only room.
2. **VS Code Python tooling.** Python, Pylance and Ruff extensions (task 0.6).
3. **Nothing else.** A GPU cannot be added: the i3-7100U has no Thunderbolt 3 and
   the Vostro has no discrete-GPU option, so an eGPU is not a path on this body.

## What is honestly not possible here

| Want | Verdict | Why |
|---|---|---|
| Chat with a 1B/3B model | **Yes** | Measured above |
| Always-on voice in and out | **Yes** | 2.5 s measured against a 5 s target |
| 7B/8B as a conversational default | **No** | 2–4 tok/s and 45–110 s prefill per 1k tokens |
| 13B+ models | **No** | 16 GB total RAM cannot hold the weights plus the app |
| Fine-tuning even a 1B model | **No, locally** | CPU-only training is ~100× too slow; use a free T4 |
| Training any model from scratch | **No** | See [`agentic-ai.md`](agentic-ai.md) for the arithmetic |
| Running a local vector database, Elasticsearch, Neo4j and Redis together | **No** | They would consume the RAM the model needs; Section 18 defers them |
| Docker / Kubernetes | **No** | Not on this machine (ADR-017) |

## The upgrade that is actually worth it

1. **32 GB RAM** — the only change that widens what can run.
2. **Keep 60+ GB free on C: and everything else on D:** — Windows slows down badly
   when the system drive is full, and the model cache is large.
3. **A newer laptop with a 6 GB+ NVIDIA GPU** is the real unlock for local
   fine-tuning and 7B chat. Until then, free cloud GPUs cover training and the
   laptop covers conversation.
