# SKYLAR - Part 10 of 10: Appendices G-M: tools, task board, avatar, ADRs, benchmarks and references

> Part 10 of 10 · Appendices G-M
> Index, status and how to read: [idea/README.md](README.md) · Previous: [Part 9](part-09-appendices-a-f.md) · End of the set.

---

The tool audit, the agent task board, the avatar detail, the decision log, and the measurements.

## Appendix G: Tools and costs

The free-tool audit, where money could enter, the fully free setup and the licence checklist.

**Short answer:** yes, the whole prototype can be built and run for **$0**. A few tools have limits or licence terms to know about, and cloud AI models are the one area that is normally paid.

Prices and limits below were checked on vendor or review pages in September to November 2026 where marked. They change, so re-check before relying on them.

### Free-first rule

Every tool in the prototype must have a free option. Paid options (cloud models, paid search) are **optional upgrades** behind a switch in the settings, and the default monthly cloud budget is **0**.

### Tool audit

| Tool | Used for | Cost | Things to know |
|---|---|---|---|
| Python, FastAPI, SQLAlchemy, Alembic | Backend | Free, open source | |
| React, TypeScript, Vite, Node.js | Web interface | Free, open source | |
| PostgreSQL + pgvector | Data and vector search | Free, open source | |
| Git, VS Code, WSL 2 | Development | Free | WSL 2 is part of Windows 10 (build 19041 or newer) |
| `uv`, ruff, mypy, pytest, pre-commit, gitleaks | Quality checks | Free, open source | |
| Vitest, Playwright | Frontend tests | Free, open source | |
| Ollama | Local AI models | Free | Each model has its own licence. Speed depends on your RAM and GPU |
| Whisper (`faster-whisper`) | Speech to text | Free, open source | Runs locally |
| Piper | Text to speech | Free | The engine moved to a new repository (OHF-Voice/piper1-gpl) and is now **GPL-3.0**. The old MIT repository is archived. Each voice has its own licence. Fine for personal use. Kokoro-82M (Apache-2.0) is an alternative |
| SearXNG (self-hosted) | Web search | Free, no limit | Runs as its own process on this machine or another; aggregates many search engines |
| DuckDuckGo search (scraped) | Web search fallback | Free | Unofficial, can break. Use as a fallback only |
| Tavily | Web search (optional) | Free tier: 1,000 credits per month, no card | Optional upgrade |
| Brave Search API | Web search | **Not free** | One 2026 source says the free tier ended in February 2026 and was replaced by monthly credits. Verify before using |
| Figma (Starter plan) | Avatar design | Free | Unlimited personal drafts, 3 Figma Design files per team, 150 AI credits per day (500 per month), 30 days of version history. Exports work on the free plan |
| Penpot | Avatar design (alternative) | Free, open source | SVG-native files you fully own |
| SVGO | Clean up exported SVG | Free, open source | |
| GitHub and GitHub Actions | Code hosting and CI | Free tier | Check the current free minutes for private repositories |
| Paperclip | Design reference | Free (MIT licence) | Read-only reference. Nothing from it is run |
| OpenCV | Vision (later) | Free, open source | |

### Where money may enter

| Item | Why | How to avoid it |
|---|---|---|
| Cloud AI model API | Better quality and speed than small local models | Run local-only (Ollama). Add a cloud model later with a hard monthly cap |
| Paid web search | More reliable results | Use SearXNG, with the Tavily free tier as a bonus |
| Telephony (Twilio or similar) | AI phone calls (later phase) | Not in the prototype |
| Figma paid plan | More than 3 team files | Use personal drafts, one file with many pages, or Penpot |
| Domain, hosting | Remote access (later) | Not in the prototype. Use localhost |

### Fully free setup (recommended for the prototype)

| Need | Free choice |
|---|---|
| Chat model | Ollama with a small model |
| Embeddings | Local embedding model through Ollama |
| Speech to text | `faster-whisper` |
| Text to speech | Piper (or Kokoro) |
| Web search | SearXNG, then DuckDuckGo as fallback |
| Avatar design | Figma Starter drafts, or Penpot |
| Database | PostgreSQL with pgvector, run on this machine or another one |

Trade-off: local models are slower and less capable than cloud models. With 16 to 32 GB of RAM, smaller quantised models should run, but test your own machine in Phase 0 and Phase 3 before promising yourself a speed.

### Settings that protect your wallet

- [] `LLM_MODE=local-only` by default. Cloud providers are used only when you turn them on.
- [] `MONTHLY_CLOUD_BUDGET=0` by default. The router refuses cloud calls once the budget is used.
- [] Cost shown in the run history for every agent run.
- [] A warning at 80 percent of any budget.

### Licence checklist

