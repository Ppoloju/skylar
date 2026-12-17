# Token efficiency and LLM optimisation (Branch F)

Access date: **2026-12-16**. Status: research complete with an experiment plan. This builds on SKYLAR's existing token-efficiency track (Part 8, Section 22.4 and Part 10, Appendix L) and proposed M01. No new benchmark was run in Part 3.

## 1. Existing SKYLAR measurements that constrain the design

From `setup/environment.md` and the existing benchmark notes:

- Laptop: Intel i3-7100U, 2 cores/4 threads, 16 GB RAM, Intel HD 620, no CUDA, Windows 11.
- `llama3.2:1b` Q4 is the only comfortable chat default: about 0.47 s first token and 12.1 tok/s on measured prompts.
- `llama3.2:3b` is around 5.5 tok/s. A 1,000-token prompt cost about 48 s of prefill before the first token in the measured prompt curve.
- `qwen2.5-coder:7b` is batch/one-shot only (3.6 tok/s, very slow prefill).
- One loaded model at a time; no local training/fine-tuning.

**Implication:** on this laptop, prompt size is a latency budget. M01 exists to measure and reduce context/token cost without hiding quality loss.

## 2. Ownership boundary

| Module | Owns | Does not own |
|---|---|---|
| E03 `skylar-module-llm` | Runtime provider/router, active model selection, timeout/fallback/budget enforcement, embedding runtime | Research experiments, public leaderboards, regression suite ownership |
| M01 `skylar-module-llm-optimisation` | Quantisation/compression experiments, token accounting, context-policy experiments, hardware-aware recommendations, benchmark reports | Replacing E03 runtime or applying policies without review |
| E08 `skylar-module-evaluation` | SKYLAR's own regression suites and runner (agent, memory, retrieval, voice, prompt/token checks) | Public model leaderboard |
| M11 `skylar-module-llm-benchmarking` | Versioned public/synthetic prompt and model comparison suites | SKYLAR internal regression gates |

Flow: M01 runs experiments and produces a recommendation. The user/central policy approves it. E03 may implement the approved routing or token policy. E08 verifies no SKYLAR regression. M11 can supply public benchmark datasets. No module silently changes another module's model route.

## 3. Research findings

### Tokenisation and cost accounting

- Token counts depend on the tokenizer; the same text has different counts across model families. Use the target model's tokenizer/counting path.
- In agent loops, history and tool output often dominate input tokens. A token ledger by segment (system, tools, retrieved context, history, tool results, user message) is more useful than a single total.
- Provider pricing details change. Anthropic's cache pricing was 1.25× write (5-min) / 2× write (1-hour) and 0.1× read at access date. Cached tokens are a subset of input tokens, not additive. Re-measure and do not hard-code prices.

Sources:
- Anthropic token counting: https://platform.claude.com/docs/en/build-with-claude/token-counting
- OpenAI token counting: https://developers.openai.com/api/docs/guides/token-counting
- Anthropic pricing: https://platform.claude.com/docs/en/about-claude/pricing
- OpenRouter usage accounting: https://openrouter.ai/docs/cookbook/administration/usage-accounting

### Context compression and summarisation

- LLMLingua and LLMLingua-2 report large compression ratios, but a later systematic study found end-to-end speed-up only in a limited window; outside it, the compressor's own cost cancels the gain.
- Token-level compression can hurt reranking, recall, many-shot examples and numeric precision.
- Safer production pattern: **compaction** — summarise history near a threshold while preserving decisions, open bugs, file paths and source IDs. Offload large tool outputs to retrievable storage.
- Long context degrades with position and length, so smaller, well-selected context can be better even if the window is large.

Sources:
- LLMLingua: https://aclanthology.org/anthology-files/anthology-files/anthology-files/pdf/emnlp/2023.emnlp-main.825.pdf
- LLMLingua-2: https://aclanthology.org/2024.findings-acl.57.pdf
- Prompt Compression in the Wild: https://arxiv.org/html/2604.02985
- Gist-token failure study: https://aclanthology.org/2025.acl-long.241
- Anthropic context engineering: https://anthropic.com/engineering/effective-context-engineering-for-ai-agents

### Retrieval-based context selection

