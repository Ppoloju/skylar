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

## Phase 6: voice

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

## Document retrieval, Phase 7.9

`scripts/eval_retrieval.py` ingests `scripts/eval/corpus/` (six short text documents) and asks
the 12 questions in `scripts/eval/questions.json`, counting a hit when the answer document is
among the top four passages. The target, recorded before the measurement, is 80%.

| Embedder | Questions | Target | Score |
|---|---|---|---|
| `HashingEmbedder` (offline, deterministic) | 12 | 80% | 12/12, 100% |
| Ollama `nomic-embed-text` (768 dimensions) | 12 | 80% | 12/12, 100% |

Commands, both run on 25 Nov 2026 on this machine:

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
