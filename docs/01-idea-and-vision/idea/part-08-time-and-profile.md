# SKYLAR - Part 8 of 10: Time, technical profile and the token track

> Part 8 of 10 · Sections 21-22
> Index, status and how to read: [idea/README.md](README.md) · Previous: [Part 7](part-07-costs-data-tooling-risks.md) · Next: [Part 9](part-09-appendices-a-f.md)

---

What the work costs in hours, what you bring to it, and the T1-T6 token-efficiency track.

## 21. Time estimate with free tools

### 21.1 What I assumed

- "Generate" means **writing code, tests and docs with free AI coding tools** (Freebuff, the free tiers of Cursor and Antigravity, VS Code). Devin is probably paid, so I did not count on it *(verify)*.
- Freebuff is likely in **limited mode in your country**: weaker models and a daily session cap (the README says six one-hour sessions per day). So expect more review and rework than with the best paid tools.
- **Hours are your own focused hours**: prompting, reading what the tool wrote, testing, fixing, learning, drawing, and reading papers. Waiting (downloads, training runs) is not counted.
- You can already read and fix Python and basic web code.
- The ranges already include about **20 percent extra** for free-tool limits and rework.
- These are **rough, plus or minus about 40 percent**. I cannot see your speed. Section 21.8 shows how to correct the estimate after the first phases.

### 21.2 Where free AI helps, and where it does not

| Work | Speed-up | Why |
|---|---|---|
| Boilerplate, config, scaffolding, CRUD, tests, docs | Large (2 to 4 times) | Repetitive and well known |
| Frontend components, forms, API clients | Large (2 to 3 times) | Common patterns |
| Integrations (Google APIs, Playwright, Windows functions) | Medium (1.5 to 2 times) | Docs are public, but details break |
| Architecture and design decisions | Small (about 1 to 1.3 times) | You must decide and understand |
| Audio tuning, latency, echo, wake-word data | Little (about 1 to 1.2 times) | Needs your ears and measurements |
| Model training, evaluation sets, benchmarks | Small | Hardware time and careful data work |
| Security review and testing | Small | You must verify it yourself |
| Avatar art in Figma | None for drawing | AI can write the animation code |
| Reading papers (SentinelMind) | Small | AI summarises, you must verify |
| Debugging strange bugs | Medium | Good at hints, not at your machine |

### 21.3 Effort by phase (your hours, with free AI help)

The phases are the twelve in Section 16, with 2B and 6B. The last row covers the work that is designed here but deliberately sits outside the twelve phases (tutor, Google apps, skill learning, model laboratory, scheduler); it is what makes the total match the old estimate.

| Phase | Work | Hours (low to high) | Running total |
|---|---|---|---|
| 0 | Environment, tools, audits, decisions | 10 to 16 | 10 to 16 |
| 1 | Repository foundation and quality checks | 15 to 25 | 25 to 41 |
| 2 | Reference study (Paperclip, OpenJarvis) | 15 to 25 | 40 to 66 |
| 2B | Walking skeleton, hardware benchmark, ADRs | 15 to 25 | 55 to 91 |
| 3 | Core kernel (config, models, tools, audit, prompts) | 45 to 70 | 100 to 161 |
| 4 | Backend and chat API | 35 to 55 | 135 to 216 |
| 5 | Web interface | 45 to 70 | 180 to 286 |
| 6 | **Voice loop** (wake word, sleep, barge-in, latency) | 60 to 95 | **240 to 381** |
| 6B | Avatar (about 25 hours is hand art in Figma) | 40 to 65 | 280 to 446 |
| 7 | Shared memory and knowledge base | 45 to 70 | **325 to 516** |
| 8 | Web research and legal collection | 30 to 50 | 355 to 566 |
| 9 | Safe tools and the single agent loop | 40 to 60 | **395 to 626** |
| 10 | Small agents, task board and coordinator | 55 to 85 | **450 to 711** |
| 11 | Hardening, acceptance and the data-store lab | 55 to 85 | **505 to 796** |
| 12 | Other devices (PWA, phone, Android) | 45 to 70 | **550 to 866** |
| After 12 | Tutor, Google apps, skill learning, model lab, scheduler | 110 to 184 | **660 to 1,050** |
| | **SKYLAR total** | **about 660 to 1,050** | |

