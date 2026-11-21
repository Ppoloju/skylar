# 05. Status and Decisions

The single place that says what is done, what is pending, and why choices were made. Update it every week.

**Status values:** Not started · In progress · Implemented (code written) · **Tested** (verified by a passing check).
Never mark a feature Tested without a passing test or acceptance check.

## Project decisions (taken once)

| Decision | Value | Where it is enforced |
|---|---|---|
| Monthly cloud budget | 0 USD (free only) | `MONTHLY_CLOUD_BUDGET`; the router never calls the cloud when it is 0 |
| Voice latency target | Under 5 seconds, question to spoken answer | Measured in Phase 6 and recorded in `docs/benchmarks.md` |
| Retrieval accuracy target | Right source in at least 80 percent of test questions | Phase 7.9 evaluation script |
| Where code lives | Native Windows, Git Bash and PowerShell | ADR-009 |

## Feature status

| Feature | Phase | Status | Notes |
|---|---|---|---|
| Development environment | 0 | In progress | Native Windows per ADR-009. All tools and versions are recorded in `docs/environment.md`; the WSL tasks (0.1 to 0.3, 0.7) are retired rather than done. Two gaps stay open: the Docker daemon was not running, and VS Code lacks the Python, Pylance and Ruff extensions |
| Repository and quality checks | 1 | Tested | Phase 1 complete: MIT licence, uv workspace, ruff/mypy/pytest pass, fake secret blocked by the hook. Phase 2B added a cross-shell runner, `.gitattributes` and pinned gitleaks checksums |
| Walking skeleton | 2B | Tested | `apps/api`: page to FastAPI to Ollama streaming, one SQLite table. A real `gemma3n` answer streamed and survived an API restart |
| Paperclip reference notes | 2 | Tested | `docs/reference-notes.md` covers the nine concepts against commit `414abc2` |
| Core kernel (config, logging, models, tools, audit) | 3 | Tested | 3.1 to 3.12 done: validated settings, JSON logs with redaction, errors and `Result`, domain models, providers and the router, the tool registry, the permission gate (single-use approvals, five-minute expiry), the audit log, versioned prompts and the untrusted-text renderer. Gate 3 is closed: 121 tests, 95.91 percent coverage of `core`, `llm` and `tools`, mypy clean. The Stop contract is in `02-architecture.md`. Phase 4 stores audit events and Phase 8 extends the injection corpus |
| Backend and chat API | 4 | Not started | Ready to start once Gate 3 closed. 4.1 extends the existing `/health` and streaming route. 4.2 needs Docker Desktop started (the CLI is installed, the daemon was not running). The Phase 4 egress-audit follow-up is still open |
| Web interface | 5 | Not started | |
| Voice (speech in and out) | 6 | Not started | |
| Friendly avatar (Figma) | 6B | Not started | |
| Shared memory and knowledge base | 7 | Not started | |
| Web research | 8 | Not started | |
| Safe tools and agent loop | 9 | Not started | |
| Small agents, task board and coordinator | 10 | Not started | |
| Hardening and release | 11 | Not started | |

## Ready for Phase 4

Phase 4 (backend and chat) can start; Gate 3 is closed and nothing in it is blocked on code.

To build on:
- `/health`, `/api/messages` and the streaming `/api/chat` already work, with the access-token check and an `X-Request-ID` on every response.
- `core.config.Settings`, `core.logging`, the error types and the router are shared, so 4.1 only adds `/version` and structured error handlers.
- `prompts/chat.v1.md` is the system prompt; `core.prompts.load_prompt` reads it.
- `tools.audit.AuditLog` is the interface 4.3 and 4.10 write to; `InMemoryAuditLog` is the test double.
- The Stop contract in `02-architecture.md` is what 4.4's stream must implement.

Prerequisites checked on 21 Nov 2026:
- Docker CLI 29.4.3 is installed, but Docker Desktop's daemon was not running. Start it before 4.2 (PostgreSQL). This is the only known blocker.
- VS Code lacks the Python, Pylance and Ruff extensions (plan 0.6). Not needed to build or test Phase 4.

Phase 4 still has to do its own work: PostgreSQL and migrations, the four tables, moving history off SQLite, CORS and rate limits, the context manager, and the egress audit that proves local-only mode makes no outbound calls.

## Decision log (ADRs)

One short entry per important choice. Add new ones at the bottom.

