# SKYLAR

A modular, secure, voice-and-vision personal AI assistant, built one tested step at a time.

The design and plan live in [`idea/`](idea/README.md). Read `idea/01-vision.md` and
`idea/02-architecture.md` first, then `idea/03-implementation-plan.md` for the build order.

**Current stage:** Phase 1 — repository foundation (scaffold and quality checks; no features yet).

## Quick start

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/). The Makefile targets assume a
WSL/macOS shell; on Windows without `make`, use the `uv run ...` commands directly.

```bash
uv sync                 # create the environment and install the workspace
uv run pytest           # tests
uv run ruff check .     # lint
uv run ruff format --check .
uv run mypy             # strict type check of packages/
uv run pre-commit install   # install the hooks
bash scripts/gitleaks.sh version   # fetch the gitleaks binary once (cached in .tools/)
```

With `make`: `make setup`, `make test`, `make lint`, `make typecheck`.
`make run`, `make up` and `make down` activate in Phase 4, when the API and database exist.

Configuration is read from environment variables. Copy `.env.example` to `.env` and fill it
in locally; `.env` is git-ignored. `.env.example` holds names only, never values.

## Layout

```
apps/api/            FastAPI backend            (Phase 4)
apps/web/            React + TypeScript frontend (Phase 5)
packages/core/       config, logging, errors, domain types
packages/llm/        one model interface, router, cost caps
packages/tools/      tool registry, permission gate, audit log
packages/memory/     scoped memories, knowledge base, retrieval
packages/voice/      speech-to-text and text-to-speech interfaces
packages/research/   search, page fetching, cited answers
packages/agents/     agent registry, runner, task board, coordinator
agents/              one folder per agent, each with an AGENTS.md   (Phase 10)
skills/              reusable SKILL.md instruction packs             (Phase 10)
prompts/             versioned prompt files                         (Phase 3)
tests/               cross-package tests
docs/                notes, decisions, benchmarks
reference/           read-only Paperclip clone, git-ignored (ADR-002)
idea/                the design documents
```

`packages/agents` is the code; `agents/` at the root holds the agent definition files.

## Working rules

One step at a time, tested before moving on. Never claim a feature works until a check
proves it. Secrets stay out of code and out of Git. Every action with side effects needs
approval and goes to the audit log. Free tools first; the default cloud budget is $0.
See `idea/README.md` for the full list.

## Licence

Not chosen yet (Phase 1.1). Pick one before publishing; note that Piper's TTS engine is
GPL-3.0 and would affect redistribution if bundled.
