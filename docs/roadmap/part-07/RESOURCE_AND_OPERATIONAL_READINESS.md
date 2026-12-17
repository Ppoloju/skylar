# Resource and operational readiness

**Status:** Part 7 operational feasibility assessment. **No tool, quota, dependency, repository or workflow was changed.**
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Inputs:** [`setup/environment.md`](../../../setup/environment.md), [`MODULE_RESOURCE_FEASIBILITY.md`](../../research/MODULE_RESOURCE_FEASIBILITY.md), [`cloud-and-devops/README.md`](../../research/cloud-and-devops/README.md), [`EFFORT_ESTIMATES_AND_TIMELINE.md`](../part-04/EFFORT_ESTIMATES_AND_TIMELINE.md), [`AI_TOOL_COORDINATION_WORKFLOW.md`](../part-05/AI_TOOL_COORDINATION_WORKFLOW.md), [`PART_07_INPUT_AND_READINESS_GAPS.md`](../part-06/PART_07_INPUT_AND_READINESS_GAPS.md).

---

## 1. Hardware baseline (recorded, not re-measured in Part 7)

| Resource | Verified setup record | Implication |
|---|---|---|
| Machine | Dell Vostro 14-3468, Windows 11 Home, native Windows process (ADR-009; Docker Desktop retired per ADR-017) | Native local loop; Codespaces for Linux/clean checks |
| CPU | Intel Core i3-7100U, 2 cores / 4 threads, 2.40 GHz | Fine for Python/FastAPI/SQLite/Vitest; slow for heavy inference/training |
| RAM | 16 GB (about 6.7 GB free measured 2026-12-02) | One heavy workload at a time; no JVM + Python SentinelMind stack together with other heavy work |
| GPU | Intel HD Graphics 620, no CUDA/ROCm | No local GPU acceleration; CPU-first; GPU optional on free notebooks with public/synthetic data only |
| Disk | D: has about 700 GB free; C: less | Models/datasets kept outside Git; check weights/licences/checksums |
| Model limits | 1B comfortable, 3B slow, 7B batch/one-shot only, no practical local training | E03 default fake or small CPU model; heavy models deferred/optional |

Part 7 did not re-measure hardware. If the machine or RAM state has changed, the user should re-run the baseline measurement before relying on timings.

---

## 2. Observed local execution

| Run in Part 7 | Result | Operational note |
|---|---|---|
| `cd backend && uv run pytest -q` | Exit 0; 726 tests collected; one skip (Windows symlink) | Full backend suite completes locally |
| Focused security/research/TLS/stop tests | Exit 0; 139 tests passed | Security/research suites run locally without live network |
| `cd backend && uv run mypy` | Exit 0; 63 source files | Typecheck is affordable locally |
| `cd frontend && npm test` | Exit 0; 12 files, 51 tests; 88.53 s | Frontend test run is practical but slow enough to avoid unnecessary repetition |
| `cd backend && uv run python scripts/tasks.py check` | **Exit 1** at Ruff (6 errors, 2 unformatted files) | Untracked eval scripts break the prescribed gate (A1/Q1); not a hardware limit |

Not executed in Part 7: Playwright E2E, frontend build, `tasks.py security`, gitleaks scan, clean-check, PostgreSQL parity, live Ollama/SearXNG/voice/real-phone checks. Their runtime/quota cost remains `unverified` here.

---

## 3. ₹0/month budget and free-tier assumptions

Source snapshot: `cloud-and-devops/README.md`, access date **2026-12-16**. Quotas are point-in-time and were **not re-verified in Part 7**.

