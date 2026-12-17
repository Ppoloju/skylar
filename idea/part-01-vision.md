# SKYLAR - Part 1 of 10: Vision, requirements and decisions

> Part 1 of 10 · Sections 1-3
> Index, status and how to read: [idea/README.md](README.md) · Next: [Part 2](part-02-machine-and-tokens.md)

---

What SKYLAR is, every requirement it answers, and the decisions that shaped it.

## 1. Purpose and vision

### 1.1 What SKYLAR is

SKYLAR is a personal AI platform that lives on your own laptop. You talk to it like a person ("Sky, are you awake?"), it keeps listening and chatting until you say goodbye, and it helps with everything from small talk to analysis, learning, coding practice, placement preparation, email, spreadsheets, forms and automations. It runs on **free, open, local models**. It does not send your conversations to anyone.

### 1.2 Personality: friend, guide, partner

I read "partner" as **teammate and collaborator**. SKYLAR plays three roles:

| Role | What it means | How it shows up |
|---|---|---|
| Friend | Warm, relaxed, remembers what matters to you | Casual voice, celebrates wins, notices when you are stressed, offers a break or a plan |
| Guide | Teaches, plans, gives honest feedback | Explains in several ways, checks understanding, builds study plans, tells you when a plan has a problem |
| Partner | Works beside you on projects | Takes tasks, reports progress, asks before acting, shares the credit |

Rules that make a good friend, built into the design:

1. **Honest over flattering.** It disagrees kindly and flags risks.
2. **Remembers with your permission.** You can see, edit and delete everything it remembers.
3. **Respects your time.** No guilt, no pressure to keep talking. Proactive check-ins are off unless you turn them on.
4. **Supports your real life.** It encourages friends, family, teachers and mentors. It does not try to replace them.
5. **Always clear it is an AI.** It never claims to be human or to have lived experience. The avatar shows status, not claimed feelings.
6. **Safe in hard moments.** If you are in distress it responds with care, encourages you to reach a trusted person or local crisis support, and does not handle it alone.
7. **No manipulation.** No flattery to keep you talking, no emotional pressure, no hidden persuasion.
8. **Private by default.** Personal talk stays on your machine. Sensitive topics (health, money, relationships) are stored only if you choose.

Persona settings you control: preferred name, tone (casual, warm, professional), humour, directness of feedback, check-ins (off by default), quiet hours, topics to avoid, memory categories allowed.

### 1.3 Core promises

| Promise | Meaning |
|---|---|
| Free | Every tool and model used has a free option. No subscriptions, no tokens bought, nobody else pays |
| Local | Models run on your laptop. No cloud AI. No API keys from other providers |
| Private | Conversations and personal data stay in an encrypted folder on your machine |
| Legal | Internet data comes only from permitted sources (Section 11.6) |
| Safe | Actions with side effects need your approval and are logged |
| Learning | It learns about you, new skills and new topics, but only through steps you can see and approve |
| Honest | It says when it does not know, and shows sources |

### 1.4 Honest expectations

- **"Best AI yet"** is a direction, not a promise. A small local model on a 4-core laptop cannot match the largest cloud models at hard reasoning. SKYLAR closes the gap with tools (code execution, calculators, search over your own graph), step-by-step decomposition, self-checks, and bigger local models when you have more free RAM. We measure progress with our own test sets (Section 16).
- **"From scratch"** means: your own architecture, voice loop, memory graph, agents, skills, security layer and small models you train yourself. It does **not** mean training a large language model from zero. That is not possible on this laptop. SKYLAR uses free pretrained open models and fine-tunes small ones where it helps.
- **Free training** uses Google Colab or Kaggle free tiers *(verify current limits)* and **only public or synthetic data**, never your personal data.

---

### 1.5 A day with SKYLAR

This is what the finished product feels like.

**Morning.** You open the laptop. The avatar is asleep in the corner, eyes closed, breathing slowly. You say, "Hey Skylar, are you awake?" The avatar opens its eyes, stretches, floats to the middle of the screen and says, "Morning! Yes, I'm here." You say, "Give me my digest." SKYLAR reads three things aloud: today's calendar, two emails that need a reply (it found them with Gmail's own search and read only those two), and a reminder that your mock interview is at five. It asks, "Want me to draft replies?" You say yes. It shows the drafts on screen. It never sends anything until you say "send".

**Study time.** You say, "Let's practise recursion." No wake word is needed now, because it is still listening. SKYLAR remembers from your learner profile that you like examples first. It explains with a small story, asks you to trace a tiny function, notices you mixed up the base case, and walks back to the prerequisite idea (function calls). The avatar tilts its head when it asks a question and does a little bounce when you get it right. You say, "Okay, that's enough for now. Thanks, Sky." It says, "Nice work. See you later," waves, and the avatar drifts back to the corner.