### 21.4 SentinelMind sub-module

| Phase | Work | Hours (low to high) |
|---|---|---|
| S1 | Research foundation (reading, gap analysis, proposal) | 40 to 60 |
| S2 | Data engineering | 30 to 50 |
| S3 | Model development | 60 to 100 |
| S4 | Intelligence and defence integration | 40 to 60 |
| S5 | Java platform and recovery | 60 to 90 |
| S6 | Evaluation and paper | 60 to 100 |
| | **SentinelMind total** | **about 290 to 460** |

Master project in total: **about 950 to 1,500 hours.**

### 21.5 Calendar time by hours per week

| Your hours per week | SKYLAR only | SentinelMind only | Both |
|---|---|---|---|
| 10 | 66 to 105 weeks (15 to 24 months) | 29 to 46 weeks (7 to 11 months) | 95 to 151 weeks (22 to 35 months) |
| 15 | 44 to 70 weeks (10 to 16 months) | 19 to 31 weeks (4.5 to 7 months) | 63 to 100 weeks (15 to 23 months) |
| **20** | **33 to 52 weeks (8 to 12 months)** | 15 to 23 weeks (3.5 to 5.5 months) | **48 to 75 weeks (11 to 17 months)** |
| 30 | 22 to 35 weeks (5 to 8 months) | 10 to 15 weeks (2.5 to 3.5 months) | 32 to 50 weeks (7.5 to 11.5 months) |
| 40 | 17 to 26 weeks (4 to 6 months) | 7 to 12 weeks (1.5 to 3 months) | 24 to 38 weeks (5.5 to 9 months) |

My earlier "8 to 10 months" for SKYLAR alone assumed about 20 to 25 hours a week, which matches this table.

### 21.6 Milestones at 20 hours per week (double the weeks at 10 hours)

| Milestone | After | Hours | Weeks at 20 h/week |
|---|---|---|---|
| M1: talking assistant you can use (chat, web page, voice) | Phase 6 | 240 to 381 | **12 to 19** |
| M2: it remembers (memory and documents) | Phase 7 | 325 to 516 | 16 to 26 |
| M3: it researches and acts with approval | Phase 9 | 395 to 626 | 20 to 31 |
| M4: small agents on a task board | Phase 10 | 450 to 711 | 22 to 36 |
| M5: security-hardened and accepted | Phase 11 | 505 to 796 | 25 to 40 |
| M6: usable from a phone | Phase 12 | 550 to 866 | 28 to 43 |
| Tutor, Google apps, skill learning, lab | After Phase 12 | 660 to 1,050 | 33 to 53 |
| SentinelMind module | S1 to S6 | +290 to 460 | +15 to 23 |

The first big win, **M1**, comes within about 3 to 4.5 months at 20 hours a week. Voice is the biggest single phase because audio problems are slow to fix.

### 21.7 What can slow you down

| Factor | Effect |
|---|---|
| Little free RAM (4.34 GB when measured) | Slower tests, tighter models. Free RAM first |
| Free-tool limits (Freebuff session cap, free-tier request caps) | Work in batches. Rotate tools. Plan prompts ahead |
| Wake-word quality | Several training and testing rounds |
| Windows audio quirks, echo, headphones vs speakers | Days of tuning |
| Google OAuth and policy details | A few hours of setup friction |
| Training runs on free Colab or Kaggle | Waiting time and session limits |
| Studies, exams, life | Your real hours per week will be lower than planned |
| Scope creep | The biggest risk. Use the gates |

**Planning rule:** use the **high** number, then add about 25 percent, for anything you promise to someone else.

### 21.8 Improve the estimate as you go

Log the hours you spend on each task in the progress ledger. After Gate 3, compute:

