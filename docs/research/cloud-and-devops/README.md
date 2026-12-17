# Cloud, DevOps and hardware feasibility (Branch H)

Access date: **2026-12-16**. Status: research complete with time-sensitive quota data. Budget rule: **₹0 monthly**. This document designs a zero-cost, free-first workflow without assuming trial credits are permanent.

## 1. Hardware baseline

From `setup/environment.md` (measured 2026-12-02):

- Dell Vostro 14-3468, Windows 11 Home, native Windows process (ADR-009).
- Intel Core i3-7100U, 2 cores / 4 threads, 2.40 GHz.
- 16 GB RAM (about 6.7 GB free measured).
- Intel HD Graphics 620, no CUDA/ROCm.
- D: drive has about 700 GB free; C: has less space.
- Measured limits: 1B model comfortable, 3B slow, 7B batch/one-shot only, no practical local training, one loaded model at a time.
- Docker Desktop retired on this laptop (ADR-017); native process first. Containers are optional on another machine or CI, not the default daily loop.

**Design rule:** the laptop owns the conversation, private data, memory, documents and core development. Cloud is for clean Linux checks, CI and bounded public/synthetic experiments. No architecture depends on an always-on cloud server.

## 2. Current free options (official documentation snapshot)

| Option | Free vs trial | Free allowance / specs | Session limits | Main risks / limits | SKYLAR use |
|---|---|---|---|---|---|
| **Local laptop** | Always free | Own CPU/RAM/disk; Ollama + Python + Node installed | None | No GPU; 2 cores; one heavy task at a time | **Primary daily development and runtime** |
| **GitHub Codespaces** (personal account) | Recurring monthly free quota | Free personal: 120 core-hours + 15 GB-month storage; 2-core/8 GB machine = about 60 hours. No GPU tier listed. | Idle stop default 30 min (configurable 5–240 min); hard max 12 h; closing tab does not stop it. | Not for full-time daily use; quota overage billed only if payment method exists; Windows laptop not needed for Linux container checks. | Occasional clean Linux builds, Java/Spring Boot or Docker/Postgres checks |
| **GitHub Actions** | Recurring quota; public repos standard runners free | Free plan includes about $12/month compute (roughly 2,000 Linux 2-core minutes); public repos generally free within policy; 500 MB artefacts/packages | Job-based | Private usage blocked at quota without payment method; runner mins rounded per minute; don't rely on large runners | CI: lint, types, tests, contract tests, scanners |
| **Google Colab (free)** | Free, quota unpublished/dynamic | Standard CPU/RAM not published; free GPU type/availability varies and is heavily restricted; no persistent local disk (Drive needed) | Up to 12 h depending on availability; idle timeout unpublished | Not for hosting services; free runtimes may be terminated; no guaranteed GPU; no billing if no paid upgrade | Short experiments only; not CI or hosting |
| **Kaggle Notebooks** | Free recurring | CPU: 4 cores / 30 GB; GPU: 2×T4 16 GB, 4 cores / ~29 GB; 20 GB saved working output; P100 retired Sep 2026 | 12 h per CPU/GPU session; idle docs conflict (about 20–60 min); ~30 GPU h/week (official "sometimes higher") | No persistent service; phone verification reported for GPU/internet (not fully confirmed); output storage limited | **Main optional GPU workhorse** for public/synthetic data |
| **AWS Free Tier** | **New-account trial**, not permanent free infra | $100 signup credit + up to $100 activity credit at snapshot; Free plan ends after 6 months or when credits end; "Always Free" only for selected services (Lambda, DynamoDB, SQS/SNS, CloudFront, CloudWatch etc.) | Not session-based; resources run until stopped | No free GPU; EC2/RDS/S3 examples are credit-funded; paid plan can bill; billable extras possible | **Do not depend on it.** Maybe a short optional experiment only |
| **Oracle Cloud Always Free** | Recurring Always Free + 30-day $300 trial | 2× AMD micro (1 GB each); Ampere A1 1,500 OCPU-h + 9,000 GB-h/month ≈ 2 OCPU / 12 GB total; 200 GB block storage; home region only; no GPU | Always-on VM | Card/phone at signup; host capacity shortages; idle reclamation rule; ARM64; A1 allowance may change | Optional demo host only, not required by architecture |
| **GitLab.com Free CI** | Recurring | 400 compute minutes/month per top-level group; self-owned runners uncounted | Job-based | Smaller quota; shared runner verification may vary | Fallback CI if GitHub Actions insufficient |
| **CircleCI Free** | Recurring | 30,000 credits/month (~6,000 small Docker minutes), 5 users | Job-based | Builds block at zero credits; no overage billing | Fallback CI |
| **Hugging Face ZeroGPU** | Recurring daily quota | Free account about 5 GPU-min/day; short calls (default 60 s); CPU Basic Space 2 vCPU/16 GB but persistent compute Spaces generally need paid plan | Per-request seconds | Not for training; limited daily quota | Short public/synthetic model demos only |
| **Modal Starter** | Recurring credit | $30/month free compute credit at snapshot; GPU/CPU/memory; 3 seats; 10 GPU concurrency | Serverless scale-to-zero | **Payment method required** for GPU; overage billed | Not needed for ₹0 guarantee; optional only with strict budget guard |
| **Google Cloud Always Free** | Recurring e2-micro + trial | One e2-micro in select US regions, 30 GB disk, 1 GB egress; GPUs/TPUs billed | Always-on | Card required; non-free resources billed | Not needed |
| **Lightning AI free** (from existing setup notes) | One-off/free credits | Free Studio, periodic restart | Session/restart limits | Credit/paid upgrades; check current terms | Optional experiment, not core |