| Resource | Free allowance recorded | Limits/risks | Role in SKYLAR |
|---|---|---|---|
| Local laptop | Always free | 2 cores, 16 GB, no GPU; one heavy task | Primary daily development and runtime |
| GitHub Codespaces (personal) | 120 core-hours + 15 GB-month storage; 2-core/8 GB ≈ 60 h/month | Idle stop default 30 min (configurable 5–240 min); hard max 12 h; closing tab does not stop it; overage only if payment method attached | Occasional clean Linux/Java/PostgreSQL checks, **not** daily full-time |
| GitHub Actions | Free plan about $12/month compute (~2,000 Linux 2-core minutes); public repos generally free within policy; 500 MB artefacts/packages | Private usage stops at quota without payment method; runner minutes rounded | CI: lint, types, tests, contract tests, scanners |
| Kaggle Notebooks | CPU 4 cores / 30 GB; GPU 2×T4 16 GB; 20 GB saved output; 12 h session; ~30 GPU h/week | Queue/preemption; phone verification reported for GPU/internet (not fully confirmed); no persistent service | Main optional public/synthetic GPU experiments; never private data |
| Google Colab free | CPU/RAM not published; GPU availability restricted | Dynamic quota; runtime may terminate; no persistent hosting | One-off short experiments only |
| Hugging Face ZeroGPU | About 5 GPU-min/day; short calls | Not for training; persistent compute Spaces generally paid | Short public demos only |
| Oracle Cloud Always Free | 2× AMD micro (1 GB each); Ampere A1 about 2 OCPU / 12 GB total; 200 GB block; home region; no GPU | Card/phone signup, capacity shortages, idle reclamation, ARM64; optional only | Optional demo host; architecture must not require it |
| GitHub GitLab.com / CircleCI free CI | GitLab 400 compute min/month; CircleCI 30,000 credits/month (~6,000 small Docker min) | Smaller quotas; fallback only | Fallback CI if Actions insufficient |
| AWS Free Tier | New-account credits ($100 + up to $100 activity at snapshot), 6-month plan or credit end; no free GPU | Trial, not permanent infrastructure; can bill if upgraded | **Do not depend on it** |
| Modal Starter | $30/month credit at snapshot | Payment method required for GPU; overage billed | Excluded from ₹0 default plan |
| Google Cloud Always Free | One e2-micro in select US regions, 30 GB disk, 1 GB egress | Card required; other resources billed | Not needed |
| Always-on public server | **Not guaranteed at ₹0** | Free VMs have capacity/reclamation/ARM limits | Architecture must not require one |

**Budget rule:** no paid service, temporary credit, or GPU access is mandatory. If a free quota disappears, the fallback is local CPU/fake demos and local/CI tests, not a paid plan. Store no secrets in cloud notebooks, Codespaces or logs. Keep Codespaces stopped when idle. Do not upload private chats, memories, documents, `.env` or keys.

**Quota uncertainty:** Codespaces (~60 h/month at 2-core) is roughly 2 h/day if used every day, so it cannot serve as the main 6–12 h/day workstation. Kaggle/Colab quotas and availability can change. No free service was subscribed to or billed in Part 3 or Part 7.

---

## 4. Workload feasibility

| Workload class | Examples | Feasibility on baseline | Rule |
|---|---|---|---|
| Central platform + light modules | Core API/UI, E02/E03/E04/E07/E08/E09/E10, M01/M02/M03/M04/M05/M07/M09/M11/M12/M13/M17 | High; CPU/fake demos feasible | One model/service at a time; no heavy server dependencies |
| Medium modules | E01/E05/E06, M06/M15/M16 | Feasible with synthetic fixtures and small CPU models | Heavy model/training optional and deferred; bounded demo envelope |
| Heavy/optional experiments | M08 larger models, M10 voice-clone, M16 training, SentinelMind Java+Python | Limited locally; use free notebooks/Codespaces only for public/synthetic data | One heavy task at a time; no local training assumption; no private cloud upload |
| SentinelMind runtime | Java Spring Boot + Python services, two ports, heavy | **Not for daily laptop use**; build on Codespaces/Actions or optional Oracle VM | After D3, M14 base, A7 Phase 12, stages S1–S6; mock-only until gates pass |
| PostgreSQL checks | Alembic, `backup.py`, `clean_check` parity | Not available locally (`psql` absent) | Use ephemeral CI service or short Codespaces session (A8) |

**Design implications:** every module must have an offline CPU/fake demo with synthetic fixtures and no model download in CI. Embeddings default to hashing/offline. SQLite/in-memory first; no Redis/Elasticsearch/Neo4j/Phoenix server default. Models/datasets stay outside Git with licence/source/size/checksum records.

