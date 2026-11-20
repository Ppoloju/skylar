# 01. Vision and Scope

## Purpose

Build a personal AI assistant that can **think, listen, speak, see, remember, research and act**, while staying under the user's control. SKYLAR is meant to become a personal AI platform, not only a chatbot.

## Design principles

| Principle | What it means in practice |
|---|---|
| Reliable | Typed code, tests, timeouts, retries, clear errors, one-command startup |
| Understandable | Small modules, one job each, short docs, written decisions |
| Secure | Deny by default, approval for side effects, secrets never in code, audit everything |
| Private | Local-first where possible, user can review, export and delete all data |
| Honest | SKYLAR separates what it *suggested*, *attempted* and *completed* |
| Incremental | Each module is finished and tested before the next begins |
| Free-first | Every prototype tool has a free option. Paid services are optional upgrades |

## Capabilities and priority

Priorities: **P0** = in the prototype, **P1** = next, **P2** = later.

| # | Capability | What it covers | Priority |
|---|---|---|---|
| 1 | Conversation and reasoning | Natural chat, context, multi-step reasoning, answer checking | P0 |
| 2 | Multi-model layer | Cloud and local models behind one interface, routing and fallback | P0 |
| 3 | Voice and avatar | Speech to text, text to speech, push-to-talk, and a cute 2D avatar designed in Figma that reacts to voice and agent states | P0 |
| 4 | Shared memory and knowledge base | Scoped memories (user, shared, agent, task), uploaded documents, cited answers, delete controls | P0 |
| 5 | Web research | Search, read pages, cited reports, claim checking | P0 |
| 6 | Safe tools and approvals | File, URL and command tools behind a permission gate | P0 |
| 7 | Small agents | Research, Document and Notes agents that work individually with their own tools and budgets, cooperating through a task board and shared memory | P0 |
| 8 | Task scheduling | Reminders, recurring jobs, scheduled research reports | P1 |
| 9 | Screen and camera vision | Screenshots, OCR, camera with consent | P1 |
| 10 | Browser and computer control | Browser workflows, desktop automation with approval | P1 |
| 11 | Email and calendar | Gmail and Google Calendar through official APIs | P1 |
| 12 | Coding agent | Write, run and test code in a sandbox | P1 |
| 13 | Model laboratory | Track, test and compare AI models | P2 |
| 14 | Phone calls | AI calls through a telephony provider, with disclosure and consent | P2 |
| 15 | Messaging | SMS and WhatsApp through official APIs | P2 |
| 16 | Cybersecurity lab | Analysis of systems you own or are authorised to test | P2 |
| 17 | Proactive assistance | Background monitoring and alerts you can pause and stop | P2 |
| 18 | JARVIS interface and 3D avatar | Animated dashboard, voice waveform, 3D avatar | P2 |
| 19 | Android companion | Mobile app connected to the SKYLAR backend | P2 |
| 20 | Smart home and robotics | Compatible devices through official integrations | P2 |

## Operating modes

| Mode | Behaviour | In the prototype |
|---|---|---|
| **Ask** | Answers and researches. Never runs actions. | Yes |
| **Assist** | Prepares an action, asks for approval, runs it, reports the result | Yes |
| **Authorized Autonomous** | Runs pre-approved routine workflows within user-set limits | No (after the prototype) |

Sensitive actions always need confirmation: calls, messages, purchases, payments, deletions and account changes.

## Prototype definition

The prototype is a **vertical slice**: a small version of every hard part, working end to end.

**Included (P0):** chat with streaming, swappable model layer, web interface, push-to-talk voice, a friendly 2D avatar (Figma), scoped shared memory, document Q&A, cited web research, approval-gated tools, audit log, three small agents on a task board, settings and a stop button, all runnable with free tools.

**Not included:** camera and facial analysis, screen vision, browser and desktop automation, email, calendar, phone calls, messaging, cybersecurity lab, scheduler, model laboratory, Android app, smart home, and the JARVIS-style dashboard with a 3D avatar (the 2D SVG avatar **is** included, in Phase 6B).

**Why a slice:** it forces every important design question (models, tools, permissions, memory, retrieval, agents, streaming) to be answered once. Later modules then plug into interfaces that already exist.

## Prototype success criteria

The prototype is accepted only when **all** of these are true on a clean install:

- [] Chat answers stream in the web interface and survive a backend restart.
- [] A spoken question gets a spoken answer within your latency target (suggested: under 5 seconds).
- [] A saved memory is recalled later and can be viewed, edited and deleted.
- [] A question about an uploaded PDF is answered with the document name and page as the source.
- [] A web research answer shows its sources and flags an unsupported claim in a test.
- [] A file is created only after approval, and a denied deletion does not happen.
- [] The three agents each complete a task, and their cost and steps appear in the run history.
- [] Agents cannot read memory scopes or use tools outside their own `AGENTS.md`, and a write to shared memory waits for approval.
- [] The avatar changes between idle, listening, thinking and speaking, and respects reduced motion.
- [] The whole prototype runs on free tools only, with cloud models switched off.
- [] A malicious instruction hidden in a web page or document triggers no tool call.
- [] All tests, lint and type checks pass, and `05-status-and-decisions.md` is up to date.

## Out of scope (for now)

- Unauthorised access to any system, bypassing third-party security, or covert monitoring of people.
- Calling or messaging people as a human, or without disclosing that SKYLAR is an AI.
- Treating facial expression analysis as proof of anyone's emotions or intentions. It may only give cautious, uncertain observations, with consent.
- SKYLAR changing its own production code or model behaviour without testing, backups and your approval.
