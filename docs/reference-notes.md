# Reference notes: Paperclip

Phase 2 deliverable. What a mature agent orchestrator does, what SKYLAR will do instead,
and what we deliberately skip. Paperclip stays a **reference only** (ADR-002).

| | |
|---|---|
| Repository | `https://github.com/paperclipai/paperclip` |
| Commit studied | `414abc2dbf2eda2e09064be6fbf2233b097f411e` (`fix(execution-target): give a failed Git context probe a stable error code (#22093)`, 20 Nov 2026) |
| Local clone | `reference/paperclip` (shallow, git-ignored) |
| Licence | MIT — keep the notice with anything copied |
| Files read | `README.md`, `AGENTS.md`, `DESIGN.md`, `ROADMAP.md`, `doc/heartbeat-internals.md`, `packages/db/src/schema/{agents,issues,approvals,budget_policies,activity_log,agent_instruction_revisions}.ts`, `packages/shared/src/constants.ts`, `skills/paperclip/SKILL.md`, `rules/*.mdc` |

`reference/paperclip-master` is an unpacked source archive with no `.git`, so it has no
recordable provenance. Study `reference/paperclip`; re-clone with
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
