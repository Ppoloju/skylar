# Can SKYLAR be an agentic AI that links all your apps?

**Yes — as a system. No — as a model you train from scratch.** Those are two
different things, and mixing them up is the reason this question keeps feeling
impossible.

- An **agentic system** is a model plus tools, permissions, memory and a loop.
  It can read Gmail, fill a sheet, rename files, run a script and report back.
  That is buildable here, and most of it is already planned in Phases 8–10.
- A **generative model** is the weights. Training one from zero needs a
  datacentre. This laptop cannot do it, and no free tier can either.

## Why training a model from scratch is not possible

The compute for pretraining is roughly `6 × parameters × tokens` floating-point
operations. At 20 tokens per parameter:

| Model | Tokens | FLOPs | On a free T4 (~20 TFLOP/s effective) |
|---|---|---|---|
| 125M | 2.5B | 1.9e18 | ~26 GPU-hours |
| 1B | 20B | 1.2e20 | **~1,700 GPU-hours** (≈ 13 months at 30 h/week) |
| 7B | 140B | 5.9e21 | ~82,000 GPU-hours |

Then add the parts that are not compute: trillions of tokens of clean data, a
tokenizer, evaluation harnesses, and dozens of runs because the first one always
fails. This laptop contributes **0** GPU-hours to any of it — it has no CUDA GPU
at all.

Even a 1B model is out of reach on 30 free hours a week. A 7B model is out by
three orders of magnitude. Anyone claiming otherwise is describing fine-tuning,
not pretraining.

## What is possible, and why it already covers the goal

The goal is *"one assistant that drives all my automation and applications"*.
That is an orchestration problem, not a weights problem:

```
                    ┌──────────────────────────────┐
   voice / text ───▶│  SKYLAR core (FastAPI)       │
                    │  router → model → tools      │
                    └───────┬──────────────┬───────┘
                            │              │
              ┌─────────────▼───┐   ┌──────▼──────────────┐
              │ local model     │   │ permission gate     │
              │ llama3.2:1b/3b  │   │ + audit log + ask   │
              └─────────────────┘   └──────┬──────────────┘
                                           │
        ┌──────────────┬───────────────┬───┴──────────┬───────────────┐
        ▼              ▼               ▼              ▼               ▼
   files/scripts   Google APIs     MCP servers    web research    task board
   (workspace)     (OAuth)         (apps)         (Phase 8)       (Phase 10)
```

Three layers, each with a different answer:

| Layer | What it is | Can it be built here? |
|---|---|---|
| Brain | The model that decides what to do next | **Use**, do not train: `llama3.2:1b` for speed, `3b` for quality |
| Hands | Tools: files, shell, HTTP, Google, MCP servers | **Yes**, Phases 9–10 |
| Memory | Graph-first store of what matters, with scopes | **Yes**, Phase 7 (already built) |

## Linking the applications: the four routes

Try them in this order. Each one is cheaper and safer than the next.

| Route | Covers | Cost | Verdict |
|---|---|---|---|
| **MCP servers** (Model Context Protocol) | A growing set of apps: files, Git, browsers, databases, notes, calendars, and community servers for many SaaS products | Free, local process | **The default.** One protocol, many tools, no bespoke code per app |
| **Official APIs with OAuth** | Gmail, Calendar, Drive, Docs, Sheets, Tasks | Free within quota | **For Google.** Read-only scopes first; write actions behind approval |
| **n8n (self-hosted)** | Glue between apps that have no API client: webhooks, schedules, retries | Free, self-hosted (fair-code licence) | **As the automation runner**, called *by* SKYLAR, not instead of it |
| **Browser automation** | Sites with no API | Free but brittle | Last resort, and only after Phase 11 |

Why not "one model that knows every app"? Because app credentials, rate limits,
scopes and failures are engineering, not intelligence. A 1B model that emits a
correct tool call is enough; the connector does the rest.

## What you can train, and what it buys

Fine-tuning is worth it for **format and behaviour**, not knowledge:

| Fine-tune | Data | Effect |
|---|---|---|
| Tool-call JSON for SKYLAR's tool schema | 1–3k generated examples | Removes malformed calls, the biggest failure of small models |
| Ask/Assist style and refusals | 1–2k curated dialogues | Consistent persona and safer edges |
| Router classification (chat vs research vs tool) | A few thousand labelled prompts | Faster routing without a second model call |

All three fit on a free T4 as QLoRA on a 1B–3B base, in a few hours per run.
That is the honest version of "build my own model".

## Why it is still hard on this laptop (and the mitigations)

| Problem | Measured reality | Mitigation already in the design |
|---|---|---|
| Every agent step re-sends the context | 1k prompt ≈ 48 s prefill on `3b` | Graph-first memory, 600–900 token budgets, 1B router, summarised history |
| A loop multiplies the latency | 5 steps × 30 s = 2.5 minutes | Step limits, small tools, stream progress, stop button |
| One model in RAM | Two large models returned HTTP 500 | One loaded model, 1B for the loop |
| Small models call tools badly | Syntax errors, wrong arguments | Permission gate rejects invalid calls; fine-tune the format on a free GPU |
| Injection through apps and web pages | A page can ask for a tool call | `UntrustedText` type, tools never triggered by retrieved text (Phase 8.4) |

## The path, in phases

1. **Phase 8 — research.** Search, fetch, extract, cite. Proves the untrusted-data
   fence on real pages.
2. **Phase 9 — one agent loop.** Five allow-listed tools, workspace-only file
   access, approvals in the UI, audit log. This is the agentic core.
3. **First connector: Google, read-only.** Gmail search and Calendar read, OAuth
   tokens on disk, no writes without approval.
4. **MCP bridge.** SKYLAR starts MCP servers as child processes and registers
   their tools in the same registry, so one gate and one audit log cover them all.
5. **Phase 10 — small agents.** Research, Document and Notes agents on a task
   board with scoped shared memory.
6. **n8n, optional.** For scheduled and multi-app workflows SKYLAR does not run
   itself. It stays a tool the agent calls.
7. **After Phase 11 — fine-tune the tool-call format** on Kaggle, measure it
   against the same prompts, keep it only if it wins.

## The short verdict

| Question | Answer |
|---|---|
| Can I train a generative model from scratch? | **No.** ~1,700 GPU-hours for the smallest useful size |
| Can I fine-tune a small model to be good at my tasks? | **Yes.** Free T4, a few hours per run, public data only |
| Can I build an agent that links all my apps? | **Yes.** Phases 9–10 plus MCP and Google OAuth |
| Can it run entirely free and private? | **Yes**, with the laptop as the brain and free GPUs only for training |
| Can a free GPU host it? | **No**, and it does not need to |

The limiting factor is not the model. It is the connector work, the permission
design and the testing — which is exactly what the phase plan already spends its
time on.