- Adaptive-k can cut tokens substantially while keeping recall on some QA tasks.
- Hybrid fusion can hurt if one retriever is stronger; measure before changing RRF.
- Reranking is strong but expensive. On the laptop, rerank only a small top-N or only for difficult queries.

Sources:
- Adaptive-k: https://aclanthology.org/2025.emnlp-main.1017.pdf
- Fusion study: http://ieeexplore.ieee.org/document/11738423
- Reranking interaction budget: http://ieeexplore.ieee.org/document/11745966

### Model routing

- Hybrid LLM routing and BEST-Route report meaningful large-model call or cost reductions at similar quality.
- Unified evaluation found many routers indistinguishable from each other and not always better than the best single model. Quality estimation is the hard part.
- For SKYLAR, `llama3.2:1b` vs `3b` vs cloud fallback is a small, measurable choice; routing rules must be evaluated on SKYLAR tasks.

Sources:
- HYBRID LLM: https://proceedings.iclr.cc/paper_files/paper/2024/file/b47d93c99fa22ac0b377578af0a1f63a-Paper-Conference.pdf
- BEST-Route: https://proceedings.mlr.press/v267/ding25d.html
- LLMRouterBench: https://aclanthology.org/2026.findings-acl.1881.pdf

### Quantisation and CPU choice

- Q4_K_M is a sensible GGUF default for larger models; Q3 can lose real accuracy.
- Small models (1–2B) degrade earlier at 4-bit than large models. Do not extrapolate 70B results to 1B.
- CPU-only is competitive for very small models (roughly ≤1.5B); larger models benefit from GPU.
- KV cache and prompt cache consume RAM. On 16 GB, one loaded model at a time stays mandatory.

Sources:
- Give Me BF16 or Give Me Death?: https://arxiv.org/html/2411.02355v4
- llama.cpp unified eval: https://arxiv.org/html/2601.14277
- Small-model quantisation study: https://www.ijcai.org/proceedings/2025/0902.pdf
- CPU vs GPU small model: https://arxiv.org/html/2505.06461

### Latency metrics and judge noise

- Define TTFT, TPOT, ITL and end-to-end latency with formulas. Tools disagree on definitions.
- Report distributions (p50/p95), not only means. Report goodput under a latency target if useful.
- LLM-as-judge is noisy: re-run and randomise order; up to 11 repeated trials can be needed to stabilise a verdict in one study. Calibrate against human labels and use paired cluster bootstrap intervals.

Sources:
- vLLM benchmark CLI: https://docs.vllm.ai/en/stable/benchmarking/cli/
- NVIDIA metrics: https://docs.nvidia.com/nim/benchmarking/llm/latest/metrics.html
- Adding Error Bars to Evals: https://arxiv.org/html/2411.00640
- Coin Flip Judge: https://aclanthology.org/2026.groundlm-1.64.pdf

## 4. M01 experiment plan

### Objective

Measure a cost–quality–latency frontier for SKYLAR-like tasks on the documented laptop, then recommend a default context/routing configuration. Do not claim improvement without a reproducible baseline and comparison.

### Hypotheses

| ID | Hypothesis | Falsified if |
|---|---|---|
| H1 | History + tool output dominate token use in multi-turn/agent runs | Token ledger shows user/retrieved tokens dominate across the fixture set |
| H2 | Retrieval selection + adaptive-k reduces input tokens at non-inferior task quality | Quality or citation correctness drops beyond the pre-declared margin |
| H3 | History compaction reduces tokens and latency without large recall loss | Recall of decisions/paths/facts drops beyond margin |
| H4 | Prompt compression of retrieved text pays for itself end-to-end only above a prompt-size threshold | Compressor latency cancels savings on target prompts |
| H5 | Cache-friendly stable prefix (system → tools → static docs → volatile turn) lowers TTFT/prefill on repeated calls | No measurable TTFT/prefill benefit |
| H6 | Small-model routing (cheap-first, escalate on low confidence) helps only for a subset and may fail to beat the best single model | No cost/quality win over best single local model on the fixture |
| H7 | Q4_K_M is a better default than Q3 on the local model; larger context can cost more than quantisation saves | Measured quality/latency does not support the default |

