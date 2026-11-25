# Reference notes: Paperclip and OpenJarvis

Started as the Phase 2 deliverable and extended on 25 Nov 2026, when a second reference
was added. Two repositories are studied for two different questions, and both stay
**references only** (ADR-002, ADR-016):

- **Part 1 — Paperclip (MIT):** how a mature agent *orchestrator* coordinates many
  agents — tasks, heartbeats, approvals, budgets, activity log, skills.
- **Part 2 — OpenJarvis (Apache-2.0):** how a local-first personal assistant is
  *layered* — inference engines, retrieval and context injection, tools and sandboxing,
  security scanners, traces and evaluation.

---

# Part 1 — Paperclip (MIT)

What a mature agent orchestrator does, what SKYLAR will do instead,
and what we deliberately skip.

| | |
|---|---|
| Repository | `https://github.com/paperclipai/paperclip` |
| Commit studied | `414abc2dbf2eda2e09064be6fbf2233b097f411e` (`fix(execution-target): give a failed Git context probe a stable error code (#22093)`, 20 Nov 2026) |
| Local clone | `reference/paperclip` (shallow, git-ignored) |
| Licence | MIT — keep the notice with anything copied |
| Files read | `README.md`, `AGENTS.md`, `DESIGN.md`, `ROADMAP.md`, `doc/heartbeat-internals.md`, `packages/db/src/schema/{agents,issues,approvals,budget_policies,activity_log,agent_instruction_revisions}.ts`, `packages/shared/src/constants.ts`, `skills/paperclip/SKILL.md`, `rules/*.mdc` |

`reference/paperclip-master` was an unpacked source archive with no `.git`, so it had no
recordable provenance. It was deleted on 25 Nov 2026 — its file list was identical to the
clone, which is the copy to study. Re-clone with
`git clone --depth 1 https://github.com/paperclipai/paperclip reference/paperclip`.

## What Paperclip is

A Node.js (Express) server and React UI that orchestrates a **team** of AI agents as if
they were staff: org chart, goals, tasks, heartbeats, budgets, approvals, an activity log
and governance. Agents are rows in a database with an adapter (`claude`, `codex`,
`cursor`, `process`, …) — so the product is a control plane over other agents' runtimes,
not an agent itself. Its own description: "if OpenClaw is an employee, Paperclip is the
company."

That framing is the important one: almost every piece of complexity exists to coordinate
*many* agents across *many* companies. SKYLAR has one user and four small agents, so most
of it is correctly thrown away.

## The nine concepts

### 1. Agent with a role, skills, permissions and a budget

**Paperclip:** `agents` table holds `name`, `role`, `title`, `status`, `reportsTo`
(self-referencing FK), `capabilities`, `adapterType`, `adapterConfig`, `permissions`
(jsonb), `budgetMonthlyCents`, `spentMonthlyCents`, `pauseReason`, `lastHeartbeatAt` and a
`lifecycleState` (`ready`/`verifying`/…). Instructions are **not** a markdown file in the
repo: `agent_instruction_revisions` stores append-only revisions (`entryFile`,
`contentBase64`, `contentHash`, `parentRevisionId`) so every edit is auditable and
restorable.

**SKYLAR:** one `agents/<name>/AGENTS.md` per agent, with front matter validated by a
Pydantic model at startup (`name`, `role`, `tools`, `max_risk_level`, `memory.*`,
`limits`). Git is the revision history, which removes the whole revision-table problem.
Budget lives in the same file.

**Skip:** adapter harnesses for external CLIs, lifecycle verification and retry ladders,
agent appearance/avatars in the org chart, instruction-revision storage.

> **Correction to ADR-006.** The docs claimed Paperclip defines agents with `AGENTS.md`
> files. It does not — `AGENTS.md` is *its own* contributor-instruction file, and agent
> instructions are database revisions. The markdown-first instinct is still right for
> SKYLAR (readable, reviewable, diffable), but it is a **divergence**, not a port of a
> proven format. `skills/<name>/SKILL.md` *is* real and matches what we planned.

### 2. Atomic task checkout

**Paperclip:** `issues` (their name for tasks) carries `assigneeAgentId` — **one assignee
only** — plus `checkoutRunId` → `heartbeat_runs`, `executionLockedAt`, `statusVersion`
(optimistic concurrency), and status
`backlog | todo | in_progress | in_review | done | blocked | cancelled`. Starting work is a
conditional update that claims `checkoutRunId` for the current run; a second run cannot
claim a task that already has one.