---

## 5. Time estimate reconciliation (no new estimate)

| Source | Estimate | Assumptions / scope | Part 7 assessment |
|---|---|---|---|
| Part 3 research (`MODULE_DEVELOPMENT_ROADMAP.md` as evaluated by Part 4) | ~16–26 months for 28 modules + integration; SentinelMind +2–3 months if sequential | Aggressive solo+AI pace; under-accounted for Roadmap A, architecture/security reviews, maintenance and review overhead per Part 4's arithmetic audit | Optimistic floor, not a delivery commitment |
| Part 4 `EFFORT_ESTIMATES_AND_TIMELINE.md` §1 | Revised honest assessment: full 28 modules + integration **18–28 months** (conservative up to 34); with SentinelMind sequential **20–31 months** (conservative up to 38); core usable ecosystem 8.5–14 months | Adds Roadmap A (12–22 focus-days), cross-cutting security/docs/maintenance (35–65 focus-days) and hardware/free-tool friction that Part 3 under-accounted; working-pace baseline is 2–3 focused h/day, 5–6 days/week (~10–18 h/week) | More defensible than Part 3, but §1 and §4 do not use identical scenario boundaries; treat as a wide planning range, not a guarantee |
| Part 4 `EFFORT_ESTIMATES_AND_TIMELINE.md` §4 (scenario table) | **Best-case** 14–16 months without SentinelMind / 16–18 with (18 h/week steady, ~1.25× AI speedup, zero major surprises); **Realistic** 19–25 / 22–30 (12–15 h/week average, ~1.1× net AI gain, normal debugging); **Conservative** 28–34 / 32–39 (10 h/week, 25% buffer, quota limits, rework) | Same baseline; shows uncertainty across availability and AI leverage assumptions | Use the realistic 19–25 / 22–30 range only as a planning envelope; do not promise dates |
| Part 4 `APPROVAL_DECISION_REGISTER.md:25` | ~19–25 months (28 modules + integration); ~22–30 with SentinelMind at 10–18 h/week | Same basis as Part 4 effort file; simultaneous creation of 28 repos guarantees burnout (R01) | Matches Part 4 realistic scenario |
| Part 6 handover (`PART_07_INPUT...`) | ~19–30 months | Carried-forward planning envelope with sustained solo+AI pace; burnout is top risk | Treat as planning range; spans realistic scenario and is narrower than the full Part 4 scenario spread (14–39 months) |

**Why the ranges differ:** Part 3 counted module construction with an aggressive pace and did not fully price Roadmap A, security/architecture review, integrate/regression, maintenance, review/rework and SentinelMind. Part 4 added those and modelled realistic weekly hours. The uncertainty is dominated by user availability (studies/exams), verification/rework, quota limits, heavy-module deferrals and scope discipline.

**Operational conclusion:** 19–30 months is plausible only with sustained, bounded work and strict wave gating; burnout is the top operational risk. Part 7 does not replace either estimate or promise a date. A realistic weekly pace and stop points must be agreed before authorisation.

---

## 6. Six-tool operational readiness

Fixed set (no additions or replacements without explicit user approval): **Freebuff, Devin, GitHub Copilot, GitHub Codespaces, Antigravity, Google Jules**. Part 8 owns detailed orchestration; Part 9 owns workflow simulation.