### Fixtures and data

- 150–300 tasks, all public or synthetic:
  - single-hop lookup;
  - multi-hop reasoning;
  - precise detail/numeric extraction;
  - long-history recall;
  - tool-required tasks;
  - unanswerable questions.
- Gold answer, gold evidence spans and a 0–2 rubric per item.
- 60–80 human-labelled items for judge calibration (or deterministic rule scoring where possible).
- Tiny deterministic fake provider for CI; optional local Ollama models (`llama3.2:1b`, `3b`) for experiments.
- No private chats, memories, documents or keys.

### Variables / arms

| Arm | Change vs baseline |
|---|---|
| A0 | Full available context, fixed default model, no new optimisation |
| A1 | Hybrid retrieval + selection + adaptive-k |
| A2 | A1 + compression of retrieved text only (2× and 3×), never system/tool schemas or numbers |
| A3 | A1 + history compaction at a fixed threshold (for example 70–85%), preserving decisions/paths/open items |
| A4 | A1/A3 + cheap-first routing with escalation |
| A5 | A1/A3 + local quantisation comparison (Q8_0 vs Q4_K_M vs Q3) |
| A6 | CPU-aware model choice (smaller model + more retrieval vs larger model + less) |

Run retrieval, compression and compaction as a factorial for the core arms. Every arm uses identical tasks and seeds.

### Metrics

Primary:
- task success (rubric threshold);
- input and output tokens per task, split by segment;
- end-to-end latency p50/p95 and TTFT p50/p95;
- peak RAM (where measurable);
- for local models, tokens/sec and compute time; for cloud-candidate comparisons, cost-equivalent using current prices.

Secondary:
- citation precision/recall and faithfulness;
- judge calibration agreement;
- escalation rate (routing);
- "missed evidence" split into retrieval miss vs context truncation vs compression loss.

### Reproducibility requirements

- Pin model name, digest/quantisation, tokenizer/counting method, prompt templates, dataset version and code commit.
- Use temperature 0 where supported; record all generation settings.
- Save raw prompts, outputs, per-segment token ledger, timings and errors with a run ID.
- Use fixed seeds; randomise judge order and use ≥3 judge samples; calibrate on human labels.
- Use paired comparisons on the same tasks with cluster bootstrap confidence intervals.
- Pre-register the non-inferiority margin before running. Suggested initial margin: −2 points task success, −3 points citation precision; adjust only before the run.
- Include compressor/reranker latency in compressed/reranked arms.

### Acceptance gate for M01 recommendation

- At least one configuration shows a clear token reduction (target ≥30–40%) with no quality or citation loss beyond the pre-registered margin.
- No arm regresses p95 end-to-end latency by more than a pre-declared bound (for example 10%).
- Report includes confidence intervals, judge calibration, exclusions and a "do not do" list.
- Default recommendation is usable by E03 and fits 16 GB CPU-only laptop.
- All tests run offline in fake mode; live-model runs are marked optional.

### Expected limitations

- Small sample, single machine and small local models limit generalisation.
- Synthetic tasks may not match real SKYLAR conversations.
- LLM judges are noisy and may bias results.
- Local inference is free in money but costs time/CPU; cloud cost comparisons are estimates.
- Compression and routing results from papers may not transfer.
- Quantisation quality depends heavily on model size and task; test the actual model.

## 5. Reference tooling findings

- `lm-evaluation-harness` (MIT) is useful for standard benchmarks but version changes can shift scores; pin version, model revision, seeds and prompts, and do not report `--limit` as a benchmark score.
- `OLMES` (Apache-2.0) shows declarative task/model/suite config and instance logs.
- `OpenJarvis` (Apache-2.0) treats latency/energy/cost/resource use as first-class metrics; adapt the idea, not the stack.
- `Opik`/`Langfuse`/`Phoenix` are observability tools; none is needed as a dependency for M01. M01 can emit OTel-compatible metrics and JSON/Markdown reports.

## 6. Recommendation

Approve M01 as a lightweight experiment and recommendation module with a JSON/Markdown report and optional local-model adapter. It must not become a new inference server or replace E03. Start with the token ledger and baseline measurements before adding any compressor or router.