`ratio = hours actually spent on Phases 0 to 3 / estimated hours for Phases 0 to 3`

Multiply every remaining estimate by that ratio. Do it again after Gate 5 and Gate 10.

### 21.9 If you want it faster (scope cuts)

| Cut | Hours saved |
|---|---|
| Skip the lab data stores (Redis, Elasticsearch, MongoDB, Cassandra) | about 30 to 50 |
| Skip the tutor LoRA (T7) and pronunciation scorer (T10) at first | about 25 to 40 |
| Delay the avatar roaming and reactions | about 10 to 20 |
| SentinelMind: stop after S4 (no Java platform, no paper) | about 120 to 190 |
| Ship only M1 to M3 first | everything after Phase 9 (about 395 to 626) |
| Skip the container and cluster work | already removed: no containers (ADR-017) |

---

## 22. Your technical profile, and the token-efficiency track

### 22.1 What you brought to this plan

This list arrived after the plan was written. It changes no scope, but it changes two things:
what you can build yourself, and which research direction is yours rather than generic.

| Group | What you have | Where it lands in SKYLAR |
|---|---|---|
| ML and deep learning | Transformers from scratch, GPT-style decoder-only models, YOLOv8, ensembles, character-level LMs, automatic differentiation, neural networks | Phase 8 model laboratory; the three-speed router in Section 9.1; every token experiment in 22.4 |
| Model optimisation | PTQ, QAT, pruning, LoRA, PEFT, edge-AI optimisation | The quantised GGUF catalogue in Section 7.1; the small models in Section 8; Phase 11 hardening |
| ML engineering | Preprocessing, pipelines, feature engineering, evaluation, deployment, fraud detection, computer vision | SentinelMind M02 and M03 (Appendix A); experiment discipline everywhere, including `modules/sentinelmind/research.md` |
| Generative AI and LLMs | GPT architecture, multi-head attention, causal masking, BPE, transformer architecture, fine-tuning | The persona prompt (Section 9.4), the graph-first prompt assembly (Section 5.5), Lever 0 and Lever 1 in 22.4 |
| Edge AI and embedded | Raspberry Pi deployment, constrained hardware, lightweight models, assistants, edge inference | Section 12 (other devices), the local-first rule in Section 13.3, the CPU numbers in `modules/sentinelmind/research.md` section 39 |
| Cloud and DevOps | Docker, GitHub Actions, CI/CD, AWS, Linux, systemd | Phase 1 quality gates, Phase 11, the optional hosted pieces in Section 6.5 |
| Computer vision | YOLOv8s, object detection, safety-equipment detection, mosaic augmentation, mAP50 | Not in SKYLAR's core loop. It is your portfolio, and it is the closest thing you have to visual-token pruning (a different but related lever) |
| Programming | Python, PyTorch, Jupyter, Git and GitHub, ML APIs | Everything |

Two things are **not** on the list, and both decide the track below: **tokenizer work** and
**KV-cache work**. Neither is hard to start — a tokenizer retrain is a weekend, and a KV budget
is a flag in most serving stacks — but neither can be guessed at. That is what the experiments
in `modules/sentinelmind/research.md` Part VII are for.

What the profile rules **out** as a first project: training a model from scratch to beat a
quantised 7B on your laptop. You have the skills for it and not the compute. What it rules
**in**: measuring, compressing and serving small models well, which is where your optimisation
and edge background is worth more than raw GPU hours.

### 22.2 The focus you asked for, stated plainly

> Fewer words sent, fewer bytes moved, faster processing of each piece.

That is one goal with four separate levers. They are worth separating because each has its own
literature, its own failure mode, and its own measurement:

| Lever | Question it answers | One-line example |
|---|---|---|
| 0. Tokenizer | How many tokens does a word cost? | A larger vocabulary turns 130 tokens into 100 for the same sentence |
| 1. Context | How many tokens must be sent at all? | Send the graph sub-map instead of the documents; compress what remains |
| 2. Per-token cost | How much work per token? | Quantised weights, a smaller KV cache, fewer layers executed |
| 3. Output | How many tokens come back? | A shorter reply, a reasoning budget, a stop condition |