**SKYLAR:** `tasks.checked_out_by_run` plus `locked_at`; checkout is one
`UPDATE tasks SET checked_out_by_run = :run WHERE id = :id AND checked_out_by_run IS NULL`
and the affected-row count decides who won. Status vocabulary:
`open | checked_out | done | failed | stopped`. Adopt their `status_version` counter too —
it is two columns and prevents a stale run overwriting a newer result.

**Skip:** eight statuses, review gates, monitors/watchdogs, idempotency keys, subtask trees
beyond `parent_task` with depth 2.

### 3. Heartbeat wake-ups

**Paperclip:** agents never run continuously. A **heartbeat** is a short execution window:
wake → read the wake payload (task summary plus any new comments) → do something useful →
exit. Rows in `heartbeat_runs` and `agent_wakeup_requests`; concurrency slots per agent,
with a four-tier queue (person → work → recovery → recovery backlog) and a "place in line"
display. Continuations are re-queued when a run hits its tool-call loop limit.

**SKYLAR:** the same *shape* at a fraction of the size: one run = one function call with a
timeout, a `max_steps` ceiling and a per-run budget. Agents wake on `task_assigned` only.
No queue tiers, no continuation runs — a stopped run stays stopped and the reason is
recorded. Timers arrive with the P1 scheduler.

**Skip:** concurrency-slot accounting, queue tiers, orphan-run recovery, probe runs,
lifecycle verification, the loop-limit continuation chain.

### 4. Approval gates

**Paperclip:** `approvals` table: `type`, `requestedByAgentId` / `requestedByUserId`,
`status` (default `pending`), `payload` (jsonb), `decisionNote`, `decidedByUserId`,
`decidedAt`, with a partial index for pending rows. `hire_agent` is the flagship type —
hiring is a governed action there.

**SKYLAR:** same record shape, far smaller surface: one approval per ask-level tool call,
status `pending | approved | denied | expired`, `payload` holding a plain-language summary,
and **expiry counts as denial**. The permission gate maps risk level → `auto | ask | deny`,
default deny.

**Skip:** hire/join requests, multi-approver governance, approval comments, retention jobs.

### 5. Budget hard-stops

**Paperclip:** `budget_policies` per scope (`scopeType`/`scopeId`): `metric`
(`billed_cents`), `windowKind`, `amount`, `reservationCents`, `warnPercent` (80 default),
`hardStopEnabled` (true default), `unpricedUsagePolicy` (default `block`),
`enforcementVersion`. Hitting the cap pauses the agent (`pauseReason`) and the run waits as
`waiting_for_person`. Supporting tables: `budget_incidents`, `budget_evaluation_work`,
`budget_resume_claims`.

**SKYLAR:** per-run and per-day limits in each `AGENTS.md`, plus one monthly cloud cap in
config (default `0` = no cloud). The router checks *before* each model call, stops with a
recorded reason, and warns at 80% of any limit. Two ideas worth copying outright:
`unpricedUsagePolicy = block` (refuse a call you cannot price) and the 80% warning.

**Skip:** reservations and pre-authorisation math, resume claims, incidents table,
enforcement versioning. One `reason` string on the run is enough at this scale.

### 6. Activity log

**Paperclip:** `activity_log`: `actorType`/`actorId`, `action`, `entityType`/`entityId`,
`agentId`, `runId`, `responsibleUserId`, `details` (jsonb), indexed by company and time.
Every mutating route writes one row; a lint-style rule enforces it.

**SKYLAR:** `audit_events` stays as designed — but note it is **stronger** than Paperclip's
for our purpose: the explicit state vocabulary
(`suggested | approved | denied | attempted | completed | failed`) records intent and
outcome separately, which is what makes the "what it suggested vs attempted vs completed"
promise checkable. Keep our version.

**Skip:** company scoping, per-user feeds, receipt indexes for an inbox.

### 7. Skills (`SKILL.md`)

**Paperclip:** `skills/<name>/SKILL.md` with YAML front matter (`name`, folded
`description`) and an instruction body; supporting files sit next to it (`references/…`).
A catalog package ships `bundled/` and `optional/` skill sets, plus a generated
`catalog.json`.

**SKYLAR:** the same file shape — one folder per skill, `SKILL.md` with `name` and
`description` front matter (add an optional `allowed_tools`), loaded per agent from
`skills/`. Verified as a real, portable convention.

**Skip:** catalog versioning, generated manifests, skill studio, saved test runs per skill
(those are P2 backlog).

### 8. Org chart

