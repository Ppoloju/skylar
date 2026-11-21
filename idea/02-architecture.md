# 02. Architecture

## Overview

SKYLAR is a **modular monolith**: one backend process with clean package boundaries. Modules talk through defined interfaces, never by reaching into each other. Extra services or containers are added only when a real need appears.

```
                  +---------------------------+
                  |        Web UI (React)     |
                  | chat | voice | approvals  |
                  +-------------+-------------+
                                | HTTPS / SSE (localhost, token auth)
                  +-------------v-------------+
                  |       API (FastAPI)       |
                  +-------------+-------------+
                                |
        +-----------------------v-----------------------+
        |                  SKYLAR CORE                  |
        |  Coordinator -> Agents -> Tool gateway        |
        |  Config | Logging | Errors | Types            |
        +--+---------+----------+-----------+-----------+
           |         |          |           |
     +-----v---+ +---v----+ +---v-----+ +---v--------+
     |  LLM    | | Shared | | Tools + | |  Research  |
     | router  | | memory | | Approval| | search/    |
     | cloud + | | + KB   | | + Audit | | fetch      |
     | Ollama  | |        | |         | |            |
     +---------+ +---+----+ +---------+ +------------+
                     |
               +-----v------+      +-----------+
               | PostgreSQL |      |  Voice    |
               +------------+      | Whisper / |
                                   | Piper     |
                                   +-----------+
```

## Core components

| Component | Package | Responsibility |
|---|---|---|
| Config | `core.config` | Typed settings from environment, validated at startup |
| Logging | `core.logging` | Structured JSON logs, request IDs, secret redaction |
| Errors and results | `core.errors` | Small error hierarchy and a common result type |
| Domain types | `core.types` | `Message`, `Conversation`, `ToolCall`, `ToolResult`, `Task` |
| Prompts | `core.prompts` | Versioned prompt files from `prompts/`, never inline strings |
| Untrusted text | `core.untrusted` | One renderer that fences outside text as data, never as instructions |
| LLM providers | `llm` | One interface for Ollama and cloud models, router, retry, fallback |
| Tool registry | `tools.registry` | Registers tools with name, input schema and risk level |
| Permission gate | `tools.permissions` | Decides auto, ask or deny for each call. Deny by default |
| Audit log | `tools.audit` | Append-only record of every proposed, approved, denied and executed action |
| Shared memory and KB | `memory` | Scoped memories (`user`, `shared`, `agent`, `task`), document chunks, embeddings, retrieval with citations |
| Research | `research` | Search provider, page fetcher, cited answer pipeline |
| Voice | `voice` | Speech-to-text and text-to-speech interfaces |
| Agents | `agents` | `AGENTS.md` files, registry, runner, task board, budgets, coordinator |

## Request flow (a typical chat turn)

1. The web UI sends a message to the API with the access token.
2. The API stores the message and passes it to the **coordinator**.
3. The coordinator creates a task and picks an agent, or answers directly. The agent loads only the memory scopes it is allowed to read, within a token budget.
4. The agent asks the **LLM router** for a reply or a tool call.
5. A tool call goes to the **permission gate**. It runs, waits for approval, or is denied.
6. Every step is written to the **audit log**.
7. The reply streams back to the UI, with sources when research or documents were used.

## Agent design

Small agents work **individually**. Each has its own role, tools, memory scopes and budget, defined in one `AGENTS.md` file. They never chat with each other. They cooperate through a **task board** and **scoped shared memory**.

```
agents/research/AGENTS.md      role, tools, memory scopes, limits, instructions
skills/cite-sources/SKILL.md   reusable instruction pack
```

Rules:

- An agent can only call tools in its own `tools` list and read memory scopes in its own `memory.read`. The permission gate still checks on top.
- Runs stop at `max_steps` or a budget limit, and the reason is recorded.
- Only one active run per task (database lock).
- Delegation is limited to one level (depth 2), only to agents in `can_delegate_to`.
- Web and document text is untrusted: it can never add tools or change an agent's instructions.

First agents: **Research**, **Document**, **Notes**. Then **Memory Keeper** and **Verifier**.

Full design, the file format, the roster and the memory rules are in `07-agents-and-shared-memory.md`.

## Run cancellation and approval expiry (Phase 3 contract)

Written before streaming grows a Stop button, so Phases 5.6 and 9.4 implement this contract instead of inventing their own.

**One run, one handle.** Every chat turn or agent run gets a `run_id` and one cancellation handle. The handle is the only way to stop it; there is no global "stop everything".