### ADR-001: Modular monolith first
- **Date:** 20 Nov 2026
- **Decision:** Build one backend with clear package boundaries. Add services only when a proven need appears.
- **Why:** Easier for a solo author to build, test and understand. Modules can be split out later.

### ADR-002: Paperclip is a reference, not a dependency
- **Date:** 20 Nov 2026
- **Decision:** Keep Paperclip in a git-ignored `reference/` folder. Build SKYLAR's own small agents in Python.
- **Why:** Paperclip is Node.js and TypeScript, aimed at running teams of agents as a company. SKYLAR is a personal assistant on a Python stack. The ideas fit; the code does not.
- **Consequence:** Respect its MIT licence if any code or text is ever copied.

### ADR-003: Prototype is a vertical slice
- **Date:** 20 Nov 2026
- **Decision:** The prototype covers chat, voice, memory, document Q&A, research, approval-gated tools and three agents. Vision, calls, scheduler and mobile come later.
- **Why:** Proves the architecture once without building 20 modules at the same time.

### ADR-004: Own simple agent loop before LangGraph
- **Date:** 20 Nov 2026
- **Decision:** Write the agent loop by hand first. Adopt LangGraph only if the loop becomes hard to follow.
- **Why:** Fewer moving parts and easier debugging at the start.

### ADR-005: Free-first tools
- **Date:** 20 Nov 2026
- **Decision:** Every prototype tool must have a free option. Cloud models and paid search are optional upgrades, and the default monthly cloud budget is 0.
- **Why:** Keeps the project affordable and avoids surprise bills. Details in `06-tools-and-costs.md`.
- **Consequence:** Local models (Ollama), SearXNG search and local speech tools are the defaults.

### ADR-006: Agents use Paperclip's markdown-first format
- **Date:** 20 Nov 2026
- **Decision:** Define each agent with an `AGENTS.md` file and reusable `SKILL.md` packs, adapted from Paperclip. Re-implement the logic in Python. Drop the company, CEO and org-chart ideas.
- **Why:** Readable text files are easy to review in Git, and the format is proven. A personal assistant does not need a company hierarchy.
- **Consequence:** Refines ADR-002. Paperclip is still not a dependency. Confirmed against the repository in Phase 2.
- **Phase 2 correction (20 Nov 2026):** Paperclip does *not* define agents with `AGENTS.md` files — those are its contributor instructions, and agent instructions are append-only database revisions. The per-agent `AGENTS.md` format is therefore SKYLAR's own, not a port. It still wins on readability and Git history, so the decision stands. The `SKILL.md` half of this ADR is accurate.

### ADR-007: Small independent agents with scoped shared memory
- **Date:** 20 Nov 2026
- **Decision:** Agents work individually and cooperate only through a task board and shared memory with scopes (`user`, `shared`, `agent`, `task`). Writes to `shared` are proposals. Writes to `user` need approval.
- **Why:** Small agents are easier to test and trace than one large agent. Review of shared writes limits memory poisoning.
- **Consequence:** Extra work on the memory service and review UI in Phases 7 and 10.

### ADR-008: Avatar designed in Figma, animated as inline SVG
- **Date:** 20 Nov 2026
- **Decision:** Design the avatar in Figma (or Penpot), export SVG, and animate it in React with CSS. The mouth follows audio loudness.
- **Why:** Free, simple, and fully under your control. No animation tool is required.
- **Consequence:** Lottie, Rive or a 3D avatar can be added later.

### ADR-009: Native Windows with Git Bash, no WSL in the daily loop
- **Date:** 20 Nov 2026
- **Decision:** Develop on native Windows. Python runs through `uv` (3.12.13), shells are Git Bash and PowerShell, and every task is a subcommand of `uv run python scripts/tasks.py`. `make` stays as a thin wrapper for WSL and macOS. Docker Desktop is used only for PostgreSQL from Phase 4, not for the app itself.
- **Why:** This is the machine SKYLAR actually runs on: Ollama is already installed natively with three models, and the GPU is reachable without passing it into WSL. Phase 0 planned WSL 2, but nothing in Phases 1 and 2 needed it, and adding it now would mean two environments to keep in sync. Python-level tools (ruff, mypy, pytest, uv) behave the same on both, so the only real loss is that `make` and bash-only scripts need the cross-shell runner.
- **Consequence:** Scripts must be POSIX bash and run under Git Bash, and Python entry points must not assume a Unix shell. File tools and `run_command` in Phase 9 use Windows paths. WSL remains a documented, untested option, so CI on Ubuntu is the proof that the same commands work on Linux.
- **Replaces:** Phase 0 tasks 0.1 to 0.7 (WSL install) as a prerequisite. Ollama and Docker were installed natively instead.