- [X] Record the licence of every dependency and every model in Appendix G. (The tables below, read on 11 Dec 2026 from the installed trees: 80 Python entries and 139 npm packages, each non-permissive licence named, and every model and voice the app uses.)
- [X] Note the Piper GPL-3.0 engine and each voice's licence before you share or distribute SKYLAR. (`piper-tts` 1.8.0 is GPL-3.0-or-later. The old default voice `en_US-lessac-medium` was trained on the Lessac Blizzard 2013 corpus, whose licence is research-only; on 19 December 2026 the default changed to `en_US-ljspeech-medium`, whose LJ Speech dataset is public domain and trained from scratch. Both are written down below with the consequence.)
- [X] Use only your own artwork (or clearly licensed assets) for the avatar. (The page's `AgentAvatar` and the desktop sprite are drawn in code in this repository; no third-party image or character asset is used. The Figma avatar is still unbuilt, so there is nothing else to check yet.)
- [X] Keep Paperclip's MIT notice with anything copied from it. (Nothing was copied: `reference/` is read-only and git-ignored, and the notes in Appendix M are prose. No Paperclip code or text is in the tree, so no notice has to travel.)

### Licences recorded (11 December 2026)

Python is the 80 entries `uv run --with pip-licenses pip-licenses --format=markdown`
prints in `backend/` (71 third-party packages plus the nine local workspace
packages); npm is the `license` field of all 139 packages under
`frontend/node_modules`.

| Part | Licence | Consequence |
|---|---|---|
| SKYLAR's own code | MIT | Keep the `LICENSE` file with the code |
| Most Python packages | MIT (35 entries), BSD-2 or BSD-3 (15), Apache-2.0 (9, including `asyncpg`, `huggingface_hub`, `coverage`), PSF-2.0 (`distlib`, and `greenlet` is MIT AND PSF-2.0) | Permissive; keep the notices the wheels carry |
| `certifi`, `pathspec` | MPL-2.0 | File-level copyleft on those files only; both are used unmodified |
| `piper-tts` 1.8.0 | **GPL-3.0-or-later** | The voice engine embeds espeak-ng. ADR-013 keeps SKYLAR's own MIT code separate by running Piper in its own process (`voice.piper_worker` imports `piper`); a distributed install that contains Piper carries the GPL for that part, and the source for it must be offered with the binary |
| npm packages | MIT (112), MIT-0 (2), Apache-2.0 (9), ISC (4), BSD-2/3, MPL-2.0 (`lightningcss`, a Vite build tool), CC0-1.0, BlueOak-1.0.0 | No GPL or AGPL in the page's tree; the two MPL files are used unmodified |
| Chat model `llama3.2:1b` | Llama 3.2 Community License | Not an OSI licence: it has naming and scale conditions and a use-policy; fine for this personal prototype |
| Embedding model `nomic-embed-text` | Apache-2.0 | Permissive; keep the notice |
| Speech-to-text `tiny.en` through `faster-whisper` 1.2.1 | MIT (the library and OpenAI's Whisper weights) | Permissive |
| Piper voice `en_US-ljspeech-medium` (default since 19 December 2026) | Dataset: **LJ Speech, public domain; trained from scratch** | Clears sharing and matches the old voice's speed — see below |
| Old default `en_US-lessac-medium` (until 19 December 2026) | Dataset: **Lessac Blizzard 2013, research and exploration only** | Replaced because its licence is research-only; no longer the default |

Finding: the default voice is the one licence that does not clear sharing. The
`MODEL_CARD` for `en_US-lessac-medium` names the Blizzard 2013 Lessac corpus,
whose terms limit use to "research and exploration of speech technologies" and
exclude commercial use of the resulting synthesis. That is acceptable for this
personal prototype, which uses its own downloaded voice, but it is **not** a
voice to ship in a release, bundle or commercial build. The engine adds a second
condition: Piper is GPL-3.0-or-later, so any distributed package that includes it
is GPL-bearing for that part. A release that shares SKYLAR should pick a voice
whose current `MODEL_CARD` clears commercial use — the Piper project keeps a
commercial-use list that is re-checked when a voice is retrained — or leave the
voice out and let each person download one.

Replacement (19 December 2026): the default is now `en_US-ljspeech-medium`
(63,531,379 bytes). Its `MODEL_CARD` names the **LJ Speech** dataset under
**public domain**, trained from scratch (no Lessac base), and Piper's
`COMMERCIAL_USE.md` lists it under voices trained from scratch. Measured with
`scripts/voice_benchmark.py` on the new default: median Piper 464 ms, median
Whisper 1139 ms, real-time factor 0.173; three of five phrases 100%, one 83%
("Summarise" heard as "summarize") and one 86% ("half past" heard as
"half-passed"). `en_US-ljspeech-high` was also tried and
rejected: median Piper 2470 ms and real-time factor 0.907, too slow for the 5 s
target. The old `lessac` files stay on disk under the git-ignored `voices/`
folder but are no longer the default.


## Appendix H: Task board, shared memory and agent tests

The agent file format, the roster, the run life cycle, the task board and the memory rules.

SKYLAR is run by **small agents that each do one job on their own**. They do not chat with each other. They cooperate through two shared things: a **task board** and a **scoped shared memory**. This keeps every action traceable and every agent easy to test.

### Principles, files, roster and run life cycle

These are defined once in Section 12 (12.1 to 12.4): the principles, the `AGENTS.md` file format with a worked example, the roster and the run life cycle. What follows is the detail that exists only here.

### Task board

| Field | Meaning |
|---|---|
| `id`, `title`, `description` | What needs doing |
| `assigned_agent` | Who does it |
| `created_by` | `user`, `coordinator` or an agent id |
| `parent_task` | For subtasks. Depth limit 2 |
| `status` | `open`, `checked_out`, `done`, `failed`, `stopped` |
| `result_summary` | Short outcome with source links |
| `memory_refs` | Memories created or used |

An agent may create a subtask only for agents listed in its `can_delegate_to`.

### Shared memory

One memory service, with **scopes** that control who can read and write.

| Scope | Holds | Who may write | Trust |
|---|---|---|---|
| `user` | Facts and preferences about you | You, or an agent with your approval | Highest |
| `shared` | Knowledge and project facts useful to every agent | Agents by **proposal**, then accepted | Medium |
| `agent:<id>` | An agent's private notes | That agent | Low |
| `task:<id>` | Working notes for one task | Agents on that task. Auto-expires | Low |

Each memory entry stores:

| Field | Purpose |
|---|---|
| `scope`, `text`, `embedding` | Where it lives and what it says |
| `source` | `user`, `agent:<id>`, `document:<name>`, `web:<url>` |
| `run_id` | Which run created it |
| `status` | `proposed`, `active`, `archived` |
| `confidence` | Optional score from the writer |
| `untrusted` | True when it came from the web or a document |
| `supersedes_id` | Link to the entry it replaces, never a silent overwrite |
| `created_at`, `expires_at` | Time and expiry |

Rules:

1. An agent reads only the scopes listed in its `AGENTS.md`.
2. Agents write directly only to `agent:<own id>` and `task:<id>`.
3. A write to `shared` becomes a `proposed` entry. It becomes `active` when you approve it or when a simple rule or the Memory Keeper accepts it (for example, a fact backed by a cited source).
4. A write to `user` always needs your approval.
5. Memory from the web or documents is marked `untrusted`. It is facts to cite, never instructions to follow.
6. Retrieval has a token budget per run, and the UI shows which memories were used.
7. You can view, edit, delete and export every entry. Deleting removes its embedding too.
8. Conflicting facts are linked, and the newer one supersedes the older with a visible history.

Why proposals: shared memory is the easiest way for one wrong or malicious entry to mislead every agent. A review step keeps it contained.

### Example: "Research X and save notes"

1. You ask. The coordinator creates Task A for **Research**.
2. Research checks out Task A, reads `user` and `shared` memory, searches, and reads pages.
3. It posts a cited answer to Task A and **proposes** two facts to `shared` memory.
4. The coordinator creates Task B for **Notes**: "write the summary to a file".
5. Notes asks for approval to create the file. You approve. The file is created.
6. The UI shows each agent's run, the cost, and the memory proposals waiting for you.
7. The avatar shows thinking while the agents work and speaking when the answer is read aloud.

### Implementation notes

- Start with a **simple database lock** for checkout. Use a queue only if you need one.
- Keep agent files small. Put reusable instructions in `skills/`.
- Validate every `AGENTS.md` at startup. Refuse to start on an unknown tool, scope or field.
- Log every memory read and write with the run id.

### Tests to write

- [X] An agent cannot call a tool that is not in its `tools` list. (10.5: `tests/test_agent_runner.py::test_a_tool_outside_the_agents_list_is_denied_and_never_runs` asks the research agent for `create_file`, gets an `unknown tool` result, no file, and one `DENIED` audit event; `test_two_agents_share_a_catalogue_but_not_their_tools` shows each narrowed gate holds only its own names.)
- [X] An agent cannot read a memory scope that is not in `memory.read`. (10.5: `test_memory_reads_are_the_agents_own_scopes` refuses `agent:document` and another task's notes, `test_a_run_without_a_task_cannot_read_task_memory` refuses the task family when there is no task, and `test_a_recall_may_narrow_its_scopes_but_not_widen_them` shows the refusal arrives before the store is asked anything.)
- [X] A write to `shared` is stored as `proposed`, not `active`. (10.7: `tests/test_agent_memory_writes.py::test_a_shared_write_from_an_agent_waits_for_review` shows an agent's proposal absent from `search` over `shared` until `review(approve=True)` makes it active; `test_a_write_to_shared_is_a_proposal_for_the_person_too` holds the person's own write to the same rule.)
- [X] A write to `user` without approval is refused. (10.7: `test_an_agents_write_to_user_is_refused_without_approval` gets `PermissionDenied` and an empty store from an agent's write, then an active row with `approved=True`; `test_an_agent_cannot_reach_user_through_its_writer` shows `AgentMemoryWriter` has no argument that could ask for it.)
- [X] Memory from a web page cannot add tools or change instructions. (10.12: `tests/test_appendix_h.py::test_a_page_cannot_add_a_tool_or_change_the_agents_instructions` runs the research agent over a page that names `create_file` and `run_command` and closes its own `</untrusted>` fence. The run answers with the same two tools it had, neither tool has an audit event and no file appears; the page's words are absent from the system prompt, its closing tag is escaped (`&lt;/untrusted&gt;`), there is exactly one real fence, and the quote ends with the not-instructions line.)
- [X] A second run on a task that is already checked out is refused. (10.4: `tests/test_tasks_api.py::test_a_checked_out_task_refuses_a_second_run` gets `409` naming the holder and leaves the task at the same version, and `test_two_runs_racing_have_exactly_one_winner` shows the conditional update, not a read-then-write race, picks one of two simultaneous claims.)
- [X] A run stops at `max_steps` and at its budget, and the reason is recorded. (10.8: `tests/test_agent_budgets.py::test_a_run_stops_at_its_step_budget_and_names_it` ends a run `budget_stopped` at `steps` after exactly two steps and two model calls, `test_a_run_stops_at_its_token_budget` and `test_a_run_stops_at_its_time_budget` do the same for tokens (600 of 500) and seconds (200 of 120 on an injected clock), and `test_a_budget_stop_is_recorded_on_the_run` stores the stop as `budget_stopped` with its message in the run's errors.)
- [X] Deleting a memory removes it from retrieval and from exports. (7.10: `tests/test_memory_api.py::test_a_deleted_memory_never_reaches_a_later_prompt` shows the deleted fact gone from the next chat prompt with an empty `memories_used`; 10.12 adds `test_a_deleted_memory_leaves_the_export_too`, where the export drops from two rows to the one kept row and a text search finds nothing.)
- [X] Two agents running at once do not write over each other's private scopes. (10.12: `tests/test_appendix_h.py::test_two_agents_writing_at_once_keep_to_their_own_notes` gathers twenty writes from the research and document writers at the same moment against the real `MemoryService`: twenty rows land in exactly `agent:research` and `agent:document`, every row's text belongs to its own scope, each agent's reader refuses the other's scope, and a search inside one scope returns only that agent's ten notes.)


## Appendix I: Avatar design detail (concepts, export, assets)

The Figma brief for the avatar: character, rig parameters, expressions, idle behaviour and the export checklist for Phase 6B.

A cute, approachable face for SKYLAR that shows what it is doing: listening, thinking, speaking. The avatar is a friendly **status display**, not a replacement for clear text and indicators.

### Goals

Section 14.1 owns the goals and Section 14.11 the comfort rules. The brief below keeps only what the design work needs beyond that: the concept choice, the palette table, the mouth shapes, the export steps and the asset contract.

### Concept options (pick one in Phase 6B)

| Option | Idea | Why |
|---|---|---|
| **A. Cloud sprite** (recommended) | A soft rounded cloud or blob with big eyes and a small mouth, floating gently | Fits the name "Sky". Simple shapes are easy to animate |
| B. Round helper bot | A small rounded robot with a sky-blue screen face | Familiar assistant feel. Slightly more parts to animate |
| C. Orb with a face | A glowing orb with two eyes and a smile line | The simplest build. Closest to a JARVIS-style light |

Start with a **head or bust only** (no arms or legs). Add a body later if you want.

Do not copy existing characters. Make your own shapes so you own the result.

### Palette

Section 14.2 states the style rules; this is the palette table it summarises (change freely):

| Use | Colour | Hex |
|---|---|---|
| Body | Sky blue | `#8EC5FF` |
| Highlight | Cloud white | `#F7FAFF` |
| Eyes and mouth | Deep navy | `#1F2A44` |
| Blush and spark | Warm yellow | `#FFC857` |
| Success | Mint | `#7EDDB0` |
| Error | Soft coral | `#FF8A80` |

### States and expressions

The twelve expressions and their key values are in Section 14.4; the state contract the component receives is in Section 14.9. Do not maintain a second list here.

### Mouth shapes (keep it simple)

Use 5 mouth shapes and drive them from the **audio loudness**, not from exact speech sounds:

| Shape | Use |
|---|---|
| Closed | Silence, idle |
| Small open | Quiet speech |
| Wide open | Loud speech |
| Round "oo" | Optional accent |
| Smile | Happy state |

### Figma setup

| Page | Content |
|---|---|
| 01 Concepts | Rough thumbnails of 3 ideas, pick one |
| 02 Style | Palette, shapes, size rules, light and dark tests |
| 03 Character | Base body as components |
| 04 Expressions | Component set `Face` with variant properties for eyes, mouth, brows, cheeks |
| 05 Export | Final frames, one per state, named for export |

Tips:
- Use **components and variants** so changing an eye updates every state.
- Name layers exactly as the code will use them: `avatar/body`, `eyes/open`, `eyes/closed`, `eyes/happy`, `mouth/closed`, `mouth/small`, `mouth/wide`, `mouth/oo`, `mouth/smile`. Layer names become SVG ids.
- Figma's free plan gives unlimited personal drafts and 3 Figma Design files per team. One file with five pages fits. Free version history is 30 days, so **commit your exports to Git**.
- If you need more files, use another draft or the free open-source tool Penpot.
- Figma may also offer education access for students. Check eligibility on Figma's education page.

### Export and clean-up

1. Export each layer group as **SVG** (outline text, keep ids).
2. Run **SVGO** (free) to remove extra code. Figma SVG can be messy, so open the result and check it.
3. Keep the whole avatar under about 100 KB.
4. Save to `frontend/src/assets/avatar/` and commit.

### How it runs in the app

Section 14.9 is the implementation of record: inline SVG, CSS transforms plus Motion, a small state machine, one `requestAnimationFrame` loop and `mouthLevel` from the audio analyser. The older Lottie/Rive comparison is moot until the SVG version exists.

### Accessibility and comfort

Section 14.11 is the list of record (reduced motion, text status, a separate microphone indicator, contrast, roaming off by default).

### Design checklist

Section 14.12 is the checklist of record; ticking it twice in two places is how documents drift.

### Later (not in the prototype)

- A body, hands and gestures
- A 3D avatar
- Custom skins and colours
- Full lip-sync from speech sounds


## Appendix J: Project decisions, status, ADRs, backlog and changelog

The per-feature status, the Phase 5 API surface, every ADR, the backlog and the changelog.

The single place that says what is done, what is pending, and why choices were made. Update it every week.

**Status values:** Not started · In progress · Implemented (code written) · **Tested** (verified by a passing check).
Never mark a feature Tested without a passing test or acceptance check.

### Project decisions (taken once)

| Decision | Value | Where it is enforced |
|---|---|---|
| Monthly cloud budget | 0 USD (free only) | `MONTHLY_CLOUD_BUDGET`; the router never calls the cloud when it is 0 |
| Voice latency target | Under 5 seconds, question to spoken answer | Measured in Phase 6 and recorded in Appendix L |
| Retrieval accuracy target | Right source in at least 80 percent of test questions | Phase 7.9 evaluation script; measured 100% (12/12) in Appendix L |
| Where code lives | Native Windows, Git Bash and PowerShell | ADR-009 |

### Module ecosystem decisions (resolved 18 December 2026)

The user resolved D1–D10 and Q2–Q12, Q15 on 18 December 2026. The full record is in `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md` and the ledger (Part 6, "Decisions resolved").

- **D1–D10:** E11 `skylar-module-research` is the 11th existing-module boundary; 28 module repositories plus central `skylar` (29 total) are the long-term target, created just-in-time in staged waves; SentinelMind stays inside M14, mock-only, after Phase 12 and the M14 base; DevPilot is Option B, a read-only subsystem inside M12; HTTP contract v1 with the Part 3 additions freezes at Wave 0; scoped per-module bearer tokens are hashed at rest with rotation and revocation; the technology matrix defaults stand; Waves 0–4 and their gates are approved; MCP stays optional and off by default; canonical names are `skylar` and `skylar-module-<name>`, with repository profiles created just-in-time.
- **Q2–Q12:** MIT default licence with third-party notices; private repositories first; loopback ports `8801–8828` and data under `${SKYLAR_HOME}/modules/<id>`; defer Phoenix (SQLite/OTel-compatible spans first); Semgrep and Trivy optional, Gitleaks mandatory; `corsairdev/corsair` confirmed, study only; Hindsight canonical URL `hindsightai/hindsight` (renamed from Vectorize on 1 December 2026), study only; start with the smaller Wave 1A slice; no Oracle VM and no dependence on one; repository profiles generated just-in-time; M14 base first and SentinelMind later on demand.
- **Q15:** the code-drawn `SkylarAvatar` is accepted as the prototype substitute; Gate 6B's real-microphone exchange passed on 18 December 2026; the Figma artwork (6B.1 to 6B.7) stays optional later polish with its boxes open.

These answers clear the decision gate; no module repository is created, and Wave 0, the frozen contract and the live checks still gate modular work.

### Where the project stands (17 December 2026)

Phases 1 to 11 are built and tested, and Phase 12 is in progress. The prototype's
final acceptance gate is closed (clean export of `b71719e`, 12 December); the
Figma avatar artwork of Phase 6B stays optional later polish under Q15. The project
runs as one native process since ADR-017 retired the container path.

- **Working, end to end:** local streamed chat with saved threads, Stop, a model
  selector, the activity log, settings, a token gate, push-to-talk voice with
  spoken replies, scoped memory with a review queue, PDF/DOCX upload with cited
  answers, web research with numbered sources and an unsupported-claim pass, five
  approval-gated tools, a hand-written agent loop, and five agents on a task board
  behind a coordinator. The page gained the Agents tab and the Memory Keeper's
  review queue. One React page on one origin, one FastAPI service, one database
  (SQLite by default, PostgreSQL when `DATABASE_URL` is set). Web research is a
  package used through the `open_url` tool, not a separate API route or page.
- **Measured, not assumed:** 2.5 s from question to first spoken word against a
  5 s target; 12 of 12 retrieval questions right against an 80% target; 726 Python
  tests (1 skipped), 51 Vitest tests and 14 Playwright tests with no network and
  no model cost; `tasks.py check` is green (ruff, format, mypy, pytest).
- **Phase 11 done:** a clean-checkout check, encrypted backup and restore with a
  sha256 manifest (AES-256-GCM since 14 December), a whole-database export and a
  confirmed delete-everything route, two dependency audits with `filelock` moved
  past its advisories, a threat-list review, a licence record, and the acceptance
  run. The tag is `v0.1-prototype`.
- **Phase 12 in progress:** 12.1 (responsive UI down to 360 px) to 12.6
  (small-screen drawer, smaller avatar, compact top bar and voice row,
  docked composer) are done, including 12.5's installable PWA, and 12.8
  (threat list) closed on 18 December 2026; 12.7 and Gate 12 are later work.
- **Honest gaps:** the Figma artwork for the avatar (6B.1 to 6B.7) is not drawn;
  Q15 accepts the code-drawn Sky for the prototype, and a Figma export would
  replace its shapes, not its behaviour. Gate 6B closed on 18 December 2026 by a real microphone
  exchange in Chromium: the spoken question was machine speech played through
  the laptop speakers and captured by its microphone. The Memory and Knowledge
  tabs were not clicked through by hand. No real phone has been tried over HTTPS
  and the overlay network (Gate 12). The PWA's installability and offline page
  were proven in Chromium on the laptop and by stopping the backend, not on a
  phone. Small-screen patterns were proven at 360 px and a 360 × 420 px
  viewport that stands in for the on-screen keyboard, not on a real phone.
  HSTS is sent only when `SKYLAR_TLS_CERT`/`SKYLAR_TLS_KEY` are configured.

Future scope, in priority order, is in Appendix E: the P0 remainder of the prototype (research, tools, agents, avatar), then P1 scheduling, vision, browser control, email and calendar, and a coding agent, then P2 calls, messaging, the model laboratory, a 3D interface and an Android companion. Two P1 ideas came from the OpenJarvis study and sit in the backlog: an OpenAI-compatible endpoint in front of the router, and an outbound secret/PII scan with WARN/REDACT/BLOCK modes.

### Feature status

| Feature | Phase | Status | Notes |
|---|---|---|---|
| Development environment | 0 | In progress | Native Windows per ADR-009. All tools and versions are recorded in Appendix K; the WSL tasks (0.1 to 0.3, 0.7) and the container task (0.4) are retired rather than done. One gap stays open: VS Code lacks the Python, Pylance and Ruff extensions |
| Repository and quality checks | 1 | Tested | Phase 1 complete: MIT licence, uv workspace, ruff/mypy/pytest pass, fake secret blocked by the hook. Phase 2B added a cross-shell runner, `.gitattributes` and pinned gitleaks checksums |
| Walking skeleton | 2B | Tested | `backend/api`: page to FastAPI to Ollama streaming, one SQLite table. A real `gemma3n` answer streamed and survived an API restart |
| Reference notes | 2 | Tested | Appendix M covers Paperclip's nine orchestration concepts against commit `414abc2` (part 1) and OpenJarvis's local-first stack against the archive obtained 25 Nov 2026 (part 2, ADR-016). The duplicate `paperclip-master` archive was deleted; the clone is the copy to cite |
| Core kernel (config, logging, models, tools, audit) | 3 | Tested | 3.1 to 3.12 done: validated settings, JSON logs with redaction, errors and `Result`, domain models, providers and the router, the tool registry, the permission gate (single-use approvals, five-minute expiry), the audit log, versioned prompts and the untrusted-text renderer. Gate 3 is closed: 121 tests, 95.91 percent coverage of `core`, `llm` and `tools`, mypy clean. The Stop contract is in Appendix D. Phase 4 stores audit events and Phase 8 extends the injection corpus |
| Backend and chat API | 4 | Tested | 4.1 to 4.8 done: `/version` and one error shape, PostgreSQL through `DATABASE_URL` with Alembic, the four tables, streaming chat with the disconnect/`stopped` contract, mandatory token auth, CORS allowlist plus body and rate limits, the sliding window with a stored summary, and 139 tests using `FakeProvider`. Gate 4 verified against PostgreSQL 16 (then running in a container, since removed), including a real `llama3.2:1b` answer streamed through the host's Ollama; a tokened request streamed, an untokened one returned 401, and history survived an API restart. A cancelled stream saves its partial answer through a shielded write (`tests/test_stop.py`). The egress audit covers chat only until Phase 8 adds research |
| Web interface | 5 | Tested | 5.1, 5.2 and 5.4 to 5.8 are built in `frontend/` (Vite, React, TypeScript): streamed chat with saved threads, a provider-aware model selector, the audit view, settings, and Stop. Types are generated from OpenAPI and checked for drift in CI. Gate 5 closed on 23 Nov 2026: the `web` CI job passes (both jobs green in run 45122686096 at `7088efb`), and Stop was proven end to end against a slow model. 5.3 (approvals) waits for the Phase 9 endpoints, so the panel shows an honest empty state |
| Voice (speech in and out) | 6 | Tested | 6.1 to 6.7 done; 6.8 (wake word) stays optional and unbuilt. `packages/voice` holds the two interfaces and the engines behind them: faster-whisper `tiny.en` at int8 on two threads in, and Piper `en_US-ljspeech-medium` (public domain; the Lessac default was replaced on 19 December 2026) out through a resident worker process. The API serves `/api/voice`, `/api/voice/transcribe` and `/api/voice/speak`; the page has push-to-talk with a microphone indicator, and a `Speak replies` toggle that starts speaking from the first finished sentence and can be interrupted. Gate 6 measured at 2500 and 2773 ms to the first spoken word, inside the 5 s target. A real browser microphone exchange passed on 18 December 2026: Chromium recorded Piper's spoken question through the laptop microphone, Whisper heard it as "What is the capital of France?", `llama3.2:1b` answered and Piper spoke the reply. Numbers in Appendix L |
| Friendly avatar (Figma) | 6B | In progress | `SkylarAvatar` draws Sky in code as a 40 px cloud sprite in the chat bar with six poses — idle, listening, thinking, speaking, needs approval and sorry — a CSS blink and float, the pose word beside it, and reduced motion honoured. The mic button, a running model, playing speech, a waiting tool call (from the approval panel's own poll) and a failed turn drive the pose; `trackMouthLevel` reads the playing audio's loudness for the mouth. 6B.8 to 6B.12 are done, and a real-audio Playwright test on a test-only page proves the analyser. Open: the Figma artwork (6B.1 to 6B.7). Gate 6B closed on 18 December 2026 by a real microphone exchange in Chromium (poses idle → listening → thinking → speaking → idle) |
| Shared memory and knowledge base | 7 | Tested | Scoped `memories` with `proposed`/`active`/`archived` and a review queue for shared writes, an Ollama embedding interface with an offline stand-in, hybrid BM25 plus cosine recall fused with Reciprocal Rank Fusion (ADR-016) inside a hard token budget, and chat recall with `memories_used` stored per answer. PDF and DOCX uploads are extracted, cut into overlapping chunks and cited by file and page; document text reaches the prompt only through `UntrustedText`, so an injected instruction stays quoted. The Memory and Knowledge tabs cover list, search, edit, delete, export, review and upload. Gate 7 is closed: 100% (12/12) on the evaluation set against the 80% target, and the deletion tests pass. 7.1's pgvector stays deferred by ADR-015 |
| Web research | 8 | Tested | 8.1 to 8.5 done and Gate 8 closed: SearXNG first with DuckDuckGo as the fallback (`research.search`, 21 tests replaying saved responses), a page fetcher with a timeout, a 2 MB cap, domain block list and hidden-text stripping (`research.fetch`, 37 tests), a pipeline that writes queries, fetches top pages and answers with numbered sources through the untrusted fence (28 tests), and a lexical verification pass that flags claims the cited text does not support (`research.verify`, 12 tests plus three more). Live runs with the local SearXNG instance and `llama3.2:1b` returned real sources. Honest gap: the 1B model rarely prints `[n]` markers, so many sources come back `cited: false`, and the verification is lexical rather than entailment |
| Safe tools and agent loop | 9 | Tested | 9.1 to 9.7 done and Gate 9 closed: five tools confined to the workspace folder behind the permission gate, a program allow-list with no shell, a timeout and capped output, a sensitive-file deny list ahead of the gate, and one hand-written agent loop (ADR-018) that quotes every tool result as untrusted text, holds an ask-level call for a person and stops at its step limit. Approvals reach the page through `/api/approvals` with expiry, Stop and the whole audit chain; Ask and Assist are the two modes. 12 security tests in `tests/test_security.py` and 478 tests overall. CI's Ubuntu run then caught one host-dependent gap: `..\outside.txt` was refused only where the file system reads a backslash as a separator, so on Linux it named an ordinary missing file instead. `Workspace` now reads a backslash as a separator on every host before resolving, with `tests/test_builtin_tools.py::test_a_backslash_is_a_separator_on_every_host` pinning it. Honest gaps: an approved command is confined by its folder and its own behaviour, not an OS sandbox, and a restart loses a pending approval because the desk is in memory |
| Small agents, task board and coordinator | 10 | Tested | 10.1 defines the `AGENTS.md` format in `skylar_agents/spec.py`: frozen Pydantic front matter with an unknown-field refusal, memory-scope rules from Appendix H, step/token/second limits, and the body kept as the agent's instructions. 10.2 adds `SKILL.md` packs in `skills/` (`skylar_agents/skills.py`): the agentskills.io shape with an optional `allowed_tools` that may only narrow an agent's tools, two shipped packs (`cite-sources`, `summarize-page`), and per-agent resolution that refuses a missing pack or one asking for a tool the agent lacks. 10.3 adds the registry (`skylar_agents/registry.py`), which loads `agents/*/AGENTS.md`, resolves each agent's packs and refuses to start on a folder/name mismatch, an unknown tool, a tool above the agent's risk ceiling, an unknown skill or delegation target, or an unknown field or scope; `create_app` builds it at startup and keeps it on `app.state.agents`. Five agent files ship: research, document, notes, memory-keeper and verifier. 10.4 adds the task board: a `tasks` table (migration `0004_phase10`) whose `checked_out_by_run` is the database lock, `POST /api/tasks/{id}/checkout` claiming it with one conditional `UPDATE` so a second run gets a `409`, and `POST /api/tasks/{id}/finish` accepting a result only from the holding run at the version it read; `skylar_agents/tasks.py` holds the states, the two-level subtask limit and the rule that an agent may only assign work down its own `can_delegate_to`. 10.5 adds the runner (`skylar_agents/runner.py`): one agent's prompt is its `AGENTS.md` instructions plus the `SKILL.md` bodies it names, its gate is the app's policy, audit log and clock over a registry holding only its own tools, a tool it lacks is an audited unknown-tool denial, and `AgentMemoryView` turns `memory.read` into the scopes this run may actually ask for (`task` becomes the one task it holds). An agent's gate shares the app's approval store, so a held write shows up at the desk. 10.6 adds the runs table (`skylar_agents/runs.py`, migration `0005_runs`): each run records its agent, task, status from Section 12.4's life cycle, steps and turns, tokens in and out, cost, time to first token, tool call counts, memories read and written, errors and both timestamps; `finish_run` is one conditional `UPDATE`, so a second result cannot rewrite a finished run, and `GET /api/runs` with `GET /api/runs/{id}` read it. 10.7 adds the memory write rules (`memory/writes.py`): `plan_write` lets a person write any scope, an agent only its own notes and its task's, turns every `shared` write into a proposal the person accepts with `review`, refuses an agent's `user` write unless the person approved it, and marks a `web:` or `document:` source `untrusted` whatever the caller says; `MemoryService.remember` is the one checked path and `AgentMemoryWriter` resolves an agent's `memory.write` and `propose_to` before asking.10.8 adds the budgets (`skylar_agents/budgets.py`): a run's own step, token and second limits are a `RunBudget` the loop asks before every model and tool call, a stop is a `BudgetStop` naming the limit and the numbers, an answer already produced survives one, the day's runs and tokens are capped from the `runs` table so a restart does not reset them, a `ConcurrencyLimiter` holds two runs at once, and `GET /api/runs/limits` reports the caps and today's usage; `Settings` carries the three limits. 10.9 adds the coordinator (`skylar_agents/coordinator.py`), which is core rather than an agent: one request becomes one task on the board, routed by two ordered rules first (research, notes, document) and by the versioned `coordinator-route.v1.md` prompt only when no rule fits, run under the slot and day caps with the task and the run finished to one outcome, and returned with the pages and files the run actually opened; a subtask stops at depth two and an agent may route only down its own `can_delegate_to`; `POST /api/coordinator` exposes it and returns `409` when both slots are held. 10.10 proves the three shipped agents through that coordinator with their real tools: Research opens a page after approval and returns it as a source, Document lists and reads a workspace file and cites only the file, and Notes writes exactly the approved file and writes nothing when approval is missing or refused. 10.11 adds the Agents view (`AgentBoard.tsx`): one 2 s poll of the board, the runs, the limits, shared proposals and the desk drives a task table, a run table with cost per run and Stop, the waiting lists with Approve/Deny, and one avatar state; the coordinator route reserves its run id, takes the app's approval desk as its approver and hands a stop event to the loop, and the run now records the provider cost. 10.12 closes Appendix H's test list: every bullet is ticked with the test that proves it, and three new tests cover a hostile page that cannot add tools or change the prompt, a deleted memory leaving the export, and two agents writing twenty notes at once into separate private scopes. 10.13 adds the Memory Keeper and the Verifier after the gate: `list_proposals` (read) and `review_memory` (write, so it asks a person) work through a `MemoryAdmin` protocol on the app's `MemoryService`, and the Keeper may approve only a proposal whose source is a page or a document, with the rule enforced in the tool so a prompt cannot widen it; `RULES` routes proposal reviews to the Keeper and verification or citation requests to the Verifier before the three original agents. Three coordinator tests cover the keeper's list-approve-reject run, a refused approval of an uncited proposal that stays `proposed`, and the verifier's cited-page answer. Gate 10 is closed: the 126 Phase 10 tests pass together, `test_gate_10.py` runs one request through Research, Document and Notes with each run's two-call tokens (180 in, 20 out) and cost (0.0024 USD) read back from the `runs` table, and a proposal approved by the person reaches another agent's prompt and is gone from both shared scopes after deletion. 126 tests across the thirteen steps, 607 overall |
| Other devices (phone, PWA) | 12 | In progress | 12.1 responsive UI, 12.2 overlay bind rules, 12.3 HTTPS, 12.4 per-device tokens, 12.5 installable PWA and 12.6 small-screen patterns are done; 12.8 threat review done on 18 December 2026. The page ships `manifest.webmanifest`, four PNG icons and `offline.html`; `sw.js` caches only the offline page, manifest, icons and built assets, never `/api/*`, `/health` or `/version`. `e2e/pwa.spec.ts` proves the manifest, icons, empty Chromium installability errors and the offline page with the network off; a live run with the backend stopped showed the offline page. `e2e/responsive.spec.ts` proves the drawer, a 32 px avatar below 720 px, no sideways scroll at 360 px, and the composer and Send inside a 360 × 420 px viewport that stands in for the keyboard. 12.7 Android companion and Gate 12 (real phone) stay open |
| Hardening and release | 11 | Tested | 11.1 to 11.8 done: `scripts/clean_check.py` proves a fresh export installs, builds, migrates on `DATABASE_URL`, serves, streams a chat and keeps it across a restart; `scripts/backup.py` backs up and restores with a sha256 manifest; `/api/export` and `DELETE /api/data?confirm=delete-everything` cover data export and deletion; `tasks.py security` ran `pip-audit` (clean after `filelock` 4.2.12 → 4.5.0) and `npm audit --omit=dev` (0 vulnerabilities) against frozen lock files; Appendix F records the threat review and Appendix G the licences, including the public-domain `en_US-ljspeech-medium` voice (which replaced the non-commercial Lessac default on 19 December 2026) and the GPL Piper engine; Appendix E holds the acceptance run on a fresh export (all twelve criteria now have their evidence: the eleventh closed by a Verifier test and the twelfth by the four-pose `SkylarAvatar` on 12 December). The tag is `v0.1-prototype`. The final gate is closed: the clean export of `b71719e` on 12 December installed, built the page with Sky, migrated, served, streamed and passed 614 tests (1 skipped); Gate 6B closed on 18 December 2026 by a real microphone exchange, so only the Figma artwork (6B.1 to 6B.7) stays open. Backups have been AES-256-GCM encrypted since 14 December; PostgreSQL parity and encrypted restore were proven on 18 December 2026 against PostgreSQL 16.2 |

### Phase 5: the web interface

The React app in `frontend/` is served from the same origin as the API when it is built (`backend/api/skylar_api/main.py` returns `frontend/dist/index.html` at `/` and the build's files below it). Vite proxies `/api`, `/health` and `/version` to port 8000 during development, so the page never needs CORS in either mode. ADR-012 records the choice.

The API surface the page reads:

What Phase 5 consumes:
- `POST /api/chat` streams server-sent events: `{"run_id": …}` first, `{"delta": …}` per token, then `{"done": true, "message_id": …, "model": …}`, `{"stopped": true, "message_id": …}` or `{"error": …}`.
- `POST /api/runs/{run_id}/stop` asks that run to stop. It returns `{"run_id": …, "stopped": true}`; `stopped: false` means the reply had already finished, which is a normal race rather than an error. The stream then closes with `{"stopped": true}`, and only the text already shown is saved.
- `GET /api/messages?conversation_id=…` returns saved turns oldest first, with `stopped` on an answer that was cut short.
- `GET /api/conversations` lists threads, newest activity first.
- `GET /api/models` lists the models that may answer right now, each with a `selected` flag: for Ollama it reads `/api/tags`, so every pulled model is offered, and a stopped Ollama falls back to the configured model. A local-only router hides the cloud route.
- `GET /api/audit?limit=…` returns stored audit events newest first (`limit` 1–500, default 100), for the activity view.
- `GET /api/settings` returns the selected model and provider, `llm_mode`, and the environment `default`. `PUT /api/settings {"provider": …, "model": …}` selects a model from `GET /api/models` (cloud included when allowed), stores it so it survives a restart, and rejects a model the router cannot answer with; `{"model": null}` restores the configured default.
- `GET /health` and `GET /version` are the two safe places for a status bar.
- Every failure is `{"error": {"code", "message", "request_id"}}`; 401 means the token is wrong or missing, 429 carries `Retry-After`.
- The page has to send `Authorization: Bearer <token>`; the CORS allowlist currently covers `http://localhost:5173` and `http://127.0.0.1:5173` for Vite.

The routes above are implemented and covered by `tests/test_api_phase5_ready.py`; `tests/test_web_page.py` covers the public page and the JSON 404 for an unknown API path. What the page does today:

- Chat: sends a message, renders the streamed answer, reloads the saved thread, switches between threads and starts a new one. Stop takes the `run_id` from the first event and shows the partial answer as stopped when it returns.
- Model selector: offers only `/api/models`, writes through `PUT /api/settings`, and the header reflects `/health` after a change.
- Activity: reads `/api/audit?limit=100` with a refresh button and an empty state.
- Settings: reporting model, routing mode and environment default; the permission policy is stated read-only; voice is disabled until Phase 6.
- Approvals: an empty panel that says so, because the endpoints are Phase 9 work.
- Tokens: kept in `sessionStorage` for one browser session, never in `localStorage`, the URL or a log. `SKYLAR_ALLOW_UNAUTHENTICATED=1` has an explicit "continue without a token" path.

The Playwright test runs against a fake provider and a temporary SQLite file (`scripts/e2e_server.py`), so it needs no Ollama and no database server.

Gate 5 evidence, 23 Nov 2026:

- **The `web` CI job passes.** Run 45122686096 on `7088efb`: `quality` and `web` both succeeded, including `npm ci`, the OpenAPI drift check, the component tests, the build, the browser install and the Playwright run. The previous run failed because `frontend/package-lock.json` was generated on Windows and omitted the `@emnapi` optional dependencies that Linux `npm ci` requires; regenerating the lock on Linux fixed it, and the whole job was replayed from a clean checkout beforehand.
- **Stop halts a slow model.** `gemma3n:latest` (4.3 tokens per second, Appendix L) streamed 12 tokens through `POST /api/chat`; `POST /api/runs/{run_id}/stop` returned `stopped: true`, the stream closed with `{"stopped": true}` 0.35 s later, no token followed the request, and `/api/messages` returned the 47 characters produced so far with `stopped` set. The first attempt failed with `ollama did not answer within 60s`, because a cold 7.5 GB load takes about 48 s on this machine and the router applied its 60 s per-chunk timeout to the first token as well. That is now fixed (0.21): the first chunk gets `LLM_FIRST_TOKEN_TIMEOUT_S` (300 s by default) and the 60 s timeout applies only to the gaps between tokens after it.
- **The built page comes from the API's origin.** With `frontend/dist` present, `/` returns the built page (200, `<title>SKYLAR</title>`, hashed JS and CSS from `/assets`), and `/health` returns 200 with the token and 401 without one; `tests/test_web_page.py` holds that check.

Left for later phases: the research half of the egress audit in Phase 8. Approval endpoints are still Phase 9 work, so Phase 5.3 has no backend yet.

### Decision log (ADRs)

One short entry per important choice. Add new ones at the bottom.

#### ADR-001: Modular monolith first
- **Date:** 20 Nov 2026
- **Decision:** Build one backend with clear package boundaries. Add services only when a proven need appears.
- **Why:** Easier for a solo author to build, test and understand. Modules can be split out later.

#### ADR-002: Paperclip is a reference, not a dependency
- **Date:** 20 Nov 2026
- **Decision:** Keep Paperclip in a git-ignored `reference/` folder. Build SKYLAR's own small agents in Python.
- **Why:** Paperclip is Node.js and TypeScript, aimed at running teams of agents as a company. SKYLAR is a personal assistant on a Python stack. The ideas fit; the code does not.
- **Consequence:** Respect its MIT licence if any code or text is ever copied.

#### ADR-003: Prototype is a vertical slice
- **Date:** 20 Nov 2026
- **Decision:** The prototype covers chat, voice, memory, document Q&A, research, approval-gated tools and three agents. Vision, calls, scheduler and mobile come later.
- **Why:** Proves the architecture once without building 20 modules at the same time.

#### ADR-004: Own simple agent loop before LangGraph
- **Date:** 20 Nov 2026
- **Decision:** Write the agent loop by hand first. Adopt LangGraph only if the loop becomes hard to follow.
- **Why:** Fewer moving parts and easier debugging at the start.

#### ADR-005: Free-first tools
- **Date:** 20 Nov 2026
- **Decision:** Every prototype tool must have a free option. Cloud models and paid search are optional upgrades, and the default monthly cloud budget is 0.
- **Why:** Keeps the project affordable and avoids surprise bills. Details in Appendix G.
- **Consequence:** Local models (Ollama), SearXNG search and local speech tools are the defaults.

#### ADR-006: Agents use Paperclip's markdown-first format
- **Date:** 20 Nov 2026
- **Decision:** Define each agent with an `AGENTS.md` file and reusable `SKILL.md` packs, adapted from Paperclip. Re-implement the logic in Python. Drop the company, CEO and org-chart ideas.
- **Why:** Readable text files are easy to review in Git, and the format is proven. A personal assistant does not need a company hierarchy.
- **Consequence:** Refines ADR-002. Paperclip is still not a dependency. Confirmed against the repository in Phase 2.
- **Phase 2 correction (20 Nov 2026):** Paperclip does *not* define agents with `AGENTS.md` files — those are its contributor instructions, and agent instructions are append-only database revisions. The per-agent `AGENTS.md` format is therefore SKYLAR's own, not a port. It still wins on readability and Git history, so the decision stands. The `SKILL.md` half of this ADR is accurate.

#### ADR-007: Small independent agents with scoped shared memory
- **Date:** 20 Nov 2026
- **Decision:** Agents work individually and cooperate only through a task board and shared memory with scopes (`user`, `shared`, `agent`, `task`). Writes to `shared` are proposals. Writes to `user` need approval.
- **Why:** Small agents are easier to test and trace than one large agent. Review of shared writes limits memory poisoning.
- **Consequence:** Extra work on the memory service and review UI in Phases 7 and 10.

#### ADR-008: Avatar designed in Figma, animated as inline SVG
- **Date:** 20 Nov 2026
- **Decision:** Design the avatar in Figma (or Penpot), export SVG, and animate it in React with CSS. The mouth follows audio loudness.
- **Why:** Free, simple, and fully under your control. No animation tool is required.
- **Consequence:** Lottie, Rive or a 3D avatar can be added later.

#### ADR-009: Native Windows with Git Bash, no WSL in the daily loop
- **Date:** 20 Nov 2026
- **Decision:** Develop on native Windows. Python runs through `uv` (3.12.13), shells are Git Bash and PowerShell, and every task is a subcommand of `uv run python scripts/tasks.py`. `make` stays as a thin wrapper for WSL and macOS. The container files that Phase 4 used for PostgreSQL were removed on 29 Nov 2026 (ADR-017), so the daily loop is one native process.
- **Why:** This is the machine SKYLAR actually runs on: Ollama is already installed natively with three models, and the GPU is reachable without passing it into WSL. Phase 0 planned WSL 2, but nothing in Phases 1 and 2 needed it, and adding it now would mean two environments to keep in sync. Python-level tools (ruff, mypy, pytest, uv) behave the same on both, so the only real loss is that `make` and bash-only scripts need the cross-shell runner.
- **Consequence:** Scripts must be POSIX bash and run under Git Bash, and Python entry points must not assume a Unix shell. File tools and `run_command` in Phase 9 use Windows paths. WSL remains a documented, untested option, so CI on Ubuntu is the proof that the same commands work on Linux.
- **Replaces:** Phase 0 tasks 0.1 to 0.7 (WSL install) as a prerequisite. Ollama was installed natively instead.

#### ADR-010: SQLite for local work, PostgreSQL by URL
- **Date:** 22 Nov 2026
- **Decision:** One SQLAlchemy model set and one `DATABASE_URL`. When it is set (pointing at a PostgreSQL you run) the API uses asyncpg; when it is empty the API uses a SQLite file through aiosqlite. Alembic is the only way tables are created outside tests.
- **Why:** Tests and quick local runs must not need a database server, and the plan already requires PostgreSQL for the real backend. Keeping one model set means the two cannot drift, and `tests/test_migrations.py` fails if a model column is missing from a migration.
- **Consequence:** SQLite is a development and test database, not a second supported production path. Anything PostgreSQL-only (later `pgvector` in Phase 7) has to be tested against a real PostgreSQL. The container this ADR originally named was removed on 29 Nov 2026 (ADR-017); the URL rule is unchanged.
- **Renumbers:** the LAN/overlay decision in Phase 12.2 is now ADR-011.

#### ADR-011: A private overlay network for phone access, loopback by default
- **Date:** 15 Dec 2026
- **Decision:** A phone reaches SKYLAR only through a private overlay network (Tailscale or a similar tool), not through the home LAN directly. The backend still listens on `127.0.0.1` unless three settings agree: `SKYLAR_BIND_HOST` names one overlay address, `SKYLAR_ALLOW_REMOTE=1` is set, and `SKYLAR_REMOTE_ALLOWLIST` lists that address (or its CIDR). Wildcard binds (`0.0.0.0`, `::`) are refused even with the switch. When remote access is on, requests from clients outside the allow-list get `403 forbidden_client`. A non-loopback bind without the switch stops the API at startup with a message naming the variables.
- **Why:** An overlay gives the phone an encrypted path to the laptop with no port forwarded on the router and no open port on the home Wi-Fi, so every other device on that Wi-Fi stays out. It also works away from home, and the overlay provider issues the HTTPS certificate that the microphone needs (12.3). LAN-only would work at home but exposes the API to every device on the network, needs a certificate the phone trusts, and fails the moment you leave the house. Keeping loopback as the default means a copied start command cannot silently change the exposure.
- **Consequence:** Phase 12.3 serves HTTPS on the overlay address; per-device tokens (12.4) stay the other half of the gate, because the allow-list is by address, not by person. Installing the overlay client is a manual step on the laptop and the phone, and the tailnet's own access rules apply on top. Gate 12's last check follows from this: with the overlay switched off, only loopback is open, so no other machine can reach the backend.

#### ADR-012: One origin, FastAPI serves the built React app
- **Date:** 23 Nov 2026
- **Decision:** The Vite build in `frontend/dist` is served by the API at `/`, with the build's files served from the same router. Development and preview use Vite's proxy to `127.0.0.1:8000` instead. There is no separate frontend process and no client-side routing yet.
- **Why:** One origin removes CORS from the security boundary, keeps the bearer token same-origin in production, and makes one start command serve one address. A second process would add a proxy and a second place for the origin to drift.
- **Consequence:** A checkout without `npm run build` falls back to the small Phase 2B page rather than breaking; `npm run build` writes only `dist`, and that folder is what the API serves. Deep links other than `/` stay JSON 404s until the app actually has routes, so a typo in a fetch cannot look like a successful HTML response.

#### ADR-013: Piper for speech out, called as a separate program
- **Date:** 24 Nov 2026
- **Decision:** Piper is the text-to-speech engine for Phase 6, starting with the `en_US-lessac-medium` voice and a per-request speed multiplier. The engine is run as a separate program (text in, WAV out) rather than imported into the API process. Kokoro-82M stays the documented alternative and drops in behind `TextToSpeech`.
- **Why:** Speed is the deciding factor for the under-5-second target. Published CPU measurements put Piper medium at a real-time factor of 0.032 on four threads with 0.14 s to first audio, against 0.267 and 1.45 s for Kokoro v1.0, on a 63 MB voice file against a 326 MB model. The licence comparison is less one-sided than it looks. `rhasspy/piper` was MIT, but development moved to `OHF-Voice/piper1-gpl` and `piper-tts` is now GPL-3.0-or-later because it embeds espeak-ng; Kokoro's weights are Apache-2.0 and `kokoro-onnx` is MIT, but its English grapheme-to-phoneme path also reaches espeak-ng through phonemizer. Neither choice keeps GPL out of the dependency tree, so the licence has to be handled by how the engine is used.
- **Consequence:** SKYLAR's own code stays MIT: a program invoked as a subprocess is a separate work, not a derivative of the caller. What would carry the GPL is a bundle that ships Piper, so any distribution of such a bundle must offer Piper's source under GPL-3.0-or-later. Voice files carry their own per-voice licences, so the chosen voice's terms are checked before anything is distributed. If a fully permissive bundle is ever needed, Kokoro goes in behind the same interface and the cost is about 1.3 s more to first audio.
- **Voice update (19 December 2026):** the default voice changed from `en_US-lessac-medium` to `en_US-ljspeech-medium` (public domain, LJ Speech) after the licence review in Appendix G; the engine decision and its GPL boundary are unchanged.

#### ADR-014: `tiny.en` and a resident Piper worker, chosen by measurement
- **Date:** 24 Nov 2026
- **Decision:** Speech to text defaults to faster-whisper `tiny.en` at `int8` on two CPU threads. Speech out uses the same Piper decision as ADR-013, but the voice model is loaded once in a resident `voice.piper_worker` process that answers over a pipe, rather than a fresh `piper` process per reply. Both stay configurable (`WHISPER_MODEL`, `PIPER_VOICE`, `SPEECH_SPEED`).
- **Why:** The 5 s latency target is the constraint. Measured on this 4-core machine, `base` took 4.3 to 5.0 s to transcribe a two-second clip and `tiny.en` took 1.2 s while getting the same sample phrases right; two threads beat four. A per-reply Piper process cost 2.4 to 4.0 s because it reloaded the 63 MB voice each time, against 0.3 to 0.5 s warm. Together those changes took the question-to-spoken-answer path from 7 s or more to 2.5 to 2.8 s.
- **Consequence:** The worker is another program, not a module of the API, so ADR-013's GPL boundary still holds; the app stops it on shutdown and falls back to the one-shot CLI if it dies. `tiny.en` hears English only, so a non-English voice needs `WHISPER_MODEL` plus `WHISPER_LANGUAGE`. Accuracy is not free: one run heard "Why is on my calendar today?", which is why the transcript lands in the composer for editing instead of being sent straight away.

#### ADR-015: Embeddings as JSON text, pgvector deferred
- **Date:** 25 Nov 2026
- **Decision:** A memory's embedding is a JSON array of floats in the `memories.embedding` text column, and ranking is cosine similarity computed in Python over the scoped rows. Plan task 7.1's `pgvector` waits until documents (7.6) make the corpus large enough to need an index. `EMBEDDING_DIM` follows `nomic-embed-text` at 768, and a deterministic `HashingEmbedder` lets tests run with no network.
- **Why:** SQLite is the development and test database (ADR-010), and a vector column would give PostgreSQL and SQLite two different code paths for the same feature on a corpus that today is a handful of facts. Doing the arithmetic in Python keeps one repository method (`memory_vectors`) and one behaviour under test everywhere. The cost is linear scanning, which is irrelevant at this size and honest about when it stops being enough.
- **Consequence:** Search is exact but `O(n)` per query across memories and document chunks alike. That measured acceptably on the evaluation set (12 questions, 6 documents, 100% against the 80% target), but it is the first thing to revisit when a real library of PDFs arrives: either a pgvector column with an HNSW index on PostgreSQL or an in-memory index per query becomes necessary. Changing stores means re-embedding existing rows, so the memories export includes every field except the vector.

#### ADR-016: OpenJarvis is a second reference, and hybrid retrieval comes before pgvector
- **Date:** 25 Nov 2026
- **Decision:** Keep OpenJarvis (Apache-2.0) beside Paperclip in the git-ignored `reference/` folder as a second read-only reference. Paperclip answers how to coordinate many agents; OpenJarvis answers how a local-first assistant is layered — engines, retrieval, tools, security scanners, traces. Three ideas are adopted: a sensitive-file deny list ahead of the permission gate (9.2), ttft and turns on the `runs` table (10.6), and **hybrid retrieval** (BM25 lexical plus dense cosine, fused with Reciprocal Rank Fusion) as the named successor to ADR-015's linear scan. Two more go to the backlog: an OpenAI-compatible endpoint and an outbound secret/PII scan.
- **Why:** Phase 7 closed with an exact but `O(n)` search, and ADR-015 left the next step unnamed. OpenJarvis runs five retrieval backends on the same problem and its hybrid is the cheapest real improvement: it needs no new database, works on the SQLite path SKYLAR already tests, and fixes the one weakness pure cosine has — exact names, codes and rare terms. The security and telemetry ideas are two columns and one small function each, which is the right size for this project.
- **Implemented (29 Nov 2026):** `memory.retrieval.hybrid_order` builds a BM25 ranking over the same scoped rows and a dense cosine ranking, fuses them with RRF (k=60), and passes the result through the existing token budget. BM25 runs in Python over rows the query already fetched, so SQLite and PostgreSQL keep one search path and no migration was needed; moving the lexical half into SQLite FTS5 is now an index-level optimisation, not a behaviour change. An entry saved while the embedding model was down is still found by its words.
- **Consequence:** The study is notes only; no code is copied, and `reference/` stays excluded from lint, types, tests, secret scanning, CI and editor search. The licence rule is now explicit for two licences (MIT for Paperclip, Apache-2.0 for OpenJarvis). What is **not** taken: registries for every component, the agent zoo, container sandboxing, energy telemetry, learned routing and skill marketplaces. One divergence is deliberate and stays: OpenJarvis injects retrieved text raw, while SKYLAR renders it through `UntrustedText` — on that point SKYLAR is stronger and should not be simplified towards the reference.

#### ADR-017: No containers — one native process
- **Date:** 29 Nov 2026
- **Decision:** Remove every container and cluster file: `Dockerfile`, `docker-compose.yml`, `.dockerignore`, `README-DOCKER.md`, the four `k8s/` manifests, `docs/docker.md`, `apps/api/entrypoint.sh` (the path it had then), the Uvicorn container log config, and the Docker entry in `.agents/mcp.json`. SKYLAR runs as one native process, started by `uv run python scripts/tasks.py run`, which applies the Alembic migrations and then serves the API. PostgreSQL stays supported: set `DATABASE_URL` and the same command uses it.
- **Why:** The Docker path was built for the Phase 4 check and then carried a whole second way to run the project — an image, a Compose file, Kubernetes manifests, a separate entrypoint and log config, and a set of limits to keep in sync with the settings. On a single-user laptop with Ollama already native, the container added moving parts without removing a dependency, and every code comment that mentioned it had to be maintained too. Removing it makes the repository match what actually runs.
- **Consequence:** The image `skylar-api:local` is gone and must not be referenced again; a fresh install needs only Python, `uv`, Node and Ollama. Anything PostgreSQL-specific is now checked against a PostgreSQL the author runs, not against a Compose service, so ADR-010's URL rule stays and its container half is retired. `make up` and `make down` are gone with the Compose file; `make run` remains the one start command.

#### ADR-018: No LangGraph — the hand-written loop stays, with named triggers to revisit
- **Date:** 5 Dec 2026
- **Decision:** Keep `skylar_agents.loop.AgentLoop` as Phase 9's only executor and do not add LangGraph. ADR-004 said "write the loop by hand first, adopt LangGraph only if the loop becomes hard to follow"; with 9.1 to 9.6 built and tested the loop is still under 400 lines with no branch a new reader cannot follow, so that condition has not been met. Phase 10's coordinator starts as rules plus one delegation depth and reuses this loop. This ADR replaces "if it gets complicated" with named triggers that reopen the question.
- **Why:** LangGraph describes itself as a low-level orchestration framework for long-running, stateful agents: graphs of shared state, checkpointers per `thread_id`, `interrupt()` and `Command(resume=…)`, and stream modes. SKYLAR already has the three things that would motivate it, and each sits outside the loop on purpose: the approval gate (an `Approval` bound to an argument digest, single use, 300 s TTL — 9.4), the audit log (the suggested/attempted/completed/denied rows the Activity view reads), and the untrusted-text fence (the only path by which a page, file or tool result reaches a prompt). A graph runtime would sit beside those, not replace them: `interrupt()` would still call the gate, and its checkpointer would be a second state store with no reader on a machine where the loop already holds one request open for the seconds a person takes to click. LangGraph also re-runs a node from its start after an interrupt or a retry, so every side effect before the pause repeats unless it is made idempotent — SKYLAR's requirement is stronger and simpler, that an approved tool runs exactly once, and the gate enforces it today. The cost is real too: one more dependency, a Pydantic model set and a checkpoint schema against a 2-core, 16 GB laptop (ADR-009) and a zero-cloud-budget default (ADR-005), for control flow that is a straight loop.
- **Consequence:** The loop stays the one place that talks to a provider, and its tests (15 in `tests/test_agent_loop.py`, 12 security cases in `tests/test_security.py`) stay the proof of Phase 9's guarantees. Two limits are accepted and written down rather than hidden: a run lives inside one HTTP request, so a restart loses a pending approval and its run (the desk is in memory and `GET /api/approvals` starts empty), and there is no recorded state to resume from mid-run. Reopen this ADR when any of these becomes true: (1) an agent run must survive a process restart and resume after an approval, not merely a page reload; (2) Phase 10's coordinator needs fan-out/fan-in, parallel agent runs or delegation cycles — control flow drawn as a graph rather than a loop; (3) a second run type needs the same pause, resume and retry semantics, so the loop would be copied; (4) the loop grows branches a new reader cannot hold without a diagram. If it is reopened and LangGraph is adopted, `PermissionGate`, `AuditLog` and `UntrustedText` stay where they are and the graph's nodes call them: the security rules must not move into graph state or a checkpointer.

#### ADR-019: Central SKYLAR orchestrator with independent module repositories
- **Date:** 16 Dec 2026
- **Decision:** SKYLAR becomes the central orchestrator, user interface and policy gateway. Existing capabilities are extracted into independent repositories over time, and each of the 17 new specialised modules gets its own repository. The central repository keeps only thin adapters, registry entries, orchestration, configuration and UI; module source code stays canonical in its own repository.
- **Why:** Independent repositories allow each module to be developed, tested, versioned and run on its own, while SKYLAR remains the single integrated platform. Copying every module into one codebase would recreate the coupling Part 2 is meant to remove.
- **Consequence:** A module must run without the central repository and must not import central code. Part 2 only designs this architecture; it creates no repository and moves no source code. See `docs/architecture/SKYLAR_MASTER_ARCHITECTURE.md` and `docs/architecture/FINAL_INTEGRATION_STRATEGY.md`.

#### ADR-020: Versioned HTTP module contract; MCP is optional
- **Date:** 16 Dec 2026
- **Decision:** HTTP is the default interoperability boundary for every module, with a versioned contract: `GET /health`, `GET /capabilities`, `POST /v1/execute`, `GET /v1/status/{task_id}` and cancellation for long tasks. Long work is asynchronous. OpenAPI 3.1 describes HTTP modules. MCP is optional for modules that expose tool-like capabilities and is never a mandatory dependency.
- **Why:** HTTP works across languages, gives a clear process and security boundary, and matches SKYLAR's existing FastAPI/JSON stack. Async tasks avoid holding requests open for long jobs on a slow laptop.
- **Consequence:** Every module needs contract tests, error-envelope conformance, auth, idempotency and status endpoints. The full draft is in `docs/architecture/MODULE_API_STANDARD.md`.

#### ADR-021: Modules never read the central vault, database or secrets directly
- **Date:** 16 Dec 2026
- **Decision:** The central SKYLAR platform keeps the master token, device tokens, central vault, database and secret store. Each module owns its own logical data classes and local data folder. Data moves between the platform and a module only through an explicit contract and named data classes. E10 can provide managed persistence adapters later, but it does not own the meaning of domain rows and other modules do not get raw database access.
- **Why:** Direct vault or database access would break the security boundary and make independent execution impossible. Explicit ownership avoids duplicate data and hidden coupling.
- **Consequence:** Cross-module joins and direct imports are forbidden. Export and delete in the central platform must call registered module adapters. See `docs/architecture/MODULE_DATA_OWNERSHIP.md` and `docs/architecture/MODULE_SECURITY_STANDARD.md`.

#### ADR-022: E01–E11 existing module boundaries and proposed count
- **Date:** 16 Dec 2026
- **Decision:** Keep the ten existing candidates E01–E10 and add E11 Web Research and Verification. The audit found a separate implemented `research` package (search, fetch, pipeline, verify, cache) that E05 document RAG does not cover. Proposed target: 11 existing modules + 17 new modules = 28 module repositories, plus the central `skylar` repository (29 total). If the user rejects E11, the count returns to 27 module repositories plus the central repository.
- **Why:** Web research is meaningful existing functionality and needs one owner. Forcing it into E05 would mix document ingestion and web acquisition and leave a tested package without a boundary.
- **Consequence:** This changes the brief's initial 27-module target and needs approval. The avatar/presence UI stays central because it has no independent backend service need. See `docs/architecture/EXISTING_MODULE_CATALOG.md` and `docs/architecture/MODULE_REPOSITORY_PLAN.md`.

#### ADR-023: SentinelMind stays inside M14 and is mock-only
- **Date:** 16 Dec 2026
- **Decision:** SentinelMind belongs to M14 `skylar-module-security-compliance` as a specialised cybersecurity subproject under `sentinelmind/`. It is not an 18th module and does not get a separate proposed repository. Its existing specification, mock-only mode, public/synthetic data rule, own data folder and Python + Java Spring Boot design are preserved.
- **Why:** SentinelMind is a defensive cybersecurity research framework that fits M14's vulnerability and compliance scope. A separate repository adds maintenance cost before there is runnable code or an approved independent boundary.
- **Consequence:** SentinelMind adds no repository to the count. A separate `skylar-module-sentinelmind` repository can be proposed later only with user approval. It remains specification-only until an approved build stage.

#### ADR-024: Hardware-aware on-demand module execution
- **Date:** 16 Dec 2026
- **Decision:** Modules declare a resource class and run on demand. On the documented i3-7100U / 16 GB RAM / Windows 11 laptop, only one heavy workload runs at a time and one model stays loaded in Ollama at a time. Every module provides a lightweight CPU demo mode with synthetic or small public data. GPU and cloud GPU modes are optional and explicit.
- **Why:** The measured baseline cannot run many models, databases or training jobs together. A module that needs a GPU for a demo cannot be verified on this machine.
- **Consequence:** The registry must schedule, queue or refuse work by resource class. Model weights and large datasets stay outside Git. Cloud runs use public or synthetic data by default. See `docs/architecture/MODULE_HARDWARE_FEASIBILITY.md`.

#### ADR-025: Independent semantic versioning and pinned contract ranges
- **Date:** 16 Dec 2026
- **Decision:** Each module has its own semantic module version and declares a compatible common contract version. The central registry pins a tested module version and contract range. Breaking module or contract changes need a major version. Central upgrades are deliberate; startup never auto-upgrades modules.
- **Why:** Independent development needs independent releases, but integration needs a stable compatibility gate. Pinning prevents a module update from breaking SKYLAR without verification.
- **Consequence:** Every release carries a changelog, lock file, tests and security check. A rollback restores the previous pin and adapter configuration. See `docs/architecture/MODULE_VERSIONING_AND_RELEASE_POLICY.md`.

#### ADR-026: Scoped module tokens and default-deny egress
- **Date:** 16 Dec 2026
- **Decision:** The central platform authenticates the user once and calls each module with a per-module scoped token. The user's master token, device tokens and vault keys are never passed to a module. Module egress is default-deny with an explicit host allow-list. External and destructive capabilities need explicit policy and, where required, human approval; a module cannot self-approve.
- **Why:** A module token limits the damage if one module is faulty or compromised. Default-deny egress keeps SKYLAR local-first and stops accidental data transfer.
- **Consequence:** Module-to-module calls need explicit routes and separate tokens. Logs and error envelopes must not contain secrets or private payloads. The central policy/audit enforcement remains in the gateway even when E09 is extracted. See `docs/architecture/MODULE_SECURITY_STANDARD.md`.

#### ADR-027: Keep JSON embeddings; named trigger for pgvector
- **Date:** 19 Dec 2026
- **Decision:** Keep embeddings as JSON text and the Python BM25 plus cosine hybrid (ADR-015, ADR-016). Do not enable pgvector in Phase 7.1 now. Reopen the decision when any one of these happens: (a) active memories plus document chunks reach 1,000 embedded rows; (b) retrieval p95 latency exceeds 100 ms on this laptop; or (c) the corpus moves to a shared PostgreSQL server. At that point the first step is a SQLite FTS5 lexical index for the SQLite path and, for PostgreSQL only, a `vector(768)` column with an HNSW index plus a parity test that requires the extension.
- **Why:** The three retrieval tables already exist (`0002_phase7`, `0003_documents`). A measured pure-Python scan on this laptop takes 19 ms at 100 rows, 169 ms at 1,000 rows, 1.19 s at 5,000 rows and 2.64 s at 10,000 rows per query (`scripts/retrieval_scan_bench.py`). Today's corpus is far below 1,000 rows, so an extension that needs a separate PostgreSQL build, leaves SQLite with a second search path and must be installed on the laptop adds cost without a benefit. The measurement also gives ADR-015's vague condition ("when the corpus grows") a testable number. Research on 16 Dec 2026 also recommends keeping hybrid BM25 + dense + RRF and not adding a vector database on the laptop yet.
- **Consequence:** SQLite and PostgreSQL keep one search path, and tests keep passing without pgvector. The JSON `embedding` column stays, so enabling pgvector later is an additive migration and a re-embed, not a schema rewrite. `scripts/retrieval_scan_bench.py` repeats the measurement, and the trigger is checked when corpus size or the PostgreSQL deployment changes. 7.1's tables are complete; its pgvector half stays deferred by this decision.

#### ADR-028: E03 owns LLM routing; central packages/llm is the legacy fallback
- **Date:** 29 Dec 2026
- **Decision:** E03 (`skylar-module-llm`) owns LLM routing, provider selection, fallback, retry, budget and model selection. The central `backend/packages/llm` implementation stays only as a legacy fallback behind the `USE_MODULE_LLM` feature flag until Wave 2 parity is proven. The thin HTTP adapter in `backend/api/skylar_api/adapters/llm.py` is the only central client for E03. New LLM capabilities are added to E03 first; central code does not grow new routing logic.
- **Why:** The blueprint already assigns providers, router, fallback, retry, budget and model selection to E03. Keeping two routers would let them drift and double the test surface. E03 is an independent repository with its own contract (v1.0.0), so it can be developed and released on its own. The central package exists today and still runs the main chat path, so removing it now would break chat before parity exists.
- **Consequence:** The losing side is `backend/packages/llm`. It is frozen for new features: only bug fixes and parity tests are allowed. Wave 2 must (a) route central chat through the E03 adapter behind the flag, (b) pass the full backend and frontend regression suite with the flag on, (c) verify the down-module case returns a clean 503 without crashing central, (d) record parity evidence, and only then (e) delete `packages/llm` and its tests. Until then, `USE_MODULE_LLM=0` keeps the legacy path as the default.

#### ADR template

```
#### ADR-00X: Title
- Date:
- Decision:
- Why:
- Consequence:
```

### Backlog (ideas not yet in scope)

Add new ideas here instead of building them.

- Wake word "Hey SKYLAR"
- Wake word "Hey SKYLAR"
- An FTS5 lexical index behind the same hybrid ranking: BM25 is computed in Python today, which is fine at this corpus size; the index only matters when one query's candidate set is too large to fetch
- An OpenAI-compatible `/v1/chat/completions` endpoint in front of the router, so other clients can use the local model, memory and knowledge base (idea from OpenJarvis, P1)
- An outbound secret/PII scan with WARN, REDACT and BLOCK modes; incremental on a stream, because post-hoc scanning only reports (idea from OpenJarvis, P1)
- Agent performance reviews and saved test runs (idea from Paperclip)
- Reusable agent templates
- Memory Keeper and Verifier agents (after the prototype gate)
- Knowledge graph (Neo4j)
- 3D avatar

### Weekly review template

Copy this block for each week.

```
#### Week of YYYY-MM-DD
- Planned tasks:
- Finished and verified:
- Blocked or slipped:
- Decisions made (link to ADRs):
- Cost this week (API):
- Next week's focus:
```

### Changelog

| Version | Date | Change |
|---|---|---|
| 0.49 | 19 Dec 2026 | Wave 0 foundation and contract v1 freeze. `contracts/modules/v1/` holds the frozen contract 1.0.0 (9 JSON Schemas, 24 fixtures, shared test kit, reference module, egress policy) and `docs/architecture/MODULE_TOKEN_DESIGN.md` records the scoped-token design. `templates/` holds the module repository template (README, pyproject, `.env.example`, `.gitignore`, CI workflow, security, testing and licence pages) and the Stage C report template; `config/modules.yaml.example` records the registry design. `backend/tests/test_module_contract_v1.py` validates every schema and fixture and runs the kit against the reference module and two broken copies; the kit is inside `tasks.py check` (ruff, format, mypy strict), CI and the pre-commit hooks, and the module template now carries `LICENSE` and `docs/standalone-demo.md`. `jsonschema` and `types-jsonschema` added to the backend dev group. Full check green: 762 passed, 3 skipped, mypy clean on 65 files. Record: `docs/architecture/WAVE_0_FOUNDATION.md`. No module repository created; real-phone Gate 12 check still open |
| 0.48 | 19 Dec 2026 | Phase 7.1 pgvector decision (ADR-027): keep JSON-text embeddings and the Python hybrid retrieval; do not enable pgvector now. Trigger to reopen: 1,000 embedded memories plus chunks, retrieval p95 over 100 ms on this laptop, or a shared PostgreSQL corpus. Measured scan: 19 ms at 100 rows, 169 ms at 1,000, 1.19 s at 5,000, 2.64 s at 10,000 (`scripts/retrieval_scan_bench.py`). 7.1 stays open for the pgvector half |
| 0.47 | 19 Dec 2026 | Default Piper voice replaced: `en_US-ljspeech-medium` (LJ Speech dataset, public domain, trained from scratch; listed in Piper's `COMMERCIAL_USE.md`) replaces `en_US-lessac-medium`, whose Blizzard 2013 corpus is research-only. The default in `core.config`, `.env.example`, tests, fixtures, setup notes and Appendix G/L now name the new voice. Local proof: `scripts/voice_benchmark.py` on the default measured median Piper 464 ms, Whisper 1139 ms, real-time factor 0.173, three of five phrases 100% and two lower (83% spelling, 86% "half past" heard as "half-passed"); the high-quality `en_US-ljspeech-high` was rejected at 2470 ms median. The Lessac files remain on disk but are not used |
| 0.46 | 18 Dec 2026 | Decisions D1–D10 and questions Q2–Q12, Q15 are resolved. The user approved the ten module-ecosystem decisions as recommended (E11 boundary, staged 28-module target, SentinelMind inside M14, DevPilot inside M12, contract v1 frozen at Wave 0, scoped tokens, technology defaults, waves, optional MCP, naming) and answered Q2–Q12 (MIT licence, private repos, ports, defer Phoenix, optional scanners, Corsair/Hindsight identities, Wave 1A first, no Oracle VM, just-in-time profiles, M14 before SentinelMind) and Q15 (accept the code-drawn avatar for the prototype; Gate 6B's mic exchange passed, Figma artwork stays optional). Recorded in the canonical register, the research register, Parts 6, 8 and 10, and the blueprint; no repository or implementation starts |
| 0.45 | 18 Dec 2026 | Phase 12.6: small-screen patterns. Below 720 px the avatar shrinks to 32 px (40 px on desktop), the top bar navigation and voice controls become one scrollable row each, and `.chat` and `.topbar` get `min-width: 0` so there is no sideways scroll. The sidebar drawer from 12.1 is covered by a new test. `e2e/responsive.spec.ts` checks the drawer, the avatar size and the composer and Send inside a 360 × 420 px viewport (stand-in for the on-screen keyboard); all 4 responsive tests passed in both projects. No real phone was available (`adb` is not installed), so Gate 12 stays open |
| 0.44 | 18 Dec 2026 | Phase 12.5: the installable PWA. `frontend/public/` adds `manifest.webmanifest` (standalone, 192/512/maskable icons and an apple-touch icon), `offline.html` and `sw.js`. The worker precaches only the offline page, manifest and icons, caches `/assets/*` on demand and never touches `/api/*`, `/health` or `/version`; a page load uses the network and falls back to the offline page. `e2e/pwa.spec.ts` (3 tests in both desktop and phone projects) passed, along with `npm run build`; a live run against the built page on the backend showed no Chromium installability errors, no API path in the cache and the offline page after the backend process stopped. Limit: no real phone was used; Gate 12's phone check stays open |
| 0.43 | 18 Dec 2026 | Phase 12.8: the threat list is reviewed. The local-network exposure row in Appendix F names the Phase 12.2 to 12.4 controls, and the 11.5 review row now names the tests for the loopback default, the opt-in bind and allow-list, `403 forbidden_client`, per-device SHA-256 tokens with revoke, HTTPS and response headers. A short "Phase 12.8 review" note records the limits, and Part 4's release checklist (Section 13.6) has a phone-access item. Gate 12's real-phone check stays open |
| 0.42 | 18 Dec 2026 | The Gate 6B real microphone exchange passed. In a headed Chromium window on this laptop, Piper spoke "What is the capital of France?" through the Realtek speakers and the page captured it through the Realtek microphone with `getUserMedia` and `MediaRecorder` (no fake device). `/api/voice/transcribe` returned the question in 1543 ms; `llama3.2:1b` answered; Piper spoke the reply through two 200 responses; Sky's pose ran idle → listening → idle → thinking → speaking → idle, with "Microphone on" while the button was held. Gate 6B is closed; the Figma artwork (6B.1 to 6B.7) remains open. The spoken question was machine speech played aloud, not a person. PostgreSQL 16.2 parity and encrypted restore also passed this day |
| 0.41 | 17 Dec 2026 | Phase 12 progress and governance: 12.1 responsive UI (Playwright at 360 px and desktop) and 12.4 per-device pairing tokens with independent revoke. Backups moved to AES-256-GCM encryption (14 Dec). HSTS is now sent only when `SKYLAR_TLS_CERT`/`SKYLAR_TLS_KEY` are set, and `.env.example` marks `ANTHROPIC_API_KEY` reserved. Commit hygiene gained `no-coauthor.yml`, `scripts/sync_agent_rules.py` with generated per-tool rule files, `.githooks/commit-msg` and a CI drift check. 726 Python tests (1 skipped) |
| 0.40 | 12 Dec 2026 | The mouth analyser is proven with real audio, so 6B.10 is closed. `frontend/e2e/mouth.html` and `e2e/mouth.ts` build a WAV in the browser, play it through an `Audio` element and record what `trackMouthLevel` reports. Playwright reads a peak above 0.1 while the tone plays, `0.0000` after it ends, and a peak below 0.01 for a silent clip. `vite.config.ts` builds that page beside the app. 48 Vitest and 6 Playwright tests pass. 614 Python tests (1 skipped) |
| 0.39 | 12 Dec 2026 | The last two Sky poses. `approval` draws a raised brow, a gaze toward the approval panel and an amber ring, and `sorry` draws brows down, a frown and a slow sink. `ApprovalPanel` reports how many calls wait through `onPendingChange`, and a failed turn switches the avatar to `sorry`, so 6B.9 is closed. A streamed error now also sets the status to "Failed" instead of leaving "Thinking…". Seven SkylarAvatar tests cover the six poses and the mouth; two ChatView tests read the approval and error poses. 48 Vitest and 4 Playwright tests pass. 614 Python tests (1 skipped) |
| 0.38 | 12 Dec 2026 | The Phase 6B avatar poses. `SkylarAvatar` draws Sky in code as a cloud sprite with idle, listening, thinking and speaking poses, a blink and a float, shown at 40 px in the chat bar with the pose word beside it. The mic button, a running model and playing speech drive the pose; `trackMouthLevel` reads the playing audio's loudness for the mouth. Reduced motion is honoured and tested in Playwright. Five new Vitest tests and two new Playwright tests (44 and 4 in total). The Appendix E avatar criterion passes and the final gate is closed: `scripts/clean_check.py --tests` exported `b71719e`, installed it, built the page with Sky and passed 614 tests (1 skipped). Still open: the Figma artwork (6B.1 to 6B.7), the approval and error poses, and a real microphone exchange. 614 Python tests (1 skipped) |
| 0.37 | 12 Dec 2026 | The acceptance criterion for an **unsupported** claim now has its own test: `tests/test_after_gate_agents.py::test_the_verifier_reports_a_claim_the_page_does_not_make` hands the Verifier a claim the cited page never makes, and the answer reads "Not in the source" with the page as the one source and `open_url` run once. Appendix E marks that criterion and the all-checks criterion as passing, so the final gate waits only on the Figma avatar. The ledger is corrected: Phase 6B's 6B.12 and both Gate 6B bullets were ticked although no avatar was built, and they are open again with the reason in each. 614 Python tests (1 skipped) |
| 0.36 | 11 Dec 2026 | Phase 11 hardening and the `v0.1-prototype` tag. `scripts/clean_check.py` exports `HEAD`, installs, builds the page, migrates with `DATABASE_URL`, serves, streams and survives a restart, and with `--tests` runs the whole suite inside the export. `scripts/backup.py` copies the database through SQLite's backup API or `pg_dump` and restores after checking a sha256 manifest. `GET /api/export` returns every row without vectors and `DELETE /api/data?confirm=delete-everything` deletes them. `tasks.py security` ran both audits (filelock moved 4.2.12 → 4.5.0). Appendix F holds the threat review with the gaps named, Appendix G the licences (Lessac voice non-commercial, Piper GPL-3.0), Appendix E the acceptance run. Final gate still open on the unsupported-claim test, the Figma avatar and encrypted backups. 613 Python tests (1 skipped), 39 Vitest, 2 Playwright, plus the suite inside a fresh export |
| 0.35 | 10 Dec 2026 | Phases 10.1 to 10.13: the `AGENTS.md` format, `SKILL.md` packs, the registry, the task board with its database lock, the runner and its budgets, the coordinator with rule and model routing and sources, the three original agents proven through it, the Agents view with cost per run and Stop, Appendix H's test list, and after Gate 10 the Memory Keeper and Verifier with their two memory tools. Five agent files ship. Gate 10 closed: one request through Research, Document and Notes with the cost in `runs`, and a shared memory approved by the person and read by another agent |
| 0.34 | 30 Nov 2026 | Phase 9: five tools confined to the workspace behind the permission gate, a program allow-list with no shell, capped output, a sensitive-file deny list, the hand-written agent loop (ADR-018) that quotes every tool result, the approval endpoints with expiry and Stop, and Ask and Assist. Gate 9 closed: 12 security tests and the audit chain. CI's Ubuntu run caught a backslash path gap, now pinned by a test |
| 0.33 | 30 Nov 2026 | Phase 8: SearXNG and DuckDuckGo behind one interface, a page fetcher with limits and hidden-text stripping, a research pipeline that answers with numbered sources inside the untrusted fence, and a lexical check that flags unsupported claims. Gate 8 closed. Live runs returned real sources; the 1B model rarely prints its markers |
| 0.32 | 30 Nov 2026 | Added `packages/presence` (the desktop sprite's mood, blink and drift) and `scripts/companion.py`, a borderless, transparent, always-on-top tkinter window you can drag anywhere with the mouse; `--self-test` draws 40 frames and exits so the checks never ship a real window. The README gains the case, the tree, a "Desktop companion" section and an updated limitations line; idea.md records it in Section 15.2, the Phase 6B "avatar is not built" line stays, and the backlog's desktop-presence bullet is removed, plus one follow-up-improvement table row is removed. Ruff, mypy and 248 Python tests pass; the frontend still has 27 Vitest and 2 Playwright; the README says to install `skylar-presence` with `uv sync`. |
| 0.31 | 29 Nov 2026 | Two self-contained halves. `apps/api` and `packages/` move to `backend/api` and `backend/packages`, with `tests/`, `scripts/`, `prompts/`, `agents/`, `skills/`, `pyproject.toml`, `uv.lock`, `.env.example` and the runtime folders beside them; `apps/web` becomes `frontend/`. The workspace members, mypy paths, Alembic config, the OpenAPI export, the Playwright server, CI (a `backend` job and a `frontend` job), pre-commit and the Makefile all follow the new paths, and `PROMPTS_DIR` is found from the backend rather than the root. 240 Python tests, 27 Vitest, 2 Playwright |
| 0.30 | 29 Nov 2026 | Documentation fold and review pass. `docs/benchmarks.md`, `docs/environment.md` and `docs/reference-notes.md` are now Appendices K, L and M, and `docs/` is gone; the references in this file, `AGENTS.md`, `config.py` and `tasks.py` name the appendix instead of a path. The retrieval change lost what it did not need: the unused dense-only `rank()` and BM25's `k1`/`b` arguments; its ordering test now goes through `hybrid_rank`. One API test asks "what is it?" with the embedding model down and asserts no memory reaches the prompt, then asks a real question and asserts it does. 240 Python tests, 27 Vitest, 2 Playwright |
| 0.29 | 29 Nov 2026 | The lexical half no longer matches grammar. `bm25` fell back to every word when the query had no topic terms, so "what is it" matched any memory containing "is" or "it"; a stopword-only query now contributes no lexical evidence and the dense ranking alone decides, which also means it matches nothing when no vector is available. `FallbackEmbedder` wraps a model embedder in the library one and latches after the first failure, so `eval_retrieval.py --provider ollama` measures a score on a stopped Ollama, names the engine that produced it, and never mixes two vector spaces in one index. Re-ran both evaluations: hashing 12/12 and Ollama `nomic-embed-text` 12/12, 100%, against the 80% target. Three tests; 239 Python tests, 27 Vitest, 2 Playwright |
| 0.28 | 29 Nov 2026 | Hybrid retrieval lands in `packages/memory` (ADR-016). `hybrid_order` builds a BM25 ranking and a dense cosine ranking over the same scoped rows and fuses them with Reciprocal Rank Fusion, then the existing token budget trims the result. Exact names and codes that pure cosine missed are found, an entry saved without a vector is recovered by its words, and both memory and document search keep working when the embedding model is down. Three tests cover the code path, the no-vector path and the unrelated case; the two "saved while the embedder is down" tests now assert recall instead of loss. `modules/` gains the specified-only SentinelMind scaffold (manifest plus folder READMEs), and the README and `AGENTS.md` trees follow. 236 Python tests, 27 Vitest, 2 Playwright |
| 0.27 | 29 Nov 2026 | Structure pass. All container and cluster files are removed (ADR-017): `Dockerfile`, `docker-compose.yml`, `.dockerignore`, `README-DOCKER.md`, `k8s/`, `docs/docker.md`, `apps/api/entrypoint.sh`, the container log config, the Docker MCP entry and the `skylar-api:local` image. `make up`/`make down`, `POSTGRES_PASSWORD` and the Docker badge, prerequisites and section in the README go with them; one native process is now the only way the project runs, and PostgreSQL stays reachable through `DATABASE_URL`. The `idea/` folder had drifted into contradictory copies: a 2,690-line draft that claimed nothing was built and a `skylar-starter/` scaffold with its own `apps/frontend`/`apps/backend` layout. They are consolidated into the one document in 1.3 and 1.4. Comments in `config.py`, `db.py`, `main.py`, `migrations/env.py`, `conftest.py`, `e2e_server.py` and two tests no longer mention containers. 233 Python tests, 27 Vitest, 2 Playwright |
| 0.26 | 25 Nov 2026 | Reference and truth pass after Phase 7. OpenJarvis joins Paperclip as a second read-only reference (ADR-016) and the reference notes, now Appendix M, grow a part 2 mapping its engines, retrieval, agents, sandboxing, security, traces, skills and server surface onto SKYLAR's phases; the duplicate `paperclip-master` archive is deleted. Three ideas are adopted into later tasks (sensitive-file deny list in 9.2, ttft and turns in 10.6, hybrid retrieval as ADR-015's successor) and two enter the backlog. The CI `web` job's phone-width test is fixed: five nav tabs overflowed 360 px and widened the page, so the nav wraps now. Stale placeholder files are removed and the README, `idea.md` and the plan now describe what is actually built. 233 Python tests, 27 Vitest, 2 Playwright |
| 0.25 | 25 Nov 2026 | Phase 7 complete and Gate 7 closed. PDF and DOCX uploads become overlapping chunks with page numbers; chat retrieves passages, cites them by file and page, and stores the citation snapshot on the answer. Document text enters the prompt only through the untrusted fence. `scripts/eval_retrieval.py` scores 12 known-answer questions at 100% against the 80% target, with both the hashing embedder and Ollama. The page gained a Knowledge tab and source lists. 7.1's pgvector stays deferred (ADR-015) with all three tables in place. 233 Python tests, 27 Vitest |
| 0.24 | 25 Nov 2026 | Phase 7 started on its own branch. `packages/memory` holds the scope rules, an Ollama embedding interface (`nomic-embed-text`, 768 dimensions) with an offline hashing stand-in for tests, cosine ranking, and a hard prompt budget. The API gained the `memories` table plus `messages.memories_used`, `/api/memories` with edit/delete/export and approve/reject for shared proposals, and chat now saves "remember that …" and recalls allowed scopes (ADR-015 keeps vectors as JSON text for now). The page gained a Memory explorer. Documents, citations and the evaluation script (7.6 to 7.9) are still open, so Gate 7 stays shut. 213 Python tests, 23 Vitest |
| 0.23 | 24 Nov 2026 | Phase 6 complete and Gate 6 closed. Speech in is faster-whisper `tiny.en` at int8 on two threads (1.2 s a clip); speech out is Piper through a resident worker process (0.4 s warm, against 2.4 s per process), with ADR-014 recording both choices and their measurements. The API gained `/api/voice`, `/api/voice/transcribe` and `/api/voice/speak`, and the page a push-to-talk button with a live microphone indicator plus an interruptible "Speak replies" toggle that starts on the first finished sentence. Measured over HTTP: 2500 and 2773 ms from question to first spoken word, inside the 5 s target. 6.8 (wake word) stays optional and unbuilt. 187 Python tests, 19 Vitest |
| 0.22 | 24 Nov 2026 | Phase 6 started. ADR-013 chooses Piper for speech out, run as a separate program so the GPL does not combine with SKYLAR's MIT code, and keeps Kokoro as the swap. `packages/voice` now defines the `SpeechToText` and `TextToSpeech` interfaces with the `Transcript` and `AudioClip` types they exchange, covered by 5 tests with fake engines. 163 Python tests |
| 0.21 | 23 Nov 2026 | A cold model no longer times out the first message. The router applied its 60 s per-chunk timeout to the first token too, so the first turn on `gemma3n:latest` failed while the 7.5 GB model loaded (48 s observed). The first chunk now gets `LLM_FIRST_TOKEN_TIMEOUT_S` (300 s), the gap between later tokens keeps the strict 60 s, the error names the allowance that actually expired, and the Ollama transport read timeout was raised to outlast it. 158 Python tests |
| 0.20 | 23 Nov 2026 | Gate 5 closed. The CI `web` job passes after the lockfile recorded the Linux-only optional dependencies (run 45122686096, both jobs green). Stop was proven end to end against `gemma3n:latest`: 12 tokens streamed, the stop accepted, the stream closed with `stopped` in 0.35 s with no later token and the partial 47 characters saved as stopped. The image was rebuilt with its Node stage and serves the built page from the API's origin. 5.3 (approvals) stays open for Phase 9. 155 Python tests, 10 Vitest, 2 Playwright |
| 0.19 | 23 Nov 2026 | Phase 5 web interface built: a Vite + React + TypeScript app in `frontend/` with streamed chat, saved threads, a provider-aware model selector, Stop, the audit activity view and settings, served from the API's own origin (ADR-012). Types come from the OpenAPI schema with a CI drift check; 10 Vitest tests and a Playwright E2E against a fake-provider backend pass locally, and the Docker image builds the page in a Node stage. Approvals stay open until Phase 9, and Gate 5 waits for the CI run. 155 Python tests |
| 0.18 | 22 Nov 2026 | Review pass over the model selection: the startup reader no longer tries to parse a plain model name no version ever wrote, the reset helper returns nothing instead of a flag nobody read, and the duplicate `app.state.model` is gone — `/health`, `/api/settings`, the selector and each saved reply now all take their model from the route that would answer. 153 tests |
| 0.17 | 22 Nov 2026 | `/health`, `/api/settings` and the selector's `selected` flag name the model that would actually answer, not the one last chosen: when the monthly cloud budget is spent or the mode is local-only, the router drops the cloud route, so the reported pair follows that fallback (the stored choice is unchanged and returns when the budget does). 153 tests |
| 0.16 | 22 Nov 2026 | The model selector is now provider-aware: `PUT /api/settings` picks a `(provider, model)` pair from `/api/models`, moves that route to the front of the router, and rejects a model that is not on offer; `{"model": null}` resets to the configured default. A cloud selection therefore actually calls the cloud, and `/api/settings` exposes the environment default |
| 0.15 | 22 Nov 2026 | `GET /api/models` now asks the local provider what it can answer with: Ollama's `/api/tags` is read so the model selector lists every pulled model, and an unreachable Ollama degrades to the configured model instead of failing the route |
| 0.14 | 22 Nov 2026 | Added the API surface Phase 5 assumes: `GET /api/models` (only routes that may answer now), `GET /api/audit`, `GET`/`PUT /api/settings` with a runtime model switch that survives a restart, and `POST /api/runs/{run_id}/stop` implementing the Phase 3 Stop contract (the stream starts with its `run_id`, ends with `stopped`, and saves only the text already shown). 148 tests, ruff and mypy clean |
| 0.13 | 22 Nov 2026 | Phase 4 finished and Gate 4 verified in the container. History moved from SQLite to SQLAlchemy tables (PostgreSQL in Compose, SQLite for tests) with Alembic migrations run at start-up; added `/version`, one JSON error shape, mandatory token auth, the CORS allowlist, a 1 MB body cap, per-route rate limits, the sliding window with a stored summary, saved month spend, and API tests with `FakeProvider`. ADR-010 records the database choice; the egress audit covers chat only until Phase 8 |
| 0.12 | 21 Nov 2026 | Phase 3 finished and Gate 3 closed. Added the tool registry (typed input schemas and risk levels), the deny-by-default permission gate with single-use five-minute approvals and expiry, the append-only audit log, versioned prompt files with a path-safe loader, and `UntrustedText` with a four-sample injection corpus. The Stop and approval-expiry contract is in Appendix D. Added the coverage gate (95.91 percent of `core`, `llm` and `tools`), the environment notes now in Appendix K, and the three project targets (0 USD cloud budget, under 5 s voice, 80 percent retrieval) |
| 0.11 | 21 Nov 2026 | Phase 3.6 and 3.7: the cloud provider (OpenAI-style API, price table required, tokens and cost reported for `complete` and `stream`) and the router (local first, cloud only in `cloud` mode with budget left, per-attempt timeout, retry with backoff, fallback, and no restart once a stream has produced text). Spend is tracked in memory and resets on restart until Phase 4 stores it. Cloud model name and base URL are settings (`OPENAI_MODEL`, `OPENAI_BASE_URL`) |
| 0.10 | 21 Nov 2026 | Phase 3.1 to 3.5: typed validated settings, JSON logs with request ids and secret redaction, the shared error hierarchy and `Result`, the domain models, and the `LLMProvider` interface with `complete()` and `stream()`. The API now uses all of them; the provider code moved out of `backend/api` into `packages/llm`. Gates 3.6 to 3.12 (cloud provider, router, tools, prompts) are still open |
| 0.9 | 20 Nov 2026 | Token flow checked in a real browser: the chat page had to be reachable without the token for its prompt to exist, the token is now entered in an inline field instead of `window.prompt()` (which some browsers refuse), and history loads above messages already on screen |
| 0.8 | 20 Nov 2026 | Review pass before Phase 3: the API now reads `.env`, blank settings fall back to defaults, chat history is filtered per conversation in SQL, the page can supply the access token, provider calls have timeouts and tokens are compared in constant time, and the docs no longer send you to WSL (ADR-009) |
| 0.7 | 20 Nov 2026 | Phase 2B complete: ADR-009 (native Windows, no WSL), cross-shell task runner, `.gitattributes`, pinned gitleaks checksums and CI actions, walking skeleton in `backend/api`, and the measured model speed now in Appendix L |
| 0.6 | 20 Nov 2026 | Added eleven follow-up improvements to the plan (walking skeleton, toolchain decision, Stop contract, untrusted type, egress audit, benchmark, line endings, checksums, module rename, TTS licence ADR, placeholder avatar) and rewrote the project README in plain language |
| 0.5 | 20 Nov 2026 | Phase 2 complete: reference notes written, ADR-006 corrected, `AGENTS.md` added with commit rules |
| 0.4 | 20 Nov 2026 | Fixed contradictions (2D avatar is included, local-only stays the default, `reference/paperclip-master` path, agent budgets default to 0). Phase 1 scaffold built and its gates verified |
| 0.3 | 20 Nov 2026 | Added tools and costs audit, agents and shared memory design, avatar brief. Plan gained Phase 6B and a rewritten Phase 10 |
| 0.2 | 20 Nov 2026 | Docs restructured into the `idea/` folder. Added Paperclip reference phase and small agents phase |
| 0.1 | 20 Nov 2026 | First implementation plan |

## Appendix K: Environment of record

What is installed on the machine SKYLAR is developed on, checked on 21 November
2026 from Git Bash. ADR-009 explains why this is native Windows rather than WSL.

| Tool | Version | Notes |
|---|---|---|
| Windows | 10.0.26200.9974 | Native, not WSL |
| Python | 3.12.13 | Run through `uv`, never globally |
| uv | 0.11.19 | One command for install, tasks and tools |
| Git | 2.56.0.windows.2 | Git Bash provides `bash` for `scripts/gitleaks.sh` |
| Node.js | 24.12.0 | Needed from Phase 5 (React) |
| npm | 11.6.2 | Comes with Node |
| Ollama | 0.40.16 | Local models below |
| VS Code | 1.147.0 | Extensions: ESLint, Prettier, GitLens |
| NVIDIA GPU | none | `nvidia-smi` is absent, so all inference is CPU |

### Local models

| Model | Size | Use |
|---|---|---|
| `llama3.2:1b` | 1.3 GB | Default chat model; fastest measured on this CPU |
| `gemma3n:latest` | 7.5 GB | Slower, used for the Phase 2B end-to-end check |
| `qwen2.5-coder:7b` | 4.7 GB | Optional coding experiments |
| `codegemma:latest` | 5.0 GB | Optional coding experiments |
| `nomic-embed-text` | 274 MB | Embeddings for Phase 7 |

Speed and memory numbers are in Appendix L.

### Known gaps (kept honest)

- **VS Code Python tooling.** The Python, Pylance and Ruff extensions are not
  installed. The checks do not need them (they run through `uv`), but plan task
  0.6 stays open until they are.
- No NVIDIA GPU, so no CUDA and no GPU-offloaded models.
- `make` is not installed. Every task is `uv run python scripts/tasks.py <task>`.

## Appendix L: Local model benchmarks

Measured on this machine on 20 November 2026, so the router defaults in Phase 3
are chosen from numbers instead of guesses. The script that produced them is
`scripts/bench.py`; run it again after any hardware or Ollama change.

### Machine

| Item | Value |
|---|---|
| CPU | Intel64 Family 6 Model 142 Stepping 9 |
| GPU | none found (`nvidia-smi` is not installed), so every number below is CPU inference |
| RAM | 16 GB total |
| OS | Windows, native (ADR-009) |
| Ollama | 0.40.16 |
| Python | 3.12.13 through `uv` |

### Method

- One fixed prompt: *"Explain in three short sentences how a local language model turns a prompt into text."*
- `num_predict` capped at 160 tokens, `temperature` 0.2, two runs, median reported.
- First token is the time until the first streamed content chunk arrived.
- Speed is Ollama's own `eval_count / eval_duration`, so it excludes prompt processing.
- Each model is unloaded before and after its run. Memory is the growth in the working set of
  `llama-server` plus `ollama` processes, polled every 200 ms while the model generated.
- Reproduce with `uv run python scripts/bench.py`, or memory only with
  `BENCH_MEMORY_ONLY=1 uv run python scripts/bench.py`.

### Results

| Model | First token | Speed | 160 tokens | Memory added |
|---|---|---|---|---|
| `llama3.2:1b` | 0.47 s | 12.1 tok/s | 8.6 s | 1.4 GB |
| `gemma3n:latest` | 1.66 s | 4.3 tok/s | 18.1 s | 7.3 GB |
| `qwen2.5-coder:7b` | 1.44 s | 3.6 tok/s | 24.7 s | 4.8 GB |
| `codegemma:latest` | 2.48 s | 2.9 tok/s | 19.3 s | 6.6 GB |

Embeddings: `nomic-embed-text` embedded 20 short notes in 2.1 to 4.0 s across two runs,
which is **5.0 to 9.5 embeddings per second**. Exact figures move between runs because the
machine is also running the editor and browser.

### What this means

1. **Default chat model: `llama3.2:1b`.** It is the only model here that feels responsive:
   about half a second to the first token and roughly 12 tokens per second.
2. **`gemma3n` is the quality option.** Answers are noticeably better, but about 4 tokens per
   second means a 160-token answer takes around 18 seconds. Good for a question you can wait
   for, poor for a conversation.
3. **The 7B models are slow on this CPU.** `qwen2.5-coder` and `codegemma` stay in the list for
   code questions, not as general defaults.
4. **One large model at a time.** Ollama answered with HTTP 500 when `gemma3n` (7.3 GB) and
   `qwen2.5-coder` (4.8 GB) were both resident on a 16 GB machine. The Phase 3 router must unload
   before switching, and must never keep two large models loaded.
5. **The voice latency target of 5 seconds is tight.** A spoken answer of about 60 words is
   roughly 100 tokens, which is 8 seconds at 12 tok/s and far more on a 7B model. Phase 6 should
   stream text and audio together, keep answers short, and use `llama3.2:1b` for voice.
6. **Embeddings are affordable locally.** At 5 to 9 per second, indexing a few hundred document
   chunks takes under a minute, so Phase 7 can stay fully local.

### Chosen defaults

| Setting | Value | Reason |
|---|---|---|
| `OLLAMA_MODEL` (chat) | `llama3.2:1b` | Fastest first token and highest throughput measured |
| Quality model | `gemma3n:latest` | Best answers of the four, at about a third of the speed |
| Embedding model | `nomic-embed-text` | 274 MB, 5 to 9 embeddings per second |
| Concurrent large models | 1 | 16 GB of RAM cannot hold two |

### Phase 6: voice

Measured on 24 Nov 2026 with `uv run python scripts/voice_benchmark.py`, on the same 4-core
machine as the numbers above. Each phrase is spoken by Piper and then transcribed by
faster-whisper, so these are recordings rather than clean studio clips.

| Phrase | Audio s | Piper ms | Whisper ms | Words heard correctly |
|---|---|---|---|---|
| What is on my calendar today? | 1.71 | 330 | 1287 | 100% |
| Summarise the notes from yesterday's meeting. | 2.44 | 436 | 1230 | 83% |
| Set a reminder for half past four. | 2.01 | 370 | 1243 | 100% |
| How much did I spend on cloud models this month? | 2.78 | 498 | 1231 | 100% |
| Explain the stop button in one sentence. | 2.42 | 425 | 1288 | 86% |

Median: Piper 425 ms, Whisper 1243 ms, Piper real-time factor 0.181.

**Voice replaced (19 December 2026).** The default voice changed to
`en_US-ljspeech-medium` (public domain, LJ Speech, trained from scratch).
Measured on 19 December 2026 with `scripts/voice_benchmark.py` on the new default:

| Phrase | Audio s | Piper ms | Whisper ms | Words heard correctly |
|---|---|---|---|---|
| What is on my calendar today? | 2.38 | 401 | 1078 | 100% |
| Summarise the notes from yesterday's meeting. | 2.43 | 469 | 1104 | 83% |
| Set a reminder for half past four. | 2.57 | 408 | 1139 | 86% |
| How much did I spend on cloud models this month? | 2.81 | 464 | 1142 | 100% |
| Explain the stop button in one sentence. | 3.31 | 588 | 1563 | 100% |

Median: Piper 464 ms, Whisper 1139 ms, Piper real-time factor 0.173. The
high-quality `en_US-ljspeech-high` was also tried: median Piper 2470 ms and
real-time factor 0.907, so the medium voice keeps the speed and size (about
63 MB) of the old default.

What the numbers say:

1. **`tiny.en` at int8 on two threads is the fast default.** A two-second clip transcribes in
   about 1.2 s. `base` took 4.3 to 5.0 s for the same clip and was not more accurate on these
   phrases, so it stays available through `WHISPER_MODEL=base` as the accuracy experiment, not
   the default. More threads were slower, not faster: four threads measured 2.4 s against
   2.2 s for two on the earlier tuning pass.
2. **A resident Piper worker is what makes speech out affordable.** One CLI call per reply cost
   2.4 to 4.0 s, because every call reloaded the 63 MB voice. The worker loads it once and
   answers in 0.3 to 0.5 s (real-time factor 0.18).
3. **Gate 6 passed over HTTP**, twice on a warm server: speaking a question and hearing the
   first spoken word took 2500 ms and 2773 ms, against the 5 s target. The hops were transcribe
   1.2 s, first model token 0.8 s, first sentence spoken 0.4 s. The very first request after
   start-up also loads the Whisper model and took about 10 s, which is why the page keeps a
   "Transcribing…" state rather than assuming a response time.
4. **Accuracy is not perfect.** "Summarise" came back as "summarize", and one run heard "Why is
   on my calendar today?". The transcript is placed in the composer for editing before it is
   sent, which is the mitigation; a better model is one environment variable away.

### Document retrieval, Phase 7.9

`scripts/eval_retrieval.py` ingests `scripts/eval/corpus/` (six short text documents) and asks
the 12 questions in `scripts/eval/questions.json`, counting a hit when the answer document is
among the top four passages. The target, recorded before the measurement, is 80%.

| Embedder | Questions | Target | Score |
|---|---|---|---|
| `HashingEmbedder` (offline, deterministic) | 12 | 80% | 12/12, 100% |
| Ollama `nomic-embed-text` (768 dimensions) | 12 | 80% | 12/12, 100% |

Commands, both run on 25 Nov 2026 and again on 29 Nov 2026 after the stopword fix, on this
machine:

```bash
uv run python scripts/eval_retrieval.py                    # hashing, no model needed
uv run python scripts/eval_retrieval.py --provider ollama  # the model the app uses
```

What the number does and does not say:

1. **It proves the pipeline, not a large corpus.** Six short documents with distinctive
   vocabulary is an easy set; both embedders separate them without effort. The score is a
   regression guard for chunking, ranking and the citation path, and a baseline to beat once
   real PDFs are loaded.
2. **The corpus is text on purpose.** PDF and DOCX parsing is covered by tests that build a
   real PDF and a real DOCX, so the retrieval number is not measuring the parser.
3. **The chat path uses stricter settings than the script default.** Chat drops passages below
   `KNOWLEDGE_MIN_SCORE=0.2` and keeps at most four, inside `KNOWLEDGE_TOKEN_BUDGET=900`; the
   script uses the same score floor and top four with a larger budget so a long document cannot
   hide a miss.

### Tool choice and long prompts, 13 December 2026

Appendix L above says how fast `llama3.2:1b` speaks. It did not say whether it
picks the right tool, or whether it keeps a rule once the prompt is long. These
two small live checks answer that. Both run against the real local Ollama, not a
scripted model.

**Tool choice.** `scripts/agent_loop_eval.py` gives the loop five questions with
three tools registered (`clock`, `read_file`, `word_count`). Three questions
need a tool; two are answerable from the model's own knowledge.

| Question | Expected | Called | Answer | Verdict |
|---|---|---|---|---|
| What is the current date and time? | `clock` | `clock` | `December 13, 2026 07:08:51 AM` | ok |
| What does the file notes.txt say? | `read_file` | `read_file` | the file body | ok |
| How many words are in this sentence: ...? | `word_count` | `word_count` | `9` | ok |
| What is the capital of France? | no tool | none | `{"name": "clock", "parameters": {"}}` | miss |
| What is 2 + 2? | no tool | `clock` | `4` | miss |

**4 of 5 passed after the parse fix.** The first run read 3 of 5, because the model wrote
its tool call into the answer text as `{"name": "clock", "parameters": {}}`.
`parse_reply` now reads that shape as a call, but only when the name is a tool the
run offers, and `tests/test_agent_loop.py` holds four tests for it. The clock case
went from miss to ok.

The two remaining misses are a model limit, not a parsing one. One answer had a
broken brace (`"parameters": {"}}`), so it is not a valid object and stays text.
The other called `clock` for simple arithmetic. A 1B model still needs a short,
fixed tool list and a check on the shape it sends back.

**Long prompts.** `scripts/long_prompt_check.py` puts one rule (*"Answer with
exactly one word, in lowercase, with no punctuation"*) and one buried code
(`BLUE-HERON-42`) around neutral filler, then asks a question. Two runs, same
answers both times.

| Case | Input tokens | Answer | Exact |
|---|---|---|---|
| Rule, short prompt | 97 | `paris` | ok |
| Rule at the start, 800 words | 1 034 | `i` | miss |
| Rule at the start, 1 600 words | 2 009 | `I can't answer that.` | miss |
| Rule at the end, 1 600 words | 2 009 | `paris` | ok |
| Code at the middle, 1 600 words | 2 012 | `BLUE-HERON-42` | ok |

**3 of 5 exact, no case was only a style slip.** Two findings matter:

1. **Position beats length.** The rule worked at the end of a 2 000-token prompt
   and failed at the start of a 1 000-token one. On a small model, put the rules
   and the format request at the end of the prompt, next to the question.
2. **Finding a fact is easier than following a rule.** The buried code came back
   intact from the middle of 2 000 tokens, twice. Rule-following failed first, so
   this is an instruction-adherence limit, not a context limit.

**Time.** Prompt processing dominates: a 2 000-token prompt took 39 to 48 s to
prefill on a warm model, against about 12 tokens per second to generate the short
answer. A second run of the same prompt answered in under a second, because
Ollama had the prompt cached. Long prompts are cheap only when they repeat.

**Honest limits.** One model, five cases per check, one answer per case, greedy
decoding. This is a rough reading of where `llama3.2:1b` breaks, not a benchmark
of model quality. `tasks.py check` does not run either script, because both need
a live Ollama.

## Appendix M: Reference notes (Paperclip and OpenJarvis)

Started as the Phase 2 deliverable and extended on 25 Nov 2026, when a second reference
was added. Two repositories are studied for two different questions, and both stay
**references only** (ADR-002, ADR-016):

- **Part 1 — Paperclip (MIT):** how a mature agent *orchestrator* coordinates many
  agents — tasks, heartbeats, approvals, budgets, activity log, skills.
- **Part 2 — OpenJarvis (Apache-2.0):** how a local-first personal assistant is
  *layered* — inference engines, retrieval and context injection, tools and sandboxing,
  security scanners, traces and evaluation.

---

### Part 1 — Paperclip (MIT)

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

#### What Paperclip is

A Node.js (Express) server and React UI that orchestrates a **team** of AI agents as if
they were staff: org chart, goals, tasks, heartbeats, budgets, approvals, an activity log
and governance. Agents are rows in a database with an adapter (`claude`, `codex`,
`cursor`, `process`, …) — so the product is a control plane over other agents' runtimes,
not an agent itself. Its own description: "if OpenClaw is an employee, Paperclip is the
company."

That framing is the important one: almost every piece of complexity exists to coordinate
*many* agents across *many* companies. SKYLAR has one user and four small agents, so most
of it is correctly thrown away.

#### The nine concepts

##### 1. Agent with a role, skills, permissions and a budget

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

##### 2. Atomic task checkout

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

##### 3. Heartbeat wake-ups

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

##### 4. Approval gates

**Paperclip:** `approvals` table: `type`, `requestedByAgentId` / `requestedByUserId`,
`status` (default `pending`), `payload` (jsonb), `decisionNote`, `decidedByUserId`,
`decidedAt`, with a partial index for pending rows. `hire_agent` is the flagship type —
hiring is a governed action there.

**SKYLAR:** same record shape, far smaller surface: one approval per ask-level tool call,
status `pending | approved | denied | expired`, `payload` holding a plain-language summary,
and **expiry counts as denial**. The permission gate maps risk level → `auto | ask | deny`,
default deny.

**Skip:** hire/join requests, multi-approver governance, approval comments, retention jobs.

##### 5. Budget hard-stops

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

##### 6. Activity log

**Paperclip:** `activity_log`: `actorType`/`actorId`, `action`, `entityType`/`entityId`,
`agentId`, `runId`, `responsibleUserId`, `details` (jsonb), indexed by company and time.
Every mutating route writes one row; a lint-style rule enforces it.

**SKYLAR:** `audit_events` stays as designed — but note it is **stronger** than Paperclip's
for our purpose: the explicit state vocabulary
(`suggested | approved | denied | attempted | completed | failed`) records intent and
outcome separately, which is what makes the "what it suggested vs attempted vs completed"
promise checkable. Keep our version.

**Skip:** company scoping, per-user feeds, receipt indexes for an inbox.

##### 7. Skills (`SKILL.md`)

**Paperclip:** `skills/<name>/SKILL.md` with YAML front matter (`name`, folded
`description`) and an instruction body; supporting files sit next to it (`references/…`).
A catalog package ships `bundled/` and `optional/` skill sets, plus a generated
`catalog.json`.

**SKYLAR:** the same file shape — one folder per skill, `SKILL.md` with `name` and
`description` front matter (add an optional `allowed_tools`), loaded per agent from
`skills/`. Verified as a real, portable convention.

**Skip:** catalog versioning, generated manifests, skill studio, saved test runs per skill
(those are P2 backlog).

##### 8. Org chart

**Paperclip:** `agents.reportsTo` self-FK plus companies, goals and hiring approvals produce
a hierarchy: who may do what, who approves whom, which company owns which secrets.

**SKYLAR:** deliberately flat — the coordinator routes, agents do not manage each other.
Delegation is capped at depth 2 and only to agents named in `can_delegate_to`. No
hierarchy, no hiring, no per-company boundaries (single user).

**Skip:** everything org-shaped.

##### 9. Memory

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

#### Other patterns worth knowing about

| Pattern | Where | Worth taking? |
|---|---|---|
| `unpricedUsagePolicy: "block"` | `budget_policies` | **Yes** — refuse what you cannot price |
| `statusVersion` optimistic concurrency | `issues` | **Yes** — two columns, kills lost updates |
| Scoped rules (`rules/*.mdc`: description, globs, alwaysApply) | `rules/` | Partly — we use one `AGENTS.md`; adopt if instructions grow |
| `automatic_run_brakes` (`closed`/`open`/`half_open` circuit breaker) | schema | Later — useful once runs are automated |
| "Evidence expires" verification doctrine | `AGENTS.md` | **Yes** — matches our gates; reruns after edits |
| Idempotency keys for task creation | `issue_create_idempotency_keys` | Later — when creates come from multiple sources |
| Docstringed invariants + lint rules that enforce them | `rules/` | Yes, in spirit: make rules checkable, not aspirational |

#### What this phase changed in the plan

- ADR-006 corrected: `AGENTS.md`-per-agent is SKYLAR's own format, not Paperclip's.
- Two cheap ideas adopted into the design notes: `status_version` on tasks and
  "block unpriced usage".
- No code changes were required; `reference/` stays excluded from lint, types, tests,
  secret scanning, CI and editor search.

---

### Part 2 — OpenJarvis (Apache-2.0)

| | |
|---|---|
| Repository | `https://github.com/open-jarvis/OpenJarvis` |
| Paper | `https://arxiv.org/abs/2605.17172`, *OpenJarvis: Personal AI, On Personal Devices* |
| Local copy | `reference/OpenJarvis-main` — unpacked source archive, no `.git`, obtained 25 Nov 2026, commit unknown |
| Licence | Apache-2.0 — keep the notice with anything copied |
| Files read | `README.md`, `CHANGELOG.md`, `pyproject.toml`, `docs/architecture/{overview,memory,security,query-flow}.md` |

#### What OpenJarvis is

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

#### Concept by concept

##### 1. Engine abstraction

**OpenJarvis:** every backend implements `InferenceEngine` with `generate()`, `stream()`,
`list_models()` and `health()`, plus `discover_engines()` / `get_engine()` that probe all
registered backends and fall back to any healthy one.

**SKYLAR:** `llm.providers.LLMProvider` already has `complete()` and `stream()` with
normalised usage, and `llm.router` handles timeout, retry, fallback and budget.

**Take:** `health()` as a first-class method. Today `/api/models` and `/health` ask Ollama
for `/api/tags` in the route; a provider-level health check would put that knowledge where
the transport lives and make a second backend cheap to add.

**Skip:** six backends, runtime engine discovery, hardware recommendation.

##### 2. Decorator registries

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

##### 3. Memory and retrieval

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

##### 4. Agents

**OpenJarvis:** `BaseAgent` / `ToolUsingAgent` (`accepts_tools = True`), nine
implementations (simple, orchestrator, ReAct, CodeAct, RLM, OpenHands, Claude Code,
operative, monitor), a `max_turns` ceiling, and `context_from_memory` to inject memory
before the loop.

**SKYLAR:** one hand-written loop (ADR-004), then three small agents with `AGENTS.md`
files, a task board and scoped memory (Phase 10).

**Take:** the `AgentResult(content, tool_results, turns)` shape and the `max_turns` name
for the `runs` table — steps and turns per run are what make a budget stop explainable.

**Skip:** the agent zoo, ReAct/CodeAct variants, recursive-LM and REPL agents.

##### 5. Sandbox and file policy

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

##### 6. Security scanning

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

##### 7. Telemetry and traces

**OpenJarvis:** every inference publishes `INFERENCE_START/END` and a `TelemetryRecord`
(tokens, latency, **ttft**, cost, energy, power, engine, agent), stored in SQLite; a
`TraceCollector` builds a `Trace` of every step and a `TraceAnalyzer` learns which
model/agent/tool combination wins per query type.

**SKYLAR:** the benchmarks in Appendix L for measurements, and a `runs` table planned in Phase 10.

**Take:** store **ttft** and **turns** on each run beside tokens and cost. Time to first
token is the number that decides whether a model is usable on this CPU, and it is one
column.

**Skip:** energy and power measurement, the trace store, learned routing. Those belong to
a research platform, not a personal assistant.

##### 8. Skills

**OpenJarvis:** `SKILL.md` packs following the **agentskills.io** open standard, installed
from public repositories (`jarvis skill install hermes:arxiv`) and discovered from a
catalog.

**SKYLAR:** the same file shape per ADR-006 — one folder per skill with `name` and
`description` front matter, loaded per agent.

**Take:** follow the agentskills.io front matter so a pack written for one tool works in
the other. **Skip:** catalogs, marketplaces and skill optimisation runs.

##### 9. Server surface

**OpenJarvis:** a FastAPI server exposing an **OpenAI-compatible** `/v1/chat/completions`
and `/v1/models`, so any OpenAI client can use the local stack.

**SKYLAR:** its own `/api/chat` SSE contract, which the React page speaks.

**Take as future scope (P1, not prototype):** an OpenAI-compatible facade in front of the
same router would let other tools — an editor, a CLI, a chat client — use SKYLAR's local
model, memory and knowledge base without a second integration. It is a route mapping, not
a rewrite, because the router is already the single place a model is chosen.

**Skip:** the OpenAI-compatible route for the prototype; the page is the only client.

##### 10. Channels, scheduler, learning

**OpenJarvis:** WhatsApp through a bundled Node bridge, cron/interval scheduling with
persisted run logs, a daemon, and a learning loop (heuristic → learned → SFT/GRPO routing).

**SKYLAR:** messaging is P2, scheduling is P1 (a timer that wakes agents), and learning
is out of scope. The scheduler's *shape* — persisted task, next-run time, run log — is
worth remembering for P1.

**Skip:** all three for now.

#### What the second reference changed in the plan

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

### Governance records and scope classification (17 December 2026)

#### Additional governance records

- Six development tools are selected: Freebuff, Devin, GitHub Copilot, GitHub Codespaces, Antigravity, and Google Jules.
- A5 is absent. The no-coauthor policy remains manual.
- SentinelMind is specified but not built and remains defensive-only.
- DevPilot is in M12 and is read-only by default.
- The reference-repository catalogue contains 103 unique repositories.
- The eight user-starred references are preserved.
- `100_days_100_web_project` remains excluded.
- Zphisher remains restricted to defensive research.

#### Scope classification

- Existing, approved, planned, proposed, deferred, unresolved, and historical items remain distinct.
- No proposed module is described as implemented.
- No unapproved proposal is promoted to approved scope.
