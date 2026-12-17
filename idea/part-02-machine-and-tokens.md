# SKYLAR - Part 2 of 10: This machine, the workspace and tokens

> Part 2 of 10 · Sections 4-5
> Index, status and how to read: [idea/README.md](README.md) · Previous: [Part 1](part-01-vision.md) · Next: [Part 3](part-03-voice-models-brain-tutor.md)

---

What the laptop can do, where the project lives, and the graph-first design that keeps prompts small.

## 4. Your machine, the D: drive and the workspace

### 4.1 What your numbers mean

| Number | Meaning for SKYLAR |
|---|---|
| 15.87 GB total RAM | Enough for a small local assistant, if little else is running |
| **4.34 GB free** | Windows and your open apps are using about 11.5 GB. This is the real limit. Free more before you start |
| 4 CPU cores | Fine for voice detection and small models. Slow for models above about 4B parameters. No GPU is assumed |
| Windows (win32) | Native Python and microphone access are easy. Docker Desktop and WSL 2 would reserve RAM, which is another reason to skip them at first |
| D: drive, 699 GB free of 706 GB | Plenty of storage for models, databases and datasets. **Disk is not your limit. RAM is** |

Free RAM is the cheapest upgrade you have: close browser tabs, stop startup apps, and close heavy programs while developing. Adding physical RAM later is the best hardware upgrade if your laptop allows it.

### 4.2 Check your machine (PowerShell)

```powershell
# Disk type and size (SSD is what you want)
Get-PhysicalDisk | Select-Object FriendlyName, MediaType, @{n='GB';e={[int]($_.Size/1GB)}}
# Free space per drive
Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{n='FreeGB';e={[int]($_.Free/1GB)}}
# RAM now (values in KB)
Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize, FreePhysicalMemory
# Top 10 memory users
Get-Process | Sort-Object WS -Descending | Select-Object -First 10 Name, @{n='MB';e={[int]($_.WS/1MB)}}
# CPU
Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors
```

### 4.3 Where to create the project

**Decision: use the D: drive.** It has 699 GB free of 706 GB, which is far more than SKYLAR needs.

| Folder | Holds | In Git? |
|---|---|---|
| `D:\SKYLAR` | The monorepo: code, docs, scripts, this file | Yes (except `reference/`) |
| `D:\SkylarData` | **Private data**: vault, databases, graph, audio, logs, backups, models, Ollama models, database server data folders | **Never** |
| `D:\Datasets` | Public datasets for training and for the SentinelMind research | No |

Checks and rules:

1. **Find out what D: is.** Run `Get-PhysicalDisk | Select FriendlyName, MediaType, Size` and `Get-Partition -DriveLetter D | Get-Disk`. If D: is a partition on the same SSD as C:, speed is the same as C:. If D: is a **hard disk or a USB drive**, keep the models (`ollama`) and the databases on an SSD instead, because loading a model from a slow disk takes far longer. Code can stay on D:.
2. **Never inside OneDrive, Desktop, Documents or Downloads.** They can sync to the cloud, which breaks your privacy rule.
3. **Short paths without spaces.** `D:\SKYLAR` is good.
4. **Encrypt D:.** Use BitLocker if your Windows edition has it (Pro and up), or Device Encryption where available. Private data must not sit on an unencrypted disk.
5. Optional speed tip: if installs are slow, exclude only `.venv` and `node_modules` from Windows Defender real-time scanning. Never exclude the whole drive.

Space budget (approximate):

| Item | Space |
|---|---|
| Chat, speech and voice models | 10 to 20 GB |
| Databases, graph, vault, backups (first year) | 5 to 30 GB |
| Public security datasets for SentinelMind | 50 to 150 GB |
| Repos, dependencies, build output | 5 to 10 GB |

Disk space is not your limit. **RAM is.** The data-store plan (Section 18) is built around that.

### 4.4 Workspace layout