### ADR template

```
### ADR-00X: Title
- Date:
- Decision:
- Why:
- Consequence:
```

## Backlog (ideas not yet in scope)

Add new ideas here instead of building them.

- Wake word "Hey SKYLAR"
- Agent performance reviews and saved test runs (idea from Paperclip)
- Reusable agent templates
- Memory Keeper and Verifier agents (after the prototype gate)
- Knowledge graph (Neo4j)
- 3D avatar

## Weekly review template

Copy this block for each week.

```
### Week of YYYY-MM-DD
- Planned tasks:
- Finished and verified:
- Blocked or slipped:
- Decisions made (link to ADRs):
- Cost this week (API):
- Next week's focus:
```

## Changelog

| Version | Date | Change |
|---|---|---|
| 0.12 | 21 Nov 2026 | Phase 3 finished and Gate 3 closed. Added the tool registry (typed input schemas and risk levels), the deny-by-default permission gate with single-use five-minute approvals and expiry, the append-only audit log, versioned prompt files with a path-safe loader, and `UntrustedText` with a four-sample injection corpus. The Stop and approval-expiry contract is in `02-architecture.md`. Added the coverage gate (95.91 percent of `core`, `llm` and `tools`), `docs/environment.md`, and the three project targets (0 USD cloud budget, under 5 s voice, 80 percent retrieval) |
| 0.11 | 21 Nov 2026 | Phase 3.6 and 3.7: the cloud provider (OpenAI-style API, price table required, tokens and cost reported for `complete` and `stream`) and the router (local first, cloud only in `cloud` mode with budget left, per-attempt timeout, retry with backoff, fallback, and no restart once a stream has produced text). Spend is tracked in memory and resets on restart until Phase 4 stores it. Cloud model name and base URL are settings (`OPENAI_MODEL`, `OPENAI_BASE_URL`) |
| 0.10 | 21 Nov 2026 | Phase 3.1 to 3.5: typed validated settings, JSON logs with request ids and secret redaction, the shared error hierarchy and `Result`, the domain models, and the `LLMProvider` interface with `complete()` and `stream()`. The API now uses all of them; the provider code moved out of `apps/api` into `packages/llm`. Gates 3.6 to 3.12 (cloud provider, router, tools, prompts) are still open |
| 0.9 | 20 Nov 2026 | Token flow checked in a real browser: the chat page had to be reachable without the token for its prompt to exist, the token is now entered in an inline field instead of `window.prompt()` (which some browsers refuse), and history loads above messages already on screen |
| 0.8 | 20 Nov 2026 | Review pass before Phase 3: the API now reads `.env`, blank settings fall back to defaults, chat history is filtered per conversation in SQL, the page can supply the access token, provider calls have timeouts and tokens are compared in constant time, and the docs no longer send you to WSL (ADR-009) |
| 0.7 | 20 Nov 2026 | Phase 2B complete: ADR-009 (native Windows, no WSL), cross-shell task runner, `.gitattributes`, pinned gitleaks checksums and CI actions, walking skeleton in `apps/api`, and `docs/benchmarks.md` with measured model speed |
| 0.6 | 20 Nov 2026 | Added eleven follow-up improvements to the plan (walking skeleton, toolchain decision, Stop contract, untrusted type, egress audit, benchmark, line endings, checksums, module rename, TTS licence ADR, placeholder avatar) and rewrote the project README in plain language |
| 0.5 | 20 Nov 2026 | Phase 2 complete: reference notes written, ADR-006 corrected, `AGENTS.md` added with commit rules |
| 0.4 | 20 Nov 2026 | Fixed contradictions (2D avatar is included, local-only stays the default, `reference/paperclip-master` path, agent budgets default to 0). Phase 1 scaffold built and its gates verified |
| 0.3 | 20 Nov 2026 | Added tools and costs audit, agents and shared memory design, avatar brief. Plan gained Phase 6B and a rewritten Phase 10 |
| 0.2 | 20 Nov 2026 | Docs restructured into the `idea/` folder. Added Paperclip reference phase and small agents phase |
| 0.1 | 20 Nov 2026 | First implementation plan |
