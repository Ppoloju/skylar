# Raw measurements

The numbers in Part 10 (Appendix L) come from these files. They are kept so a
claim can be checked against the run that produced it, instead of being retyped
into prose.

| File | Produced by | What it holds |
|---|---|---|
| `token_bench_t1.json` | `backend/scripts/token_bench.py` | T1: `llama3.2:1b`, four prompt shapes, three runs each, with TTFT, tok/s, peak RAM and spread between runs |
| `t2_curve.json` | `backend/scripts/prompt_curve.py` | T2: `llama3.2:3b` and `qwen2.5-coder:7b` at 300, 1,000 and 2,000 input tokens, with load, prefill, TTFT, ms per 1k tokens and peak RAM |

Both were produced on **this laptop** (Intel i3-7100U, no GPU, 16 GB RAM) through
Ollama, Q4_K_M quantisation. Any run on different hardware or a different Ollama
version is a new measurement, not a recheck of these.

Reproduce:

```bash
cd backend
uv run python scripts/token_bench.py
uv run python scripts/prompt_curve.py
```

The scripts write to `backend/data/` by default; that folder is git-ignored, so
copy a result here only when a document quotes it.