```
D:\SKYLAR\                              the monorepo (one Git repository)
  idea.md                               this document (the only file in idea/)
  AGENTS.md  README.md  LICENSE  Makefile  pyproject.toml  uv.lock
  .env.example  .gitattributes  .gitignore  .pre-commit-config.yaml
  apps\
    api\                                FastAPI service (skylar_api/, migrations/)
    web\                                React + TypeScript page (src/, e2e/)
  packages\                             core, llm, tools, memory, voice, research, agents
  modules\                              optional isolated sub-modules (sentinelmind: spec only)
  agents\  skills\                      markdown definitions loaded at runtime
  prompts\                              versioned prompt files
  scripts\                              task runner, benchmarks, OpenAPI export, evaluation
  tests\                                tests across packages, plus the untrusted fixtures
  docs\                                 benchmarks, environment, reference notes
  reference\                            read-only clones (git-ignored)
  data\  workspace\  voices\            local state (git-ignored)

D:\SkylarData\                          private, never in Git
  vault\  db\  stores\  graph\  audio\  logs\  backups\  models\  ollama\

D:\Datasets\                            public datasets only
```

The real repository tree, with what each file does, is Section 15.2.

The backend finds the data folder through one setting, `SKYLAR_HOME` (set to `D:\SkylarData`).

### 4.5 RAM discipline

Only some models can be loaded at once. SKYLAR needs a **model manager** that loads a model when needed and unloads it when idle.

| Component | Typical RAM | Notes |
|---|---|---|
| Voice activity detection (Silero) | about 10 MB | Always on |
| Wake word (openWakeWord) | about 10 MB | Always on |
| Speech to text, Whisper base or small (int8) | 0.3 to 0.6 GB | Load when awake |
| Chat model, 1B to 2B (4-bit) | 1.0 to 2.5 GB | One at a time |
| Chat model, 3B to 4B (4-bit) | 2.5 to 4 GB | Only if RAM is free |
| Text to speech, Piper voice | about 0.2 GB | Load when speaking |
| Embedding model (small) | 0.1 to 0.3 GB | Load for indexing |
| Backend and frontend | 0.5 to 1 GB | Always on |

With about 4 GB free, run the **small tier**: 1B to 2B chat model, Whisper base, Kokoro. Move up a tier only after you free more RAM.

Ollama settings that protect RAM:

```
OLLAMA_MAX_LOADED_MODELS=1
OLLAMA_NUM_PARALLEL=1
OLLAMA_KEEP_ALIVE=2m
OLLAMA_MODELS=D:\SkylarData\ollama
```

**Speed expectation (measure it yourself).** On 4 CPU cores, small 4-bit models usually produce only a handful of tokens per second, and bigger prompts take noticeably longer to process. That is why the design keeps prompts short (Section 5) and starts speaking as soon as the first sentence is ready (Section 6).

---

## 5. Tokens, and the graph-first architecture that saves them

### 5.1 What are tokens?

A **token** is a small piece of text the model reads or writes: a short word, part of a word, a number or a punctuation mark. In English, roughly **100 tokens is about 75 words**, or about 4 characters per token. Code and non-English text use more tokens per word.

A model has a **context window**: the maximum tokens it can handle at once (your prompt, memory, history and its reply together).

### 5.2 Why tokens matter even though local models are free

Cloud services charge per token. You will not use them, so you will never pay for tokens. But tokens still cost you **time and memory**:

| Cost | Why |
|---|---|
| Time to first word | The model must read the whole prompt first. On a CPU, a 2,000-token prompt can take many seconds |
| Speed of the reply | Each output token takes a fixed slice of CPU time |
| RAM | The model's working memory (the KV cache) grows with every token in the context |
| Quality | Stuffing the prompt with irrelevant text makes small models worse, not better |

So **token economy = speed economy = quality economy**. Your plan to avoid reading all your data every time is exactly right.

### 5.3 Token budget for one spoken turn (default)

