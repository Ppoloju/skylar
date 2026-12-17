# Raw measurements

The numbers in Part 10 (Appendix L) come from these files. They are kept so a
claim can be checked against the run that produced it, instead of being retyped
into prose.

| File | Produced by | What it holds |
|---|---|---|
| `token_bench_t1.json` | `backend/scripts/token_bench.py` | T1: `llama3.2:1b`, four prompt shapes, three runs each, with TTFT, tok/s, peak RAM and spread between runs |
| `t2_curve.json` | `backend/scripts/prompt_curve.py` | T2: `llama3.2:3b` and `qwen2.5-coder:7b` at 300, 1,000 and 2,000 input tokens, with load, prefill, TTFT, ms per 1k tokens and peak RAM |
| `agent_eval_llama3.2_1b.json` | `backend/scripts/eval_agents.py` | 12 requests through the coordinator, with the route, the tools opened, the citations and the unsupported claims per case |
| `agent_eval_llama3.2_3b.json` | `backend/scripts/eval_agents.py --model llama3.2:3b` | The same 12 requests, so the default model and the larger one can be compared |
| `long_prompt_llama3.2_1b.json` | `backend/scripts/long_prompt_check.py --model llama3.2:1b` | Five prompt shapes: rule at the start or the end, a buried code, with the answer, token count and time for each |
| `model_compare.json` | `backend/scripts/model_compare.py` | Small fixed question set run against named models: per-model accuracy, pass count and per-answer seconds |

All were produced on **this laptop** (Intel i3-7100U, no GPU, 16 GB RAM) through
Ollama, Q4_K_M quantisation. Any run on different hardware or a different Ollama
version is a new measurement, not a recheck of these.

Reproduce:

```bash
cd backend
uv run python scripts/token_bench.py
uv run python scripts/prompt_curve.py
uv run python scripts/eval_agents.py
uv run python scripts/eval_agents.py --model llama3.2:3b
uv run python scripts/long_prompt_check.py --model llama3.2:1b
uv run python scripts/model_compare.py --out ../idea/benchmarks/model_compare.json
```

The scripts write to `backend/data/` by default; that folder is git-ignored, so
copy a result here only when a document quotes it.