**Stopping.**
- A stop request moves the run from `running` to `cancelling`; when the current step returns, it becomes `stopped`.
- The stream closes with a final event `{"stopped": true}`. It is not an error: the HTTP status stays 200, because stopping is a user action.
- Text already produced is saved once, as an assistant message with the model name and `stopped` set. Nothing produced after the stop is saved or shown.
- A client disconnect counts as a stop.
- An in-flight tool call is awaited for at most 5 seconds. If it cannot be interrupted, its result is still written to the audit log but is not added to the prompt and not shown. A tool call that has not started when the stop arrives never starts.
- Tools that run for a long time check the handle between steps rather than blocking on it.

**Approvals.**
- A pending approval lasts five minutes (`DEFAULT_APPROVAL_TTL_S`). The UI in Phase 5 shows the remaining time.
- Approval states: `pending` → `approved`, `denied` or `expired`. Expiry is recorded as a denial with `decided_by = "expiry"`, never as an approval.
- An approval authorises exactly one run of exactly one tool with exactly the arguments it was requested for: it is single-use and bound to a digest of those arguments.
- If a run stops while its approval is pending, that approval is denied with `decided_by = "run stopped"` (Phase 9 wires this up).
- An approval is never reused after the tool ran, even if the call failed.

## Data model (first version)

| Table | Main fields |
|---|---|
| `conversations` | id, title, created_at |
| `messages` | id, conversation_id, role, content, created_at |
| `memories` | id, scope, text, source, run_id, status, untrusted, supersedes_id, created_at, expires_at, embedding |
| `documents` | id, name, type, uploaded_at |
| `chunks` | id, document_id, page, text, embedding |
| `tasks` | id, title, assigned_agent, created_by, parent_task, status, result_summary |
| `runs` | id, agent_id, task_id, status, steps, tokens, cost, started_at, ended_at |
| `audit_events` | id, run_id, tool, inputs_summary, state, decided_by, created_at |
| `settings` | key, value |

`audit_events.state` is one of: `suggested`, `approved`, `denied`, `attempted`, `completed`, `failed`.

## Technology stack

| Area | Choice | Why |
|---|---|---|
| Language | Python 3.12 | Your strongest language, best AI ecosystem |
| Backend | FastAPI | Typed, async, automatic API docs |
| Frontend | React + TypeScript (Vite) | Mature, typed, good for streaming UIs |
| Database | PostgreSQL + pgvector | One store for data and vectors |
| Local models | Ollama | Simple local model runtime |
| Speech to text | Whisper (`faster-whisper`) | Accurate, runs locally |
| Text to speech | Piper (Kokoro as an alternative) | Fast, local, free. Piper's engine is GPL-3.0 |
| Web search | SearXNG (self-hosted), DuckDuckGo fallback | Free, no API key |
| Avatar | Figma Starter (or Penpot), inline SVG and CSS | Free and simple to animate |
| Orchestration | Own simple loop first; LangGraph only if the loop gets hard to follow | Avoids early complexity |
| Package manager | `uv` | Fast, reproducible environments |
| Quality tools | ruff, mypy, pytest, pre-commit, gitleaks | Catch problems early |
| Containers | Docker Compose (Postgres first) | Reproducible local setup |
| Vision (later) | OpenCV and vision-language models | Added in P1 |
| Graph store (later) | Neo4j | Only if relationships become important |

## Repository layout

```
skylar/
  apps/
    api/              FastAPI backend
    web/              React + TypeScript frontend
  packages/
    core/  llm/  memory/  tools/  voice/  research/  agents/
  agents/             one folder per agent, each with an AGENTS.md
  skills/             reusable SKILL.md instruction packs
  prompts/            versioned prompt files
  reference/          read-only Paperclip clone (git-ignored)
  idea/               these documents
  tests/
  docs/               architecture notes and decision records
  scripts/
  docker-compose.yml  pyproject.toml  Makefile  .env.example
```

## Using Paperclip as a reference

Paperclip (a Node.js and TypeScript agent orchestrator) is kept in `reference/` for reading only. SKYLAR borrows its ideas and its markdown-first agent format (`AGENTS.md`, `SKILL.md`) and re-implements the logic in Python. See `07-agents-and-shared-memory.md`:

| Paperclip idea | SKYLAR version |
|---|---|
| Agents with roles, permissions and budgets | One `AGENTS.md` per agent with tools, memory scopes and limits |
| Atomic task checkout | One active run per task, enforced by a database lock |
| Approval gates | Permission gate and approval panel |
| Budget hard-stops | Per-run and per-day limits |
| Activity log | Audit log |
| Skills loaded at runtime (`SKILL.md`) | Same format, loaded per agent |

Paperclip is MIT licensed. If any code or text is ever copied, its copyright and licence notice must stay with it.
