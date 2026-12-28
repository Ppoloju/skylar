# SKYLAR — the specification

**A free, local, private, always-listening AI friend, guide and partner, built
step by step from scratch.**

| | |
|---|---|
| Version | 2.0 (ten-part structure). The content is the 1.6 text, split and re-linked |
| Date | 17 December 2026 |
| Status | **Working prototype.** Phases 0 to 11 are recorded complete with documented gaps; Phase 12 is in progress — [`part-06-implementation-plan.md`](part-06-implementation-plan.md) §16 is the authority. `cd backend && uv run python scripts/tasks.py check` (ruff, format check, mypy, pytest) passed on 23 Dec 2026 with **817 Python tests** (4 skipped). Module token rotation and revocation are covered for M12 (72 tests) and E03 (81 tests), including central live tests against both modules, central revocation that also rejects the module environment bootstrap token, and PostgreSQL 16.2 checks. The central module token API and Modules view cover list, rotate, revoke and audit, with 60 frontend tests passed. A `[X]` box means done **and** its own check passed |
| Source of truth | **This folder.** It replaces the single `idea.md` (4,408 lines) split on 2 Dec 2026 into the ten parts below. Nothing else in the repository defines scope |
| Cost rule | Free only. No paid services, no API keys from other companies |
| Deployment | None yet. One native Windows process; no containers, no cluster (ADR-017) |
| Machine | Dell Vostro 14-3468: i3-7100U (2 cores / 4 threads), 15.87 GB RAM, Intel HD 620 (no CUDA GPU). Details in [`../setup/environment.md`](../../../setup/environment.md) |
| Repository | One monorepo: `backend/`, `frontend/`, `idea/`, `setup/`, `modules/`, with two self-contained halves that split into two repos without moving code |
| Sub-modules | `modules/` holds optional, isolated modules. The first is **SentinelMind** (specified, not implemented) |

## Ten parts, in build order

The old file was one 4,400-line document. It is now ten files, each short enough
to read in one sitting, each linked to the next. The split follows the order the
project is actually built in: why, on what machine, what is spoken, what it
touches, then the plan, the money, the time, and the reference appendices.

| # | File | Covers | Open it when |
|---|---|---|---|
| 1 | [Vision, requirements and decisions](part-01-vision.md) | Sections 1–3 | You need to know what SKYLAR promises, and why certain choices were made |
| 2 | [This machine, the workspace and tokens](part-02-machine-and-tokens.md) | Sections 4–5 | You are measuring the laptop, moving the project, or fighting prompt size |
| 3 | [Voice, models, the brain and the tutor](part-03-voice-models-brain-tutor.md) | Sections 6–10 | You are building conversation, choosing a model, or teaching |
| 4 | [Apps, automation, agents, security and the avatar](part-04-apps-agents-security-avatar.md) | Sections 11–14 | You are linking an app, adding an agent, or reviewing a security rule |
| 5 | [The repository, its modules and setup](part-05-repository-and-setup.md) | Section 15 | You need the layout, the split-into-two-repos rule, or setup steps |
| 6 | [The implementation plan and its gates](part-06-implementation-plan.md) | Section 16 | **You are about to write code.** The only plan of record, and the only ledger |
| 7 | [Costs, data stores, tooling and risks](part-07-costs-data-tooling-risks.md) | Sections 17–20 | You are choosing a database, a coding tool, or checking a risk |
| 8 | [Time, technical profile and the token track](part-08-time-and-profile.md) | Sections 21–22 | You are planning weeks, or working on the T1–T6 efficiency track |
| 9 | [Appendices A–F](part-09-appendices-a-f.md) | SentinelMind, original vision, chat history, architecture, scope, security | You need the deep reason behind a component or a rule |
| 10 | [Appendices G–M](part-10-appendices-g-m.md) | Tool audit, task board, avatar detail, ADR log, environment, benchmarks, reference notes | You need an ADR, a measured number, or what Paperclip/OpenJarvis actually do |

## How to read it

| You want | Read |
|---|---|
| What SKYLAR is and how it should feel | Part 1, then Part 3 (Sections 9–10) and Part 4 (Section 14) |
| The next task to build | Part 6, phase by phase. Tick nothing without its check |
| What exists in the repository today, and what does not | Part 5 (15.2, 15.7) and Part 6 |
| Voice, memory, models or agents in depth | Parts 3 and 4, plus Part 9 (Appendices D and H) |
| Security, costs or data stores | Part 4 (Section 13), Part 7, Part 9 (Appendix F) |
| Time and scope | Part 8 (Section 21) |
| Fewer tokens, faster replies | Part 8 (Section 22.4) and Part 10 (Appendix L) |
| What this laptop can actually do | [`../setup/environment.md`](../../../setup/environment.md) |
| Free GPUs, and whether they can host it | [`../setup/free-gpu.md`](../../../setup/free-gpu.md) |
| Whether an agent can drive all your apps | [`../setup/agentic-ai.md`](../../../setup/agentic-ai.md) |

## Rules that hold across all ten parts