**Paperclip:** `agents.reportsTo` self-FK plus companies, goals and hiring approvals produce
a hierarchy: who may do what, who approves whom, which company owns which secrets.

**SKYLAR:** deliberately flat — the coordinator routes, agents do not manage each other.
Delegation is capped at depth 2 and only to agents named in `can_delegate_to`. No
hierarchy, no hiring, no per-company boundaries (single user).

**Skip:** everything org-shaped.

### 9. Memory

**Paperclip:** there is **no built-in memory or knowledge model**. Memory is experimental
through external connections (Mem0, Zep, Supermemory, Cognee, Honcho) and an optional
"LLM Wiki" plugin; `ROADMAP.md` lists a broader memory surface for companies, agents and
projects as *future* work.

**SKYLAR:** confirms the gap ADR-007 assumed. Scoped memory (`user`, `shared`, `agent`,
`task`) with proposals for `shared`, approval for `user`, an `untrusted` flag and
`supersedes_id` is **new design work with nothing to copy** — so it deserves the design
attention and tests it already has.

**Skip:** external memory providers. They could become an adapter behind our memory
interface later, if local retrieval proves weak.

## Other patterns worth knowing about

| Pattern | Where | Worth taking? |
|---|---|---|
| `unpricedUsagePolicy: "block"` | `budget_policies` | **Yes** — refuse what you cannot price |
| `statusVersion` optimistic concurrency | `issues` | **Yes** — two columns, kills lost updates |
| Scoped rules (`rules/*.mdc`: description, globs, alwaysApply) | `rules/` | Partly — we use one `AGENTS.md`; adopt if instructions grow |
| `automatic_run_brakes` (`closed`/`open`/`half_open` circuit breaker) | schema | Later — useful once runs are automated |
| "Evidence expires" verification doctrine | `AGENTS.md` | **Yes** — matches our gates; reruns after edits |
| Idempotency keys for task creation | `issue_create_idempotency_keys` | Later — when creates come from multiple sources |
| Docstringed invariants + lint rules that enforce them | `rules/` | Yes, in spirit: make rules checkable, not aspirational |

## What this phase changed in the plan

- ADR-006 corrected: `AGENTS.md`-per-agent is SKYLAR's own format, not Paperclip's.
- Two cheap ideas adopted into the design notes: `status_version` on tasks and
  "block unpriced usage".
- No code changes were required; `reference/` stays excluded from lint, types, tests,
  secret scanning, CI and editor search.

---

# Part 2 — OpenJarvis (Apache-2.0)

| | |
|---|---|
| Repository | `https://github.com/open-jarvis/OpenJarvis` |
| Paper | `https://arxiv.org/abs/2605.17172`, *OpenJarvis: Personal AI, On Personal Devices* |
| Local copy | `reference/OpenJarvis-main` — unpacked source archive, no `.git`, obtained 25 Nov 2026, commit unknown |
| Licence | Apache-2.0 — keep the notice with anything copied |
| Files read | `README.md`, `CHANGELOG.md`, `pyproject.toml`, `docs/architecture/{overview,memory,security,query-flow}.md` |

## What OpenJarvis is

A Python framework (3.11+) for **local-first personal AI**, from Stanford's Hazy Research
and Scaling Intelligence Lab, shipped as a CLI (`jarvis`), a FastAPI server with an
OpenAI-compatible `/v1/chat/completions`, a React front end, a Rust extension and desktop
packaging. Its architecture is five primitives: **Intelligence** (model catalog),
**Engine** (inference backends), **Agentic logic** (agents), **Memory** (retrieval) and
**Learning** (traces and routing).

Its argument is the same one SKYLAR makes, stated with measurements: local models already
handle most single-turn chat and reasoning queries, so the missing piece is the software
stack, not the model. Its evaluation harness treats energy, FLOPs, latency and dollar cost
as first-class alongside accuracy.

Where it differs from SKYLAR is *scope*. OpenJarvis is a research platform and a general
framework: nine agent types, five memory backends, seven inference backends, channels,
schedulers, a learning loop. SKYLAR is one user's assistant with four small agents. So,
as with Paperclip, the value is in the shapes, not the code.

## Concept by concept

### 1. Engine abstraction

**OpenJarvis:** every backend implements `InferenceEngine` with `generate()`, `stream()`,
`list_models()` and `health()`, plus `discover_engines()` / `get_engine()` that probe all
registered backends and fall back to any healthy one.