**Free vs trial rule:** Codespaces, Kaggle, Colab, GitHub Actions, Oracle Always Free and GitLab/CircleCI have recurring free allowances with limits. AWS new-account credits are temporary and must not be treated as permanent infrastructure. Modal requires a card and can bill overage; keep it out of the default plan.

Sources:
- GitHub Codespaces billing: https://docs.github.com/en/billing/concepts/product-billing/github-codespaces
- Codespaces included usage: https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-included-usage
- GitHub Actions billing: https://docs.github.com/en/billing/concepts/product-billing/github-actions
- Colab FAQ: https://research.google.com/colaboratory/faq.html
- Kaggle notebooks: https://www.kaggle.com/docs/notebooks
- Kaggle GPU quota: https://www.kaggle.com/docs/efficient-gpu-usage
- AWS Free Tier FAQs: https://aws.amazon.com/free/free-tier-faqs
- AWS Free Tier plans: https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html
- Oracle Always Free resources: https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm
- Oracle Free Tier overview: https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm
- GitLab pricing: https://about.gitlab.com/pricing
- CircleCI credits: https://circleci.com/docs/guides/plans-pricing/credits
- HF ZeroGPU: https://huggingface.co/docs/hub/en/spaces-zerogpu
- Modal pricing: https://modal.com/pricing

## 3. Recommended zero-budget workflow

### Daily development (₹0)
- Edit and run backend (`uv run ...`), frontend (`npm ...`) and tests locally on Windows.
- Use SQLite by default; keep Ollama models on D:.
- Run only one heavy workload at a time (one model, one heavy test/demo).
- Keep backend lint/type/test gate `cd backend && uv run python scripts/tasks.py check` as the local gate (the earlier untracked-script lint issue is resolved; the check passes as of 2026-12-17).

### Clean environment and cross-platform checks (₹0 within Codespaces quota)
- Use GitHub Codespaces for occasional clean-clone tests, Linux-only tools, Java/Spring Boot builds for SentinelMind, or Docker Compose/PostgreSQL adapter checks.
- Do not use Codespaces as the main machine or leave it running. Set idle timeout low and stop it when done.
- If no payment method is attached, usage stops at quota instead of billing.
- Keep Codespaces secrets in Codespaces secrets, never in repository files.

### CI (₹0 within quota)
- GitHub Actions on push/PR: `ruff`, format check, `mypy`, `pytest`, frontend tests/build, contract tests, Gitleaks and dependency audit.
- Make repositories public only after reviewing privacy/licence choice; public repos reduce Actions cost. Private repos use the included minutes budget.
- Do not put secrets in logs. Pin actions by commit SHA where practical.
- Cache `uv` and `npm` dependencies to stay within quota.

