# Quota, hardware and resource feasibility

**Status:** Part 9 feasibility assessment. **No paid plan, GPU, cloud credit or account quota was consumed. Quota facts remain documentation_only, dated 2026-12-17.**
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70f`
**Related:** [`QUOTA_AND_RESOURCE_FALLBACK_STRATEGY.md`](../part-08/QUOTA_AND_RESOURCE_FALLBACK_STRATEGY.md), [`AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md`](../part-08/AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md), [`RESOURCE_AND_OPERATIONAL_READINESS.md`](../part-07/RESOURCE_AND_OPERATIONAL_READINESS.md)

---

## 1. Budget and hardware baseline

- Budget constraint: **₹0/month mandatory infrastructure and tool expenditure.** D7/D8 pending; no paid plan is approved or required.
- Recorded hardware (not re-measured in Part 9): Windows 11, Intel Core i3-7100U (2 cores/4 threads), 16 GB RAM, Intel HD 620, no CUDA, limited CPU capacity. One heavy workload at a time. Docker retired (ADR-017); local Python 3.12 + `uv` available (verified: `uv run python --version` → Python 3.12.13). System `python3` Windows alias is absent; scripts must use `python`/`uv run`.
- No large model, video, benchmark or simultaneous heavy job was run in Part 9.

## 2. Workload classification and feasibility

| Class | Example | Baseline requirements | Feasibility at ₹0 / hardware | Part 9 observation |
|---|---|---|---|---|
| **Light** | Task packet/checkpoint fixture, docs validation, single-file unit test, commit checks | CPU, local files, fake provider, no model download | High | All Part 9 fixtures ran quickly on CPU (local Git/Python); no GPU/Docker |
| **Medium** | Small backend slice with fake providers/SQLite, contract/adapter proof against fake module, E03 fake provider | CPU tests, local venv, no network; optional Ollama small model outside CI | Feasible after Wave 0/gates; one at a time | Not executed (Wave 0/module platform absent); design feasible |
| **Heavy** | Local LLM inference (3B+), embeddings, video analytics, SentinelMind JVM+Python, benchmark sweeps | CPU time, RAM, disk; optional GPU/cloud; may not fit daily local work | Deferred/optional; not required for baseline; no paid GPU/credits | Not executed; SentinelMind mock-only and not started; recorded as blocked/deferred |

## 3. Eight-step quota fallback protocol validation

From Part 8:

1. **Detect limit/unavailability** — owner stops at safe point; no writes after limit.
2. **Checkpoint every logical unit** — checkpoint C02; uncommitted work hashed/preserved.
3. **Issue handoff packet** — reason `quota_limit`/`tool_unavailable`; 34 mandatory groups.
4. **Check next eligible tool** — fixed order using date-stamped quota register; never infer quota; no paid upgrade.
5. **Preserve state** — same workspace/worktree/authorised commit or patch+bundle with SHA-256.
6. **Verify handoff** — receiver performs 13 checks; ownership transfer recorded before write.
7. **Resume same task** — same task ID; same-day if eligible quota/tool available; otherwise next day/pause.
8. **Record evidence and escalate if no fallback** — user informed; no restart under new ID.

Part 9 synthetic fixtures exercised steps 2–4 and 6–8 at local level: handoff fixture, 4/4 inconsistent-checkpoint detection, dirty-work hash preservation, one-owner lock, no paid action. Same-day live timing (steps 1/7 with real accounts) was **not executed**: `DRY_RUN` (SIM-07/08).

| Check | Result |
|---|---|
| Free offline CPU fixtures possible | Yes — executed |
| No mandatory paid GPU/model/Docker | Yes — no such dependency in simulation |
| No simultaneous heavy workloads | Yes — Part 9 ran only light fixtures |
| Quotas re-verified in account | No — `UNVERIFIED`/`documentation_only` (P9-F06) |
| Same-day resume with live tools | Not proven — `DRY_RUN` |

## 4. Tool quota status (documentation_only snapshot, 2026-12-17)

| Tool | Free-plan constraint | Part 9 verification |
|---|---|---|
| Freebuff | $0 ad-supported; daily pool by region (documented tiers ≈30/21/12/5/4 h; user's region not confirmed); one session at a time; human presence required; no scripted automation | Not verified; no session run; region/remaining quota unknown |
| Devin | $0 local agent light quota; cloud listed under Pro $20/mo; exact free numbers unpublished | Not verified; no account use |
| GitHub Copilot | Free completions/month allowance; cloud agent eligibility/credits unclear; training settings vary | Not verified; no account use |
| GitHub Codespaces | 120 core-hours + 15 GB-month (~60 h at 2-core); idle default 30 min, max 12 h; auto-delete after 30 days stopped; no egress restriction | Not verified; no codespace created |
| Antigravity | $0 free plan, Gemini 4 Hydrogen only; weekly quota numeric unpublished; Remote Agents paid; data-improvement defaults require opt-out | Not verified; no account use |
| Google Jules | Unavailable: read-only since 2026-11-11, wind-down 2026-12-31 | Confirmed from Part 8 research; no new tasks |

No tool is assumed to have a specific free quota available for a live task. Re-verification in the user's account is required before delegation.

## 5. Solo-developer coordination overhead and burnout risk

Part 8 governance adds real administrative work for one developer: task packets, checkpoints, handoff packets, evidence manifests, verification checks, repository registry updates and A5 implementation. Part 9's synthetic fixtures were lightweight (seconds to run with simple Python/Git), but manual maintenance of many JSON records and reviewer independence (a different tool/human) adds overhead.

- **Keep it lightweight:** one active coding task at a time; checkpoints only at logical boundaries; concise evidence manifests; no orchestration server; file-based records.
- **Independence constraint:** solo developer must act as reviewer for work done by an agent, or use a different fixed tool; this takes time and discipline.
- **Burnout risk:** HIGH over a multi-year programme with 28 modules; existing Part 4/7 estimates (19–30+ months realistic range) and burnout risk remain valid. Part 9 does not promise a schedule or guaranteed cadence.
- **Risk controls:** bounded slices; no parallel heavy work; quota pauses with preserved state; park optional/heavy modules; avoid rework from missing decisions; accept slower pace rather than bypassing governance.

## 6. Cost statement and conclusion

- Part 9 spent **₹0** and required no paid service, cloud session, GPU or credits.
- The proposed workflow is feasible within ₹0/month and the recorded hardware for **light CPU-first tasks** and bounded slices using fake providers/SQLite/local loopback.
- Feasibility for sustained multi-tool work or heavy module workloads is **not demonstrated** and depends on re-verified free quotas, user decisions, and module gates.
- Part 10 must re-check quotas/hardware before authorisation, record any paid option as excluded, and ensure the user accepts pace/burnout risk. `P9-F06`.
