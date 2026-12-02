# Free online GPUs

**Short answer: yes, and you should — for training and batch jobs. No, for
running SKYLAR itself.** Every free GPU tier is a notebook or a serverless
function with a session limit. None of them will host an always-listening
assistant that owns your microphone and your files.

Limits checked against provider pages on **2 December 2026**. They change often;
the provider's own page wins over this table.

## The options that are actually free

| Service | GPU | Free allowance | Session limit | Use it for |
|---|---|---|---|---|
| **Kaggle Notebooks** | 2 × Tesla T4, 16 GB each | ~30 GPU hours a week (quota shown in your account) | 12 h per session; 20 GB saved working dir | **The main workhorse.** LoRA/QLoRA fine-tunes, dataset preparation, batch embeddings |
| **Google Colab (free)** | Usually one T4, 16 GB | Not published; availability varies | Up to 12 h; disconnects when idle | Quick experiments, not reproducible jobs |
| **Lightning AI (free)** | T4 / L4 / L40S / A100, pay-by-credit | Up to ~30 one-off credits (5 on sign-up, more with a card); 1 free Studio | Free Studio restarts every 4 h | A persistent small dev box; long interactive work |
| **Modal (Starter)** | T4 up to H100 | **$30 of compute a month**, renewed monthly | Per-call timeout, no notebook | Deploying an inference function or a batch job you call from code |
| **Hugging Face ZeroGPU** | RTX Pro 6000 class, shared slice | ~5 minutes a day for a free account | Per-request seconds | Demoing a model in a Space, not training |
| **Paperspace Gradient** | M4000, 8 GB | Free machine in public notebooks | 6 h sessions | A last resort; oldest GPU on the list |
| **SageMaker Studio Lab** | T4 | ~4 GPU hours per 24 h | 4 h sessions | Small, short experiments |
| **Google Cloud / Azure trials** | — | $300 / 90 days, $200 / 30 days | — | **Not useful:** the GCP trial excludes GPUs |

Rules that get accounts closed, so avoid them everywhere: crypto mining, port
scanning, using the GPU as a general remote desktop, reselling the compute, or
keeping a session alive with a script that fakes activity.

## What 30 GPU-hours a week on a T4 actually buys

| Job | Feasible on a free T4? | Realistic time |
|---|---|---|
| QLoRA fine-tune of a 1B model on 5–20k examples | **Yes** | 1–4 h per run |
| QLoRA fine-tune of a 3B model | **Yes**, small batches | 2–6 h per run |
| QLoRA fine-tune of a 7B/8B model | **Yes**, tight (4-bit, gradient checkpointing) | 4–10 h per run |
| Full fine-tune of a 1B model | Painful | 10 h+ and it will not fit with a normal batch size |
| Train a tokenizer + embedding model | **Yes** | Under an hour |
| Evaluate 500 prompts against a 3B model | **Yes** | 1–2 h |
| Pretrain a 1B model from scratch | **No** | ~1,700 GPU-hours — see [`agentic-ai.md`](agentic-ai.md) |
| Host an always-on API for SKYLAR | **No** | Nothing free allows it |

30 hours a week is genuinely enough to fine-tune a small tool-calling model.
It is nowhere near enough to pretrain one.

## The workflow that fits this project

```
laptop (free, private)          Kaggle / Colab (free T4)        laptop again
----------------------          -----------------------         --------------
write data + scripts      →     run the training job      →     download the adapter
backend/data/datasets           save to /kaggle/working         ollama create skylar-tools
(public or synthetic)           or push to a HF repo            test against the suite
```

1. **Prepare locally.** Public or synthetic data only. Never your conversations,
   memories, documents or `.env`.
2. **Train on Kaggle.** A notebook that installs `peft`, `trl` and `bitsandbytes`,
   loads a small base model in 4-bit, trains a LoRA adapter, and saves it to
   `/kaggle/working` (or to a private Hugging Face repo, 20 GB limit locally).
3. **Bring back the adapter.** A LoRA adapter for a 1B model is tens of MB.
   Convert to GGUF if you want it in Ollama; otherwise load it with `peft` in a
   Python script.
4. **Judge it against the same prompts every time.** A fine-tune that is not
   measured against the previous model is a guess.

What to fine-tune first, in order of value to SKYLAR:

| Track | Target | Why it is worth a GPU hour |
|---|---|---|
| Tool-call formatting | Emit valid JSON for the Phase 9 tool schema | Small models get the syntax wrong; that is a cheap, measurable fix |
| Persona and refusal style | Stay in SKYLAR's voice, refuse unsafe actions | Cheap, and it is the thing you notice every day |
| Tutor explanations | English/coding explanations at your level | Needs your own curated examples; do this after Phase 10 |
| Embeddings | Domain retrieval | Only after real documents exist to measure on |

## What free GPUs cannot do, and why

- **Be the brain of a live conversation.** A session dies after 12 hours at best,
  idle disconnects are normal, and a cold start plus model load is tens of
  seconds. Local `llama3.2:1b` answers in half a second.
- **Hold your private data.** Uploading conversations to a free tier breaks the
  project's core promise (Part 1, Section 1.3: private by default).
- **Guarantee capacity.** Queues, preemption and unpublished quotas are the norm;
  a demo that must work tonight should not depend on them.
- **Replace a $0.30/h rented GPU.** If you ever do need long, reliable GPU time,
  renting is the honest answer, and it is out of scope until the prototype is
  finished (Part 7, Section 17: free only).

## The one rule

> The laptop owns the conversation, the memory and the files. The free GPU only
> ever sees public or synthetic data, for a bounded job, whose output is a file
> you bring back.