### Database testing (₹0)
- SQLite local for normal tests.
- PostgreSQL optional through `DATABASE_URL`; run in CI service container or a short Codespaces session, not as an always-on local service.
- No Redis/Elasticsearch/ClickHouse/Neo4j on the laptop for the baseline. Use SQLite/in-memory first.

### Python, React/TypeScript and Java/Spring Boot (₹0)
- Python: `uv`, FastAPI, pytest.
- React/TypeScript: Node 24/npm, Vite, Vitest; build locally.
- Java/Spring Boot: only SentinelMind inside M14. Build on Codespaces or GitHub Actions, or an optional Oracle ARM VM with enough RAM. Daily laptop use is not required. Do not run JVM + Python SentinelMind services together on 16 GB; one heavy service at a time.

### Optional cloud GPU (₹0 with public/synthetic data only)
- Kaggle is the main choice: predictable T4×2 sessions, ~30 GPU h/week, 12 h max. Use Save & Run All for background notebook runs.
- Colab free for quick one-off experiments; never rely on GPU availability for a deadline.
- HF ZeroGPU for short demos only.
- Prepare data locally, upload only public or synthetic data, train, download the small adapter/model artefact, evaluate locally against the same fixture. Never upload private chats, memories, documents, `.env` or API keys.
- No always-on GPU or hosting. No paid API as a hidden dependency.

## 4. Cost and billing safety rules

1. No payment method on free accounts where possible (Codespaces, Kaggle, Colab).
2. If a card is attached (Oracle, Modal, AWS, GCP), create budget alerts and avoid resources with hourly cost.
3. Do not use paid plans or trial credits as part of the architecture.
4. Do not leave VMs or Codespaces idle; stop or delete after use.
5. Do not store secrets in cloud notebooks, Codespaces repos or logs.
6. Do not depend on free quota availability for a live demo; the laptop CPU demo is the fallback.
7. Re-check quotas before a large run; they can change.

## 5. What each workflow costs

| Workflow | Cost at ₹0 | Limitation |
|---|---|---|
| Core SKYLAR dev, chat, memory, RAG, tests | ₹0 local | CPU only; slower models; 16 GB RAM |
| Lint/type/test CI on GitHub | ₹0 within Actions quota / public repo policy | Minutes limit for private repos; no heavy GPU |
| Clean Linux / Java / Docker / Postgres checks | ₹0 within Codespaces 60 h/month on 2-core | 30-min idle default, 12 h max; no GPU; needs manual stop |
| Small CPU experiments | ₹0 on laptop, Kaggle CPU or Codespaces | Time/RAM bounds; not for big models |
| Optional GPU experiments | ₹0 on Kaggle/Colab free with quotas | Queue/preemption; no guaranteed GPU; public/synthetic data only; no hosting |
| Always-on public server | **Not guaranteed at ₹0** | Free VMs have capacity/reclamation/ARM limits; architecture must not require one |
| AWS/GCP/Azure beyond free/trial | **Potential cost** | Trial expiry, card billing; not assumed |

## 6. Hardware and scheduling recommendations

- Keep central SKYLAR + one lightweight module running comfortably on the laptop.
- Heavy modules (`M16`, SentinelMind Java+Python, large local models, training) must start on demand and run one at a time.
- Every module needs a CPU demo with synthetic fixtures and no model download in CI.
- Embeddings: hashing/offline mode for demo; local Ollama embeddings only when configured.
- Graph/vector/observability servers: not default on the laptop. Use SQLite, in-memory or single-process tools first.
- Store models and datasets outside Git; document licence, source, size and checksum.

## 7. Limitations and verification gaps

- Free quotas and eligibility can change without notice; official docs at access date may become outdated.
- Some third-party hardware figures (e.g., Phoenix RAM, Kaggle phone verification) were not in official docs.
- No free tier was subscribed to or billed during Part 3.
- Cloud GPU performance and quota were not tested on this account.
- Codespaces and Oracle availability depend on account/region; no capacity was reserved.