| Tool | Correct role | Current readiness | Key limits / required controls |
|---|---|---|---|
| **Freebuff** | Primary paired coding agent / workspace operator | Available; task-packet fields and one-owner rule documented | Must not claim unrun tests as passed; keep secrets out; one writer per file; record commands/exit codes |
| **Devin** | Async coding agent for bounded, well-specified tasks | **Not verified in Part 7**; no task assignment/simulation exists | Needs isolated branch/worktree, explicit file ownership, acceptance evidence, no push/deploy; must not share state with other tools automatically |
| **GitHub Copilot** | In-editor completion / local PR assistance | Available as a tool; usage policy not simulated | Same branch/PR ownership rules; avoid overlapping edits with Freebuff/Devin on same files |
| **GitHub Codespaces** | Cloud Linux development environment, **not an autonomous coding agent** | Free quota ~60 h/month at 2-core; quota is snapshot | Start/stop manually; idle timeout; no secrets in repo; clean-clone checks; cannot be assumed to hold state or tasks shared with other tools |
| **Antigravity** | Secondary coding agent for clearly bounded tasks | **Not verified in Part 7** | Needs task packet, branch isolation, acceptance tests, evidence log; no silent scope changes |
| **Google Jules** | Async coding agent for bounded tasks | **Not verified in Part 7** | Needs task packet, branch isolation, no unattended push/merge, evidence output; quota/availability unverified |

**Controls required and current state:**

| Risk | Planned control | Part 7 status |
|---|---|---|
| Duplicate implementation | One owner per task; check existing PRs/branches before assignment | Documented; no dry run |
| Conflicting file edits | One branch/worktree per task; explicit path/file ownership; no two writers on one file | Documented; no simulation |
| Multiple owners for one task | Task packet names single owner and reviewer | Documented; not enforced by tooling |
| Unapproved scope changes | Task packet scope + explicit user approval for changes | Documented; relies on user/review |
| Incorrect completion claims | Evidence required: commands, exit codes, test counts, paths; independent recheck | DevPilot evidence vocabulary defined; not implemented |
| Missing test evidence | PR/release gate requires logs; skipped/unrun tests marked unverified | Standards defined; baseline `tasks.py check` currently red |
| Uncontrolled integration | Central owner only; Stage C/D/E + feature flag ON/OFF; no agent merge/push | Documented; no modules/adapters yet |
| Commit hygiene across tools | `.github/workflows/no-coauthor.yml` + `sync_agent_rules.py` (A5) | **Missing** — only `.github/workflows/ci.yml` exists (P7-B11) |
| Shared tool memory/state assumption | Each tool works from repository/task packet, not shared memory | Documented; Part 8/9 must prove |

**Codespaces limitation:** ~60 h/month at 2-core is not a full-time daily workstation. No tool should assume Codespaces is always on or shared. No agent should hold sole ownership of a branch/PR without an external task ledger/handoff record.

**Operational verdict:** `CONDITIONALLY_READY` for bounded, manually coordinated slices after approvals; **not ready** for unattended multi-tool execution until Part 8 orchestration, Part 9 simulation, A5 automation and quota checks are complete.

---

## 7. Operational blockers and risks

| ID | Item | Severity | Status / action |
|---|---|---|---|
| P7-B01/B02/B03 | Decisions, contract freeze, red baseline | HIGH | Block any implementation; see blocker register |
| P7-B10 | Untracked `docs/` and uncommitted work | MEDIUM | User decision on Q17/Q18; deliberate Git handling |
| P7-B11 | Missing A5 no-coauthor workflow/rule sync | MEDIUM | Implement before multi-tool delegation |
| R-01 | Burnout / sustained solo pace | HIGH (risk) | Keep wave gates, one heavy workload, explicit review time, stop points |
| R-02 | Free-tier quota change | MEDIUM (risk) | Re-check before large run; local CPU/fake fallback; no paid dependency |
| R-03 | Heavy-module hardware overreach | MEDIUM (risk) | Defer heavy models/training; require CPU/fake demo; one heavy at a time |
| R-04 | Uncommitted work loss/divergence | MEDIUM | Deliberate commit/retention decision before branches and multi-tool work |
| R-05 | Tool overlap/duplicate work | MEDIUM | Part 8 task packets + Part 9 simulation + one-owner rule |

## 8. Operational verdict

**Verdict:** `CONDITIONALLY_READY` for planning and small manually coordinated CPU/fake work after approvals; **`NOT_READY`** for sustained multi-tool implementation or heavy workloads. Hardware and ₹0 constraints are understood, feasible with discipline, and correctly reflected in module resource classes. No paid service is required. Quotas and schedule remain uncertain; Part 7 does not promise a delivery date.
