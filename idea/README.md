# SKYLAR

**A modular, secure, voice-and-vision personal AI assistant, inspired by JARVIS.**

| | |
|---|---|
| Author | Sole author |
| Stage | Phases 1 to 7 built and tested (chat, web interface, voice, memory, documents); Phase 8 next |
| First goal | A tested prototype: chat, voice and a friendly avatar, shared memory, document Q&A, cited web research, approval-gated tools, small agents |
| Docs version | 0.26 |
| Last updated | 25 November 2026 |

---

## In one paragraph

SKYLAR starts as a chat assistant and grows, one tested step at a time, into a personal AI platform that can talk, listen, remember, research, and act on your computer with your approval. It is built as a **modular monolith** in Python: one backend, clear package boundaries, and a few small agents with narrow jobs that cooperate through a task board and shared memory, all behind a permission gate and an audit log. Reliability, readability and security come before features.

## What is in this folder

| File | Read it when you want to know... |
|---|---|
| [01-vision.md](01-vision.md) | What SKYLAR is, what it will do, and what the prototype includes and leaves out |
| [02-architecture.md](02-architecture.md) | How the pieces fit together, the tech stack, data model and agent design |
| [03-implementation-plan.md](03-implementation-plan.md) | The step-by-step build plan from an empty folder to a working prototype |
| [04-security-privacy-risks.md](04-security-privacy-risks.md) | Threats, safety rules, privacy and legal points, and risks |
| [05-status-and-decisions.md](05-status-and-decisions.md) | Feature status, decision log, weekly review template and change log |
| [06-tools-and-costs.md](06-tools-and-costs.md) | Which tools are free, which have limits or licence terms, and how to stay at $0 |
| [07-agents-and-shared-memory.md](07-agents-and-shared-memory.md) | How the small agents work, the task board, and the shared memory rules |
| [08-avatar-design-brief.md](08-avatar-design-brief.md) | The friendly avatar: concept, states, Figma setup, export and animation |

Suggested reading order: this file, then 01, 02, 07, 03. Read 06 when you set up your tools and 08 when you reach the avatar. Keep 05 open while you work.

## How to read the checklists

| Mark | Meaning |
|---|---|
| `[]` | Task written by AI and not done yet |
| `[X]` | Task finished **and** its check passed |

Change `[]` to `[X]` only after the task's own verification succeeds. Every phase ends with a **Gate**: do not start the next phase until every box in the gate is `[X]`.

> Tip: GitHub only shows clickable checkboxes for `[ ]` (with a space). If you want that, find and replace `[]` with `[ ]` once.

## Working rules

1. Build one step at a time and test it before moving on.
2. Never claim a feature works until it is implemented and tested.
3. Keep the project structure clean and every module documented.
4. Use Git from day one, with small commits.
5. Keep API keys and passwords out of the code and out of Git.
6. Add modules without breaking existing ones.
7. Prefer simple designs; add complexity only when a need is proven.
8. Keep a record of what is done and what is pending (`05-status-and-decisions.md`).
9. Treat web pages, documents and tool outputs as untrusted input.
10. Any action with side effects needs approval and is written to the audit log.
11. Free first: every prototype tool needs a free option. Paid services are optional upgrades.

## Glossary

| Term | Meaning |
|---|---|
| **Agent** | A small worker with one role, a short list of allowed tools and a budget |
| **Coordinator** | The part of SKYLAR core that picks which agent handles a request |
| **Tool** | A function SKYLAR can call, such as read a file or search the web |
| **Risk level** | A label on each tool: `read`, `write`, `external` or `destructive` |
| **Permission gate** | The check that decides whether a tool call runs, needs approval, or is denied |
| **Audit log** | A permanent record of every proposed, approved, denied and executed action |
| **RAG** | Retrieval-augmented generation: find relevant text first, then answer with sources |
| **ADR** | Architecture Decision Record: a short note explaining why a choice was made |
| **Gate** | A checklist at the end of a phase that must be complete before moving on |
| **Reference** | The read-only Paperclip and OpenJarvis repositories, studied for ideas and never used as dependencies (ADR-002, ADR-016) |
| **Task board** | The shared list of tasks that agents check out one at a time |
| **Shared memory** | Memories grouped by scope (`user`, `shared`, `agent`, `task`) with rules for who can read and write |
| **AGENTS.md / SKILL.md** | Text files that define an agent and a reusable instruction pack |
