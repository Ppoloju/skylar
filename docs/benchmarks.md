# Local model benchmarks

Measured on this machine on 20 November 2026, so the router defaults in Phase 3
are chosen from numbers instead of guesses. The script that produced them is
`scripts/bench.py`; run it again after any hardware or Ollama change.

## Machine

| Item | Value |
|---|---|
| CPU | Intel64 Family 6 Model 142 Stepping 9 |
| GPU | none found (`nvidia-smi` is not installed), so every number below is CPU inference |
| RAM | 16 GB total |
| OS | Windows, native (ADR-009) |
| Ollama | 0.40.16 |
| Python | 3.12.13 through `uv` |

## Method

- One fixed prompt: *"Explain in three short sentences how a local language model turns a prompt into text."*
- `num_predict` capped at 160 tokens, `temperature` 0.2, two runs, median reported.
- First token is the time until the first streamed content chunk arrived.
- Speed is Ollama's own `eval_count / eval_duration`, so it excludes prompt processing.
- Each model is unloaded before and after its run. Memory is the growth in the working set of
  `llama-server` plus `ollama` processes, polled every 200 ms while the model generated.
- Reproduce with `uv run python scripts/bench.py`, or memory only with
  `BENCH_MEMORY_ONLY=1 uv run python scripts/bench.py`.

## Results

| Model | First token | Speed | 160 tokens | Memory added |
|---|---|---|---|---|
| `llama3.2:1b` | 0.47 s | 12.1 tok/s | 8.6 s | 1.4 GB |
| `gemma3n:latest` | 1.66 s | 4.3 tok/s | 18.1 s | 7.3 GB |
| `qwen2.5-coder:7b` | 1.44 s | 3.6 tok/s | 24.7 s | 4.8 GB |
| `codegemma:latest` | 2.48 s | 2.9 tok/s | 19.3 s | 6.6 GB |

Embeddings: `nomic-embed-text` embedded 20 short notes in 2.1 to 4.0 s across two runs,
which is **5.0 to 9.5 embeddings per second**. Exact figures move between runs because the
machine is also running the editor and browser.

## What this means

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

## Chosen defaults

| Setting | Value | Reason |
|---|---|---|
| `OLLAMA_MODEL` (chat) | `llama3.2:1b` | Fastest first token and highest throughput measured |
| Quality model | `gemma3n:latest` | Best answers of the four, at about a third of the speed |
| Embedding model | `nomic-embed-text` | 274 MB, 5 to 9 embeddings per second |
| Concurrent large models | 1 | 16 GB of RAM cannot hold two |