| Part | Tokens (target) |
|---|---|
| System prompt and persona (short) | 200 to 300 |
| Graph context (the relevant mini-map) | 400 to 800 |
| Recent conversation (rolling summary + last turns) | 300 to 500 |
| Tool results (only what is needed) | 0 to 300 |
| **Reply** (voice answers are short) | 100 to 250 |
| **Total** | about 1,000 to 2,000 |

These are limits that code enforces, not wishes. Anything over budget is trimmed or summarised before it reaches the model.

### 5.4 Ways to minimise tokens

1. **Graph first, text last.** Find the right nodes in the graph, then read only the few text snippets that matter (Section 5.5).
2. **Do not use the language model when plain code will do.** Dates, sums, filters, searches, file operations and spreadsheet maths run as code or SQL. The model only explains the result.
3. **Let the source do the filtering.** Gmail search, Sheets ranges and SQL queries filter on the server or file, so thousands of rows never reach the model.
4. **Code as analysis.** For data questions, the model writes a short script, SKYLAR runs it, and the model reads only the small result.
5. **Short fixed system prompt.** Keep persona and rules compact. Load extra instructions only when a skill needs them.
6. **Rolling summaries.** Replace old turns with a brief summary and keep only the last few turns verbatim.
7. **Hierarchical summaries.** Each document, thread and topic gets a stored summary. Answer from summaries first and open the full text only on request.
8. **Cache everything.** Hash every file. Re-process only what changed. Cache embeddings, summaries, search results and answers to repeated questions.
9. **Route by difficulty.** Small talk goes to a tiny model. Only hard questions use the larger model.
10. **Cap output length.** Voice replies are short. Long answers go to the screen, with a spoken summary.
11. **Structured data, not prose.** Store facts as small records (JSON or graph edges). Do not paste raw emails or pages into prompts.
12. **Do heavy work when idle.** Build graph summaries and consolidations while you are away, not while you are talking.
13. **Measure.** Log tokens used per turn and per feature, and show them in the dashboard. You cannot reduce what you do not measure.
14. **Compress at the model boundary, not only in the text.** A shorter prompt, a reused KV cache (prefix caching), a smaller weight format (quantisation) and a shorter reply are four different savings that multiply badly if you assume they add up. Section 22.4 is the track; `modules/sentinelmind/research.md` Part VII is the evidence.

### 5.5 The graph-first design ("Skylar Graph")

**What Graphify does (as described on its public pages).** It turns a folder of code, documents, images or audio into a **knowledge graph** in two passes. Pass 1 is deterministic (for code, a syntax-tree pass that needs no language model). Pass 2 uses a model for concepts and relationships that rules cannot find. The graph is kept in NetworkX, grouped into communities with Leiden clustering (which uses graph structure, not embeddings), and saved as `graph.json`, a one-page `GRAPH_REPORT.md` (main hubs, communities, surprising links), and a hash cache so only changed files are re-processed. Questions are answered by pulling a **small subgraph** under a token budget, not by reading raw files. It can also run as an MCP server with calls such as `query_graph`, `get_node`, `get_neighbors` and `shortest_path`. Its authors report about 71.5 times fewer tokens per query on their own mixed test set. That is their number, not mine, so treat it as "large savings" until you measure your own.

**What SKYLAR does with the same idea.**

1. **The graph holds structure and pointers, not copies of everything.** Each node is small: a label, a type, a short summary, a hash and a pointer to the original (Gmail thread ID, Sheet and range, file path, URL).
2. **Raw data stays at its source.** SKYLAR fetches the original only when the answer needs it.
3. **Meaning comes from links.** Related things are connected by edges, so SKYLAR can follow a path (person, thread, deadline, task) instead of searching everything.

Node types: Person, Organisation, Email thread, Document, Sheet, Task, Event, Topic or Concept, Skill (a skill SKYLAR has), App, Course or Subject, Learner skill (how well you know a concept), Conversation topic, Source (web page or dataset with licence).

Edge types: mentions, part_of, derived_from, related_to, depends_on (prerequisite), scheduled_for, practised, answered_by, same_as, contradicts, supersedes.

