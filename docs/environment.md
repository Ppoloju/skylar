# Environment

What is installed on the machine SKYLAR is developed on, checked on 21 November
2026 from Git Bash. ADR-009 explains why this is native Windows rather than WSL.

| Tool | Version | Notes |
|---|---|---|
| Windows | 10.0.26200.9974 | Native, not WSL |
| Python | 3.12.13 | Run through `uv`, never globally |
| uv | 0.11.19 | One command for install, tasks and tools |
| Git | 2.56.0.windows.2 | Git Bash provides `bash` for `scripts/gitleaks.sh` |
| Node.js | 24.12.0 | Needed from Phase 5 (React) |
| npm | 11.6.2 | Comes with Node |
| Docker | CLI 29.4.3 | Docker Desktop; `docker run --rm hello-world` exited 0 on 22 Nov 2026 (the daemon is stopped when not needed) |
| Ollama | 0.40.16 | Local models below |
| VS Code | 1.147.0 | Extensions: WSL, Docker, Dev Containers, ESLint, Prettier, GitLens |
| NVIDIA GPU | none | `nvidia-smi` is absent, so all inference is CPU |

## Local models

| Model | Size | Use |
|---|---|---|
| `llama3.2:1b` | 1.3 GB | Default chat model; fastest measured on this CPU |
| `gemma3n:latest` | 7.5 GB | Slower, used for the Phase 2B end-to-end check |
| `qwen2.5-coder:7b` | 4.7 GB | Optional coding experiments |
| `codegemma:latest` | 5.0 GB | Optional coding experiments |
| `nomic-embed-text` | 274 MB | Embeddings for Phase 7 |

Speed and memory numbers are in `docs/benchmarks.md`.

## Known gaps (kept honest)

- **Docker daemon.** Verified with `hello-world` on 22 Nov 2026, and started
  deliberately for the Phase 4 PostgreSQL check. It is stopped again afterwards
  so it does not hold memory on this laptop; start Docker Desktop before
  `docker compose up`.
- **VS Code Python tooling.** The Python, Pylance and Ruff extensions are not
  installed. The checks do not need them (they run through `uv`), but plan task
  0.6 stays open until they are.
- No NVIDIA GPU, so no CUDA and no GPU-offloaded models.
- `make` is not installed. Every task is `uv run python scripts/tasks.py <task>`.