**Work.** Later: "Hey Sky, find the placement drive email and put the deadline in my sheet." It uses Gmail search, finds the date, shows the cell it will change with the old and new value, and waits. You say "yes". It updates the sheet and remembers where the data came from.

**Something new.** You ask it to rename a batch of files by a pattern it has never done. The avatar looks sideways. SKYLAR says, "I can't do that yet. I can learn it with a small script. It needs access to the Downloads folder only. Shall I try?" You say yes. It writes the skill, tests it on fake files, shows you the result and the permissions, and installs it only after you approve.

**Evening.** "Good night, Skylar." The avatar yawns, curls up and falls asleep. The microphone checks only for the wake phrase. Nothing is recorded or sent anywhere. Your conversations, memories and tokens all live in an encrypted folder on your own drive.

---

## 2. Requirements register (everything you asked for)

| ID | Requirement (condensed) | Where it is handled |
|---|---|---|
| R01 | Natural conversation, not press-to-talk. "Sky, are you awake?" wakes it. It listens until you say bye, go to sleep or another closing phrase. "Hey ..." can also wake it. More interactive | Section 6 |
| R02 | Use all available free models. List them. Explain how to create them. Build one model after another | Sections 7, 8 |
| R03 | Some phases are done. Review them and plan accordingly | Sections 15.6, 15.7, 16 (progress ledger and audit prompts) |
| R04 | Best AI: complex analysis, AI and ML work, and simple conversation | Sections 1.4, 9 |
| R05 | Link all apps. Carry out automations. Connect Gmail | Section 11 |
| R06 | Learn on its own. If an automation is missing, tell me, I confirm, then it learns | Section 11.5 |
| R07 | Friendly. Used for good purposes | Sections 1.2, 13 |
| R08 | Collect internet data in a legal way and use it to answer me | Section 11.6 |
| R09 | Conversations private. No data leakage | Section 13 |
| R10 | Keep it free for now. Free resources. No deployment until everything is done | Sections 1.3, 17 |
| R11 | Laptop: Windows, 4 cores, 4.34 GB free of 15.87 GB. Where to create the project for good speed and storage | Section 4 |
| R12 | What are tokens, how to minimise them, never pay for them | Section 5 |
| R13 | Graph-style architecture (like Graphify) so it does not read all data every time | Section 5 |
| R14 | No other company's API key. Build from scratch | Sections 1.4, 3 |
| R15 | Help me learn English or any subject, practise coding, prepare for placements. Teach in the best way. Understand me | Section 10 |
| R16 | Access my Sheets and documents, retrieve data, fill forms. Learn continuously | Section 11 |
| R17 | Include features of Paperclip and OpenJarvis | Section 12 |
| R18 | Two repos (frontend; backend + database + scripts), **now changed to one monorepo that can be split later**. Structured files | Section 15 |
| R19 | No containers at all: no Docker, no Kubernetes (ADR-017) | Sections 3, 16 (Phase 0.4, retired); Appendix J, ADR-017 |
| R20 | An old incomplete `skylar` project exists. Modify it to this idea. Very good security | Sections 13, 15.6 |
| R21 | One documentation file covering all of this and this chat. Miss nothing | This file |
| R22 | SKYLAR as best friend, guide and partner | Section 1.2 |
| R23 | Cute, approachable avatar made in Figma | Section 14 |
| R24 | Small agents working individually, sharing memory, using Paperclip as the base | Sections 9, 12 |
| R25 | Use Freebuff. Create a repo. Guide from the start. Folder with `reference/paperclip` and the idea file | Sections 15, 19 |
| R26 | Add the SentinelMind documents. Keep it as a **sub-module inside the one master project** (nothing has a deadline) | Section 15.10, Appendix A |
| R27 | Mark AI tasks `[]`, completed tasks `[X]`. Reliability, readability, security first. Sole author | Section 16 |
| R28 | The original vision: 19 modules, three operating modes, roadmap, rules | Appendix B |
| R29 | D: drive has 699 GB free of 706 GB. Where to create the project | Section 4.3 |
| R30 | Give the idea in detail. Name the file `idea.md` | Part 1, Section 1.5 (the detail now fills Parts 1 to 10) |
| R31 | Monorepo structure that can be divided into separate frontend and backend repos | Sections 15.1, 15.5 |
| R32 | Avatar from Figma that moves on screen, changes expressions and looks nice | Section 14 |
| R33 | Tools: Freebuff, Cursor, VS Code, Devin, Antigravity | Section 19 |
| R34 | Never commit with a co-author. Small commit messages | Section 19.3 |
| R35 | Databases: Redis, Elasticsearch, MongoDB, PostgreSQL, Cassandra, Neo4j ("4s" unclear) | Section 18 |
| R36 | Continue after the cut-off: SentinelMind appendix and the rest | Appendices A to C |
| R37 | One master with sub-modules, because nothing has a deadline | Section 15.10 |
| R38 | Estimate the time if free tools are used to generate the work | Section 21 |