Section 5.4 already lists thirteen practical ways to send less. This section adds the
machine-side half, and `modules/sentinelmind/research.md` Part VII adds what the literature actually measured.

### 22.3 The one rule that governs all four levers

The savings are **not additive**, and the checked literature says so twice: a KV-sparsity
method that was fastest alone lost its gain when stacked with weight quantisation, and a
fixed-ratio token-pruning method that looked fine on general benchmarks collapsed on
document-heavy ones. So:

1. Measure each lever **alone** against the same baseline.
2. Measure the **combination**, in the order you will ship it.
3. Report `tokens per turn`, `time to first token`, `tokens per second` and `peak RAM`
   together. One number alone can always be made to look good.

### 22.4 The track: T1 to T6, beside Phase 8, not instead of it

Small, cheap, and each one ends in a number you can put in a table. Estimated **30 to 50
hours total**, which is deliberately not added to Section 21's phase table because it runs in
the idle hours of Phase 8 and Phase 11.

| # | What you do | What you get | Done when |
|---|---|---|---|
| T1 | Build the harness: one script that sends a fixed prompt set through a local model and records tokens in, tokens out, TTFT, tok/s and peak RAM | The only instrument that makes the rest meaningful | Three runs of the same prompt differ by under 10% |
| T2 | Baseline battery: one 3B and one 7B model at Q4_K_M, three prompt lengths (300, 1,000, 2,000 tokens) | A curve, not a single number | The curve is in the dashboard and in `idea/benchmarks/t2_curve.json` |
| T3 | A/B the context lever: raw prompt, graph sub-map only, graph plus prompt compression, graph plus summarisation | Which combination wins at **your** budget | One configuration wins on both quality and tok/s, and the loser is written down |
| T4 | Retrain a BPE tokenizer on your own corpus (code, notes, email) and measure tokens per document | Tokens per word for your actual data, not for English prose | The new tokenizer's token count is measured on 50 held-out documents |
| T5 | KV cache: run the smallest model you use with a capped cache at two budgets, on chat and on a reasoning task | Whether cache cutting is safe for your assistant | Accuracy and RAM recorded for both budgets |
| T6 | Output lever: reply-length caps, a reasoning budget, and structured output instead of prose | A shorter reply that is still correct | Quality scored blind on 20 questions |

What T1 to T6 deliberately do **not** include: training a tokenizer-merged model, or a
speculative decoder. Both are researched, both need more compute than the laptop has, and both
are written up as measurements to read rather than reproduce (`modules/sentinelmind/research.md` sections 38 and 39).

### 22.5 Where the detail lives

- **What was measured, by whom, on what hardware:** `modules/sentinelmind/research.md` sections 35 to 39.
- **What nobody in that check has measured, and which of those gaps you could fill:**
  `modules/sentinelmind/research.md` section 40. This is the honest candidate list for a paper of your own.
- **The experiment protocol with pass criteria:** `modules/sentinelmind/research.md` section 41.
- **The honest limits:** `modules/sentinelmind/research.md` section 42.

---

### Roadmap and readiness (17 December 2026)

#### Roadmap and readiness

- Part 10 status is `READY_WITH_EXPLICIT_PRECONDITIONS`.
- Part 11 status is `FINALIZED_WITH_FINDINGS_AND_COMMITTED`.
- Implementation is not authorised.
- Wave 0 is not established.
- D1-D10 were resolved on 18 December 2026; answers are in `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md` and in Part 6 under "Decisions resolved (18 December 2026)".
- Q1, Q13, Q14, Q16 and Q17 were resolved on 17 December 2026; Q2-Q12 and Q15 were resolved on 18 December 2026.

#### Time and capacity

- The project remains a low-cost, CPU-first project.
- Heavy workloads run one at a time.
- No implementation or repository creation is authorised.
- Future work must follow the approval gates and implementation governance.