1. **`[]` means not done. `[X]` means done and its own check passed.** No box is
   ticked because the code "looks right".
2. **Every phase ends with a Gate.** Do not start the next phase until the gate
   is fully `[X]`.
3. **Free only.** Every tool and model has a free option in use.
4. **Private by default.** Conversations, memories and documents stay on the
   laptop. Public or synthetic data is the only thing that may reach a shared GPU.
5. **No co-author or AI-attribution trailers** on commits. See `CONTRIBUTING.md`.
6. **Nothing is deleted to make a status look better.** Gaps are written down
   (Part 5, 15.7 and Part 6).

## Where things live

```text
skylar/
  README.md      what it is and how to run it
  CONTRIBUTING.md  the project rules for contributors
  backend/       the Python service (FastAPI + packages + tests)
  frontend/      the React + TypeScript page
  idea/          this specification, in ten parts
    README.md    this page
    part-01 ... part-10
    benchmarks/  raw measured results quoted by Part 10 (Appendices L)
  setup/         the machine: profile, free GPUs, agentic limits
  modules/       optional isolated sub-modules
  reference/     read-only clones, git-ignored
```

## What changed on 2 December 2026

- The single `idea.md` was split into the ten parts above. A completeness check
  compared every heading in the original against the parts: **272 original
  headings, 0 lost** (the two old `# Part I/II/III` banners are replaced by the
  ten part titles).
- The machine profile was corrected to what is actually installed: 2 cores /
  4 threads, 15.87 GB RAM, Intel HD 620, WSL 2 Ubuntu present but unused by the
  project.
- `idea/research.md` was deleted. The token-efficiency track it fed is Section
  22.4 (Part 8); the measurements it produced are kept in `idea/benchmarks/`.
- The machine, free-GPU and agentic-AI decisions moved to `setup/`, outside the
  specification, because they describe the hardware rather than the product.

---

## What changed on 17 December 2026

- The specification now records the current modular scope: E01-E11 existing
  functionality and M01-M17 proposed modules.
- Repository, tool, security, SentinelMind, DevPilot and reference-repository
  governance are documented in the ten parts and `docs/`.
- The idea scope reconciliation added a capability matrix and reports under
  `docs/archive/reports/post-part-10/idea-scope-reconciliation/`.
- The Part 11 final audit committed the documentation changes.
- No application code or implementation status changed.

### Current scope status (17 December 2026)

The original monolithic `idea/idea.md` was split into the ten parts above on
2 December 2026. It is not recreated as a single file. This README is the
scope index, and the ten parts remain the detailed specification.

Current scope authority:

1. `idea/README.md` — scope index and reading guide.
2. `idea/part-01-vision.md` to `idea/part-10-appendices-g-m.md` — detailed
   product, machine, voice, apps, repository, implementation, costs, time and
   appendices.
3. `idea/part-06-implementation-plan.md` — the only implementation ledger.
4. `docs/SKYLAR_MASTER_BLUEPRINT.md` — consolidated architecture and planning
   index.
5. `docs/roadmap/part-10/` — final planning and readiness package.
6. `docs/research/reference-repositories/` — external reference catalogue.

Scope classifications used across the project:

- `Existing`: verified in the current project.
- `Approved`: accepted as project scope.
- `Planned`: included in an established plan but not implemented.
- `Proposed`: candidate capability or design without required approval.
- `Deferred`: intentionally postponed.
- `Unresolved`: final status still uncertain.
- `Historical`: retained for traceability but no longer current scope.

The modular architecture (E01-E11 existing functionality and M01-M17 proposed
modules), repository governance, six-tool AI development governance, absolute
no-coauthor governance, SentinelMind and DevPilot boundaries, and the
reference-repository catalogue are documented in `docs/`. They are not
implemented unless the ledger says otherwise.

### Modules division (17 December 2026)

The detailed modules division is recorded in `idea/part-05-repository-and-setup.md`.

#### Existing functionality

E01-E11: central web app, agents, model routing, memory, documents, voice, integrations, evaluation, security, data and storage, core infrastructure.

#### Proposed modules

M01-M17: LLM optimisation, agent evaluation, adaptive memory/GraphRAG, multimodal, federated learning, industrial anomaly detection, multilingual NLP, MLOps, explainable AI, reinforcement learning, LLM benchmarking, software engineering (DevPilot), cloud/DevOps, security compliance (SentinelMind), agent security, video intelligence, recommendation RL.

#### Module rule

The central platform remains the integration and orchestration authority. Modules own their internal implementation and communicate through versioned contracts.

## Scope maintenance rule

When an approved scope change is made:

1. Update the affected `idea/part-*.md` file.
2. Update `idea/README.md` if the index or scope status changes.
3. Update `docs/SKYLAR_MASTER_BLUEPRINT.md` and the relevant roadmap or
   architecture document.
4. Record the decision in the decision register or ADR log.
5. Update the reconciliation package under
   `docs/archive/reports/post-part-10/idea-scope-reconciliation/`.
6. Do not change task status in `idea/part-06-implementation-plan.md` unless the
   task's own verification has passed.

---