---

## 3. Decisions and what changed from the earlier plan

Your new requirements override earlier choices. This table is the summary.

| Topic | Earlier plan | Now |
|---|---|---|
| Voice | Push-to-talk first, wake word later | **Always-on**: wake by name, keep talking until a closing phrase |
| Models | Local first, optional cloud | **Local only.** No cloud AI, no API keys |
| Repositories | One monorepo, then two repos | **One monorepo** `skylar` (`backend/`, `frontend/`) that splits into two repos without moving code again (Section 15) |
| Deployment | Early (database in Docker) | **No containers.** One native process; PostgreSQL is reachable through `DATABASE_URL` only (ADR-017) |
| Database | PostgreSQL + pgvector | **SQLite by default, PostgreSQL by URL** (ADR-010); pgvector deferred (ADR-015). Neo4j, Redis, Elasticsearch, MongoDB and Cassandra are adopted or tested later (Section 18) |
| Memory | Vector search over documents | **Graph-first memory** (Graphify style). Vectors only over short node summaries |
| Dev environment | WSL 2 + Docker Desktop | **Native Windows first** (microphone access, less RAM). WSL only if a tool needs it |
| Text to speech | Piper | **Piper** `en_US-lessac-medium` through a resident worker process, chosen by measurement (ADR-013, ADR-014). The engine is GPL-3.0, so it runs as a separate program; Kokoro stays the documented swap |
| Agents | Paperclip is reference only | **Adopt Paperclip's features** (agents, heartbeats, budgets, approvals, skills), re-implemented in Python, plus OpenJarvis ideas |
| Cybersecurity | A P2 module inside SKYLAR, then a separate project | **SentinelMind is a sub-module** of the master (`modules/sentinelmind`), isolated and optional. I first suggested a separate project. Your answer that nothing has a deadline makes one master with sub-modules the better fit (Section 15.10) |
| Tutor | Not planned | **Core module** (English, any subject, coding, placements) |
| Google apps | Later (P1) | **Pulled forward**, read-only first |
| Learning new automations | Not planned | **Learn-with-confirmation loop** |
| Phase numbering | 0 to 11, with 6B | **0 to 12**, with 2B (walking skeleton) and 6B (avatar) (Section 16) |
| Coding tools | Freebuff only | **Freebuff, Cursor, VS Code, Devin, Antigravity** with one rules source (`AGENTS.md`) and commits with **no co-author** (Section 19). None sees your private data folder |
| Drive | C: or D: | **D:** (699 GB free) for code and data |
| Avatar | A few static states | **A living avatar** that moves, blinks and changes expressions (Section 14) |

---

---

## Post-Part-10 scope reconciliation update (17 December 2026)

This section adds the current documented scope. It does not remove or replace the original text above.

### Current scope status

- The project scope is now recorded in ten parts plus `idea/README.md`.
- `idea/README.md` is the scope index.
- `idea/part-06-implementation-plan.md` remains the only implementation ledger.
- `docs/SKYLAR_MASTER_BLUEPRINT.md` is the consolidated architecture and planning index.

### Central platform

SKYLAR has a central platform. The central platform is the integration and orchestration authority. It owns:

- The user-facing application.
- Policy enforcement.
- Authentication and authorisation.
- Module registry.
- Scheduling and coordination.
- Central audit records.

Independent modules own their internal implementation. Modules do not access another module's private database. Modules communicate through versioned contracts and explicit adapters.

### Existing and proposed scope

- E01-E11 are existing functionality boundaries.
- M01-M17 are proposed module boundaries.
- Proposed modules are not implemented until approved and verified.
- The modular architecture is documented in `docs/SKYLAR_MASTER_BLUEPRINT.md` and the architecture catalogues.

### Governance

- Six development tools are selected: Freebuff, Devin, GitHub Copilot, GitHub Codespaces, Antigravity, and Google Jules.
- The no-coauthor policy is absolute. A5 is absent, so commit controls remain manual.
- SentinelMind is specified but not built. It stays inside M14 and defensive-only.
- DevPilot is in M12 and is read-only by default.
- The reference-repository catalogue contains 103 unique repositories. It is research only.

### Readiness

Part 10 status is `READY_WITH_EXPLICIT_PRECONDITIONS`. Implementation is not authorised. Part 11 status is `FINALIZED_WITH_FINDINGS_AND_COMMITTED`.