**SKYLAR:** `llm.providers.LLMProvider` already has `complete()` and `stream()` with
normalised usage, and `llm.router` handles timeout, retry, fallback and budget.

**Take:** `health()` as a first-class method. Today `/api/models` and `/health` ask Ollama
for `/api/tags` in the route; a provider-level health check would put that knowledge where
the transport lives and make a second backend cheap to add.

**Skip:** six backends, runtime engine discovery, hardware recommendation.

### 2. Decorator registries

**OpenJarvis:** `RegistryBase[T]` plus typed registries (`EngineRegistry`,
`MemoryRegistry`, `AgentRegistry`, `ToolRegistry`, `ChannelRegistry`, …); a component
becomes discoverable by decorating the class with `@XRegistry.register("name")`.

**SKYLAR:** explicit constructors in `create_app`, and `tools.registry` for tools, which
already refuses duplicates and unknown names.

**Take:** nothing yet. A registry earns its indirection when the *set* is configured by a
string at runtime. That is exactly Phase 10, where `agents/*/AGENTS.md` files are loaded
by name — that loader is the registry SKYLAR actually needs, and it can stay a plain
dictionary keyed by the agent name.

**Skip:** generic registry base classes for engines and memory backends.

### 3. Memory and retrieval

**OpenJarvis:** five backends behind one `MemoryBackend` ABC (`store`, `retrieve`,
`delete`, `clear`): SQLite **FTS5** (the zero-dependency default), FAISS dense vectors,
BM25, ColBERTv2 and a **hybrid** that fuses sparse and dense with Reciprocal Rank Fusion
(`RRF(d) = Σ wᵢ / (k + rankᵢ(d))`, `k` default 60, over-fetch `top_k × 3`). Chunking is
paragraph-aware at 512 tokens with 64 of overlap. Context injection filters by
`min_score`, caps at `max_context_tokens`, and tags each passage `[Source: path]`.

**SKYLAR:** embeddings as JSON text with cosine computed in Python (ADR-015), 900-character
chunks with 150 of overlap and page numbers, a hard token budget, and a stored citation
snapshot per answer.

**Take — this is the answer to ADR-015's open question.** When the corpus outgrows a
linear scan, the next step is **hybrid retrieval, not pgvector**: SQLite's FTS5 gives
lexical matching for names, codes and rare terms that cosine misses, dense vectors give
meaning, and RRF fuses them without a new database or an index service. pgvector stays the
option for when a single PostgreSQL corpus is large enough to need HNSW. That is cheaper
and testable on the SQLite path SKYLAR already uses.

**Also take:** the explicit `min_score` + `max_tokens` pair as the two knobs of retrieval
— SKYLAR already has both (`MEMORY_MIN_SCORE`, `KNOWLEDGE_TOKEN_BUDGET`), which confirms
the shape.

**Skip:** FAISS, ColBERT, BM25 as separate backends. **Keep our divergence:** OpenJarvis
prepends retrieved text to a system message as-is; SKYLAR renders every passage through
`UntrustedText`, so a document cannot become an instruction. On this point SKYLAR is the
stronger design and should not be simplified towards the reference.

### 4. Agents

**OpenJarvis:** `BaseAgent` / `ToolUsingAgent` (`accepts_tools = True`), nine
implementations (simple, orchestrator, ReAct, CodeAct, RLM, OpenHands, Claude Code,
operative, monitor), a `max_turns` ceiling, and `context_from_memory` to inject memory
before the loop.

**SKYLAR:** one hand-written loop (ADR-004), then three small agents with `AGENTS.md`
files, a task board and scoped memory (Phase 10).

**Take:** the `AgentResult(content, tool_results, turns)` shape and the `max_turns` name
for the `runs` table — steps and turns per run are what make a budget stop explainable.

**Skip:** the agent zoo, ReAct/CodeAct variants, recursive-LM and REPL agents.

### 5. Sandbox and file policy

**OpenJarvis:** `SandboxedAgent` runs any agent inside Docker or Podman with a
`MountAllowlist` and `validate_mounts()`; a separate `is_sensitive_file()` policy blocks
`.env`, keys and credential paths before a read, and the memory ingest path filters the
same patterns so secrets are never indexed.

**SKYLAR:** Phase 9 plans a workspace-only file policy and a command allow-list, behind
the permission gate.

**Take — a Phase 9 task.** A **sensitive-file deny list** (`*.pem`, `*.key`, `.env*`,
`id_rsa`, `.ssh/`, browser profile folders, `*.kdbx`) checked *before* the permission gate,
so an approved read of a workspace path still cannot return a secret. Two functions, one
test file, and it closes a hole the gate alone leaves open: the gate approves an action,
not a path.

