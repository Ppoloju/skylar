# Benchmark inventory and index

**Status:** Inventory of all benchmark source files found in the repository. Raw data stays in `idea/benchmarks/`; this index describes, links and qualifies each file. No results were modified or promoted beyond their evidence.
**Source documents:** [`idea/benchmarks/README.md`](../../idea/benchmarks/README.md) (methodology), [`idea/part-10-appendices-g-m.md`](../../idea/part-10-appendices-g-m.md) Appendix L (published numbers), [`setup/environment.md`](../../setup/environment.md).
**Date:** 2026-12-16

---

## 1. Methodology (from `idea/benchmarks/README.md`)

- Machine: Intel i3-7100U, no GPU, 16 GB RAM, Windows native, Ollama, Q4_K_M quantisation.
- T1: fixed prompt set, llama3.2:1b, multiple runs per prompt shape.
- T2: prefill/TTFT curve at 300/1000/2000 asked tokens for llama3.2:3b and qwen2.5-coder:7b.
- Agent eval: 12 fixed requests through the coordinator, comparing llama3.2:1b vs 3b.
- Long-prompt: rule-adherence vs prompt length and rule placement on llama3.2:1b.
- Model compare: 10-question accuracy + latency, 1b vs 3b.

Reproducibility: scripts exist in `backend/scripts/` (`model_compare.py`, `eval_memory.py` — untracked user work) and benchmark files record `machine`, `model`, `base_url`, timestamps. Runs are reproducible in method but results are point-in-time on this hardware.

## 2. File inventory

| File | Evaluates | Cases/metrics | Date (file content) | Git state | Status & limitations |
|---|---|---|---|---|---|
| `token_bench_t1.json` | llama3.2:1b | 6 prompt shapes × 3 runs: tokens_in/out, TTFT, tok/s, peak MB, spreads | n/a (no timestamp key) | tracked | Complete; consistent ~4–10 s TTFT, 9–11 tok/s, ~1.5 GB peak |
| `t2_curve.json` | llama3.2:3b, qwen2.5-coder:7b | 3 input sizes each: load/prefill/TTFT, ms_per_1k, tok/s, peak_mb | n/a | tracked | Complete; prefill scales ~linearly; 3b TTFT 26–102 s, 7b 54–238 s at these sizes |
| `agent_eval_llama3.2_1b.json` | llama3.2:1b | 12 requests: routing acc 0.583 (7/12), rule 7/7, model 0/5, source-use 0.0, unsupported-claims 0.217 | 2026-12-16 | **modified, uncommitted** | Complete data; working-tree version preserved; small-n, single machine |
| `agent_eval_llama3.2_3b.json` | llama3.2:3b | Same 12 requests: routing acc 0.75 (9/12), rule 6/7, model 3/5, source-use 0.8, unsupported 0.188 | 2026-12-12 | tracked | Complete; one case timeout 75,293 s — outlier; experimental |
| `long_prompt_llama3.2_1b.json` | llama3.2:1b | 5 cases: rule-kept vs prompt length/placement | 2026-12-13 | tracked | Complete; rule adherence degrades with length/placement — small-n experimental |
| `model_compare.json` | llama3.2:1b vs 3b | 10 questions accuracy + latency: 1b 6/10 (0.6), 3b 10/10 (1.0) | n/a | **untracked, uncommitted** | Complete; new user work — preserved; do not treat as verified until committed/reviewed |

## 3. Cross-reference to published numbers

`idea/part-10-appendices-g-m.md` Appendix L publishes the headline figures (llama3.2:1b 0.47 s TTFT / 12.1 tok/s; 3b ~5.5 tok/s; voice benchmarks; 12/12 retrieval). Those published numbers are the citable claims; the JSON files are the underlying evidence. Where a JSON is uncommitted or experimental, Appendix L remains the curated source — do not cite raw JSON metrics as verified performance claims without noting their evidence level.

## 4. Gaps and cautions

- `model_compare.json` and the `agent_eval_llama3.2_1b.json` modification are **uncommitted user work** — preserved; their git status is recorded in the consolidation plan.
- No GPU, multi-machine or statistical-significance runs exist; all results are single-machine, small-n, Q4_K_M.
- The 3b agent-eval timeout (75,293 s ≈ 20.9 h) is recorded as data, not smoothed over.
- No benchmark file was edited, moved or deleted by Part 5.

## 5. Related

- Methodology detail: `idea/benchmarks/README.md`
- Published numbers: `idea/part-10-appendices-g-m.md` Appendix L; `setup/environment.md`
- LLM optimisation research using these measurements: `docs/research/llm-optimisation/README.md`
- Evaluation module boundary (E08/M02/M11): `docs/architecture/MODULE_DEPENDENCY_MATRIX.md`
