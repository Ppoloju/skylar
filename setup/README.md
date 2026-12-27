# setup/

Everything about **the machine and the choices around it** lives here: what the
laptop actually is, what can run on it, what free GPUs are worth using, and how
far an agentic "links every app" system can go.

It is the folder for work that is neither the React page (`frontend/`), nor the
Python service (`backend/`), nor the specification (`idea/`).

| File | Answers |
|---|---|
| [`environment.md`](environment.md) | What is measured on this laptop, what it can and cannot run, and the settings chosen from those numbers |
| [`free-gpu.md`](free-gpu.md) | Which free online GPUs exist, what they are good for, and what they cannot do |
| [`agentic-ai.md`](agentic-ai.md) | Can SKYLAR be an agentic model that links all your apps? What is impossible, why, and the path that works |
| [`searxng.md`](searxng.md) | Can SearXNG, the Phase 8 search backend, run without Docker on this machine? Tested answer, the three Windows blockers and the working recipe |

Start with `environment.md`; the other notes assume its numbers.

## What stays at the repository root, and why

Some files look like they belong here but cannot move without breaking a tool
that reads them from the root:

| Path | Why it stays |
|---|---|
| `CONTRIBUTING.md` | Project rules, checks and layout for everyone who works on the repository |
| `README.md` | The repository's front page, and one of the four main things in this project |
| `LICENSE` | Licence detection and the MIT notice belong at the top |
| `Makefile` | `make` has to find it in the working directory; it only forwards to `backend/scripts/tasks.py` |
| `.github/workflows/ci.yml` | GitHub only runs workflows from `.github/workflows/` |
| `.pre-commit-config.yaml` | `pre-commit` only reads it from the root |
| `.gitignore`, `.gitattributes` | Git only reads them from the root |
| `.vscode/settings.json` | VS Code only reads workspace settings from the opened folder |
| `modules/` | Optional sub-modules are part of the architecture, defined in Part 5 of `idea/` |
| `reference/` | Read-only clones; git-ignored on purpose (ADR-002) |

Secret scanning (`backend/scripts/gitleaks.sh`) is called by both the hook and CI
from that exact path, so moving it into `setup/` would only rename a path that is
already recorded in the phase evidence without changing what it does.

## Rules that apply to everything here

- Free only. No paid compute, no card on file for the free tiers.
- Public or synthetic data on any shared GPU. Never your conversations, memories
  or documents.
- These documents describe the machine as measured on **2 December 2026**. Free
  tiers change their limits often; the provider page wins over this folder.