**Skip:** container sandboxing for the prototype. It becomes relevant only if Phase 9 ever
executes generated code, which it does not.

### 6. Security scanning

**OpenJarvis:** `BaseScanner` (`scan`, `redact`) with `SecretScanner` and `PIIScanner`,
composed by a `GuardrailsEngine` that wraps any engine, in one of three modes — **WARN**,
**REDACT**, **BLOCK** — and an `AuditLogger` writing findings to SQLite. Its own docs are
honest about the limit: on a stream, output is scanned only after it has been delivered,
so BLOCK cannot prevent a token already shown.

**SKYLAR:** a deny-by-default permission gate, an audit log with explicit
`suggested / approved / denied / attempted / completed / failed` states, and secret
redaction in logs.

**Take:** the WARN/REDACT/BLOCK vocabulary for a later outbound scan (PII or secrets in an
answer). **Take the warning too:** if that scan is ever added to a stream, it must run
incrementally or buffer, because post-hoc scanning is a report, not a guard.

**Skip for the prototype:** scanners around the engine. The gate and the untrusted fence
address the prototype's threats.

### 7. Telemetry and traces

**OpenJarvis:** every inference publishes `INFERENCE_START/END` and a `TelemetryRecord`
(tokens, latency, **ttft**, cost, energy, power, engine, agent), stored in SQLite; a
`TraceCollector` builds a `Trace` of every step and a `TraceAnalyzer` learns which
model/agent/tool combination wins per query type.

**SKYLAR:** `docs/benchmarks.md` for measurements, and a `runs` table planned in Phase 10.

**Take:** store **ttft** and **turns** on each run beside tokens and cost. Time to first
token is the number that decides whether a model is usable on this CPU, and it is one
column.

**Skip:** energy and power measurement, the trace store, learned routing. Those belong to
a research platform, not a personal assistant.

### 8. Skills

**OpenJarvis:** `SKILL.md` packs following the **agentskills.io** open standard, installed
from public repositories (`jarvis skill install hermes:arxiv`) and discovered from a
catalog.

**SKYLAR:** the same file shape per ADR-006 — one folder per skill with `name` and
`description` front matter, loaded per agent.

**Take:** follow the agentskills.io front matter so a pack written for one tool works in
the other. **Skip:** catalogs, marketplaces and skill optimisation runs.

### 9. Server surface

**OpenJarvis:** a FastAPI server exposing an **OpenAI-compatible** `/v1/chat/completions`
and `/v1/models`, so any OpenAI client can use the local stack.

**SKYLAR:** its own `/api/chat` SSE contract, which the React page speaks.

**Take as future scope (P1, not prototype):** an OpenAI-compatible facade in front of the
same router would let other tools — an editor, a CLI, a chat client — use SKYLAR's local
model, memory and knowledge base without a second integration. It is a route mapping, not
a rewrite, because the router is already the single place a model is chosen.

**Skip:** the OpenAI-compatible route for the prototype; the page is the only client.

### 10. Channels, scheduler, learning

**OpenJarvis:** WhatsApp through a bundled Node bridge, cron/interval scheduling with
persisted run logs, a daemon, and a learning loop (heuristic → learned → SFT/GRPO routing).

**SKYLAR:** messaging is P2, scheduling is P1 (a timer that wakes agents), and learning
is out of scope. The scheduler's *shape* — persisted task, next-run time, run log — is
worth remembering for P1.

**Skip:** all three for now.

## What the second reference changed in the plan

- **ADR-016** records OpenJarvis as a second read-only reference: Paperclip for
  orchestration, OpenJarvis for the local-first stack. Apache-2.0, study only.
- **ADR-015's successor is hybrid retrieval**, not pgvector: FTS5 lexical + dense cosine
  fused with RRF, on the database SKYLAR already uses. Recorded in ADR-016's consequence
  and in Phase 7's note, so the deferred task has a named next step.
- **Phase 9 gains a sensitive-file deny list** in 9.2, ahead of the permission gate.
- **Phase 10's `runs` table records ttft and turns**, not only tokens and cost.
- **Backlog additions:** an OpenAI-compatible endpoint; an outbound PII/secret scan with
  WARN/REDACT/BLOCK, run incrementally if it ever meets a stream.
- **No code was copied**, and `reference/` stays excluded from lint, types, tests, secret
  scanning, CI and editor search.
