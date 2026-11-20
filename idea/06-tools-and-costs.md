# 06. Tools and Costs

**Short answer:** yes, the whole prototype can be built and run for **$0**. A few tools have limits or licence terms to know about, and cloud AI models are the one area that is normally paid.

Prices and limits below were checked on vendor or review pages in September to November 2026 where marked. They change, so re-check before relying on them.

## Free-first rule

Every tool in the prototype must have a free option. Paid options (cloud models, paid search) are **optional upgrades** behind a switch in the settings, and the default monthly cloud budget is **0**.

## Tool audit

| Tool | Used for | Cost | Things to know |
|---|---|---|---|
| Python, FastAPI, SQLAlchemy, Alembic | Backend | Free, open source | |
| React, TypeScript, Vite, Node.js | Web interface | Free, open source | |
| PostgreSQL + pgvector | Data and vector search | Free, open source | |
| Git, VS Code, WSL 2 | Development | Free | WSL 2 is part of Windows 10 (build 19041 or newer) |
| `uv`, ruff, mypy, pytest, pre-commit, gitleaks | Quality checks | Free, open source | |
| Vitest, Playwright | Frontend tests | Free, open source | |
| Docker Desktop | Containers | **Free for you** | Free for personal use, education and small businesses (under 250 employees **and** under $10M revenue). Paid above that. Docker Engine inside WSL is a free alternative |
| Ollama | Local AI models | Free | Each model has its own licence. Speed depends on your RAM and GPU |
| Whisper (`faster-whisper`) | Speech to text | Free, open source | Runs locally |
| Piper | Text to speech | Free | The engine moved to a new repository (OHF-Voice/piper1-gpl) and is now **GPL-3.0**. The old MIT repository is archived. Each voice has its own licence. Fine for personal use. Kokoro-82M (Apache-2.0) is an alternative |
| SearXNG (self-hosted) | Web search | Free, no limit | Runs in Docker. Aggregates many search engines |
| DuckDuckGo search (scraped) | Web search fallback | Free | Unofficial, can break. Use as a fallback only |
| Tavily | Web search (optional) | Free tier: 1,000 credits per month, no card | Optional upgrade |
| Brave Search API | Web search | **Not free** | One 2026 source says the free tier ended in February 2026 and was replaced by monthly credits. Verify before using |
| Figma (Starter plan) | Avatar design | Free | Unlimited personal drafts, 3 Figma Design files per team, 150 AI credits per day (500 per month), 30 days of version history. Exports work on the free plan |
| Penpot | Avatar design (alternative) | Free, open source | SVG-native files you fully own |
| SVGO | Clean up exported SVG | Free, open source | |
| GitHub and GitHub Actions | Code hosting and CI | Free tier | Check the current free minutes for private repositories |
| Paperclip | Design reference | Free (MIT licence) | Read-only reference. Nothing from it is run |
| OpenCV | Vision (later) | Free, open source | |

## Where money may enter

| Item | Why | How to avoid it |
|---|---|---|
| Cloud AI model API | Better quality and speed than small local models | Run local-only (Ollama). Add a cloud model later with a hard monthly cap |
| Paid web search | More reliable results | Use SearXNG, with the Tavily free tier as a bonus |
| Telephony (Twilio or similar) | AI phone calls (later phase) | Not in the prototype |
| Figma paid plan | More than 3 team files | Use personal drafts, one file with many pages, or Penpot |
| Docker subscription | Only for larger companies | Not needed for personal use or education |
| Domain, hosting | Remote access (later) | Not in the prototype. Use localhost |

## Fully free setup (recommended for the prototype)

| Need | Free choice |
|---|---|
| Chat model | Ollama with a small model |
| Embeddings | Local embedding model through Ollama |
| Speech to text | `faster-whisper` |
| Text to speech | Piper (or Kokoro) |
| Web search | SearXNG, then DuckDuckGo as fallback |
| Avatar design | Figma Starter drafts, or Penpot |
| Database | PostgreSQL with pgvector in Docker |

Trade-off: local models are slower and less capable than cloud models. With 16 to 32 GB of RAM, smaller quantised models should run, but test your own machine in Phase 0 and Phase 3 before promising yourself a speed.

## Settings that protect your wallet

- [] `LLM_MODE=local-only` by default. Cloud providers are used only when you turn them on.
- [] `MONTHLY_CLOUD_BUDGET=0` by default. The router refuses cloud calls once the budget is used.
- [] Cost shown in the run history for every agent run.
- [] A warning at 80 percent of any budget.

## Licence checklist

- [] Record the licence of every dependency and every model in `docs/licences.md`.
- [] Note the Piper GPL-3.0 engine and each voice's licence before you share or distribute SKYLAR.
- [] Use only your own artwork (or clearly licensed assets) for the avatar.
- [] Keep Paperclip's MIT notice with anything copied from it.