Every node and edge stores: source, confidence, created and updated time, `untrusted` flag (true for web and email content), and who or what created it.

**Storage (no Docker, no server):**

| Item | Choice |
|---|---|
| Graph tables | SQLite: `nodes`, `edges`, `summaries`, `communities`, `provenance` |
| In-memory graph | NetworkX for traversals and Leiden clustering (igraph if it grows) |
| Vector search | Small index (for example `sqlite-vec` or `hnswlib`) over **node summaries only** |
| Analytics | DuckDB or pandas for tables and Sheets data |
| Encryption | Inside the vault folder (Section 13) |

**Ingestion (cheap first):**

1. **Deterministic extraction (no language model).** Parse structure: email headers, Sheet columns, document headings, calendar events, code syntax, file metadata. Use regex plus small non-LLM extractors (spaCy, GLiNER zero-shot entity recognition) to find people, dates, organisations and topics.
2. **Hash and cache.** Skip anything unchanged.
3. **Optional model enrichment, with a budget.** Use the small LLM only for ambiguous items. Cap tokens per run. Cache the result.
4. **Cluster and summarise.** Group nodes into communities and write one short summary per community.
5. **Write the map.** Generate a one-page `GRAPH_MAP.md` (main hubs, communities, recent changes), about 1,000 tokens, used to orient every conversation.

**Query (what happens when you ask something):**

1. A tiny intent router decides: chat only, graph lookup, live app lookup, analysis, or tutor.
2. Seed nodes are found by keyword and by the vector index over summaries.
3. The graph expands 1 to 2 hops around the seeds, scored by relevance and recency, capped at the token budget.
4. Only the needed snippets are opened through the stored pointers.
5. The model answers from that small bundle and **cites the nodes it used**.
6. New facts become **proposals** (Section 9.5), not silent edits.

**Live apps.** For "find the email about my placement drive", SKYLAR uses Gmail's own search (server-side, free in tokens), adds the top hits to the graph as nodes, and reads only those.

### 5.6 What this saves

| Task | Naive approach | SKYLAR approach |
|---|---|---|
| "What is due this week?" | Read all tasks, mails and sheets | Query calendar and task nodes, read 5 to 10 small records |
| "Summarise my project X" | Load every document | Read the community summary, open 2 or 3 nodes |
| "Average of column C in my sheet" | Paste the sheet | Run a one-line calculation on the sheet, read the number |
| "Explain topic Y again" | Re-read all notes | Follow Y's prerequisite edges and your learner-skill node |

### 5.7 Using Graphify itself

You can run Graphify on your **own code repositories** so a coding assistant reads a graph map instead of every file. Its deterministic code pass needs no model. Its semantic pass depends on the assistant it runs inside, and Freebuff was not in the list of supported platforms I saw *(verify)*. Clone it into `reference/graphify` first, read its code for ideas, and decide later.

---

---

## Post-Part-10 scope reconciliation update (17 December 2026)

This section adds the current documented scope. It does not remove or replace the original text above.

### Hardware and resource constraints

- The project remains CPU-first.
- The documented machine has 2 cores, 4 threads, 15.87 GB RAM, and Intel HD 620 graphics.
- There is no CUDA GPU.
- Mandatory infrastructure cost remains zero.
- Heavy workloads run one at a time.
- Module resource classes are documented in `docs/architecture/MODULE_HARDWARE_FEASIBILITY.md`.

### Token and context governance

- Token economy remains a core constraint.
- E03 owns runtime model and provider routing.
- M01 is proposed for LLM optimisation experiments.
- M11 is proposed for LLM benchmarking.
- Local models remain the default. Cloud mode stays optional and default-off.

### Resource ownership

- E04 owns memory records.
- E05 owns document chunks and citations.
- M03 adds adaptive memory and graph indexes.
- M04 adds multimodal indexes.
- Module data isolation is a required architecture rule.
