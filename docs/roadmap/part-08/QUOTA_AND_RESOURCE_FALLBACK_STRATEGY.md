# Quota and resource fallback strategy

**Status:** Part 8 proposed strategy. **No usage limit was verified by hands-on testing; no tool was configured, switched or integrated; no paid service was purchased.** All quota facts are `documentation_only`, accessed 2026-12-17, and must be re-verified before implementation work.
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Related:** [`AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md`](AI_TOOL_CAPABILITY_AND_PERMISSION_MATRIX.md), [`CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md`](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md), [`RESOURCE_AND_OPERATIONAL_READINESS.md`](../part-07/RESOURCE_AND_OPERATIONAL_READINESS.md)

---

## 1. Budget and baseline

- Target infrastructure budget: **₹0/month**. No paid cloud infrastructure, GPU, temporary credits, always-on VM or mandatory paid AI plan is part of the baseline. D7/D8 remain pending.
- Recorded hardware baseline (from the plan, not newly measured): Windows 11, Intel Core i3-7100U, 16 GB RAM, Intel HD 620, no CUDA, limited CPU, **one heavy workload at a time**.
- Consequence: design for CPU-first, lightweight defaults, fake providers for tests, local SQLite, loopback-only services, no model downloads in CI, and bounded task sizes. Re-verify hardware at implementation start.

---

## 2. Tool quota snapshot (documentation_only; verify before use)

| Tool | Plan/position | Published limits / constraints (official docs, 2026-12-17) | Practical SKYLAR reading | Fallback when exhausted |
|---|---|---|---|---|
| **Freebuff** | Free (₹0) | Free daily pool based on region: roughly 30 h / 21 h / 12 h / 5 h / 4 h (exact region tiers documented; user's region unverified); one session at a time; usage limits refresh daily | Primary paired coding agent while quota lasts; checkpoint before likely limit; avoid long idle sessions; one concurrent task only | Same-day switch to Devin local/cloud (if quota/plan allow), Antigravity free, Copilot assistance, or user/human; resume same task after handoff |
| **Devin** | Free entry includes limited local agent usage; Devin Cloud listed under Pro USD 20/mo | Exact free quota unpublished/account-specific; cloud features/regional limits vary; `attribution: true` default must be turned off for SKYLAR commits | Use local/free path for bounded tasks if account permits; do not assume unlimited cloud; treat USD 20/mo as **not** in the ₹0 baseline unless user approves | Freebuff next day/session, Antigravity free, Copilot assistance, Codespaces clean checks, user; resume with handoff |
| **GitHub Copilot** | Free tier exists with monthly completions/chat limits; paid plans excluded from baseline | Cloud/coding-agent commits authored by Copilot + human co-author (violates no-coauthor path); cannot approve/merge; premium request limits vary; Copilot CLI/agent host co-author defaults | Use in-editor assistance, small edits, tests and review under free limits; not primary autonomous owner; no cloud-agent commits | Freebuff, Devin local, Antigravity, user; continue same task |
| **GitHub Codespaces** | GitHub Free includes 120 core-hours + 15 GB-month (≈60 h at 2-core) | Idle timeout 30 min default (max 12 h configurable up to 4 h default cap? verify); auto-delete 30 days after stop; uncommitted changes preserved until reconnect; no GPU; no egress restriction | Environment only (not an agent): clean-environment tests, Linux verification, occasional heavy-ish checks when local CPU/RAM insufficient; stop when idle; never daily driver | Local CPU/Windows environment; user machine; resume via committed branch/patch; do not rely on uncommitted state |
| **Antigravity** | Free plan GA | Free plan uses Gemini 4 Hydrogen only; weekly quota numeric limits unpublished; Remote Agents paid; personal data may be used for improvement unless opted out; Windows sandbox needs Win 11 24H2 + Aug 2026 update | Secondary reviewer/driver and local task work within weekly free limits; opt out of telemetry/improvement; do not depend on remote agents | Freebuff, Devin local, Copilot assistance, user |
| **Google Jules** | Wind-down announced | Official changelog: wind-down on 2026-12-31; read-only since 2026-11-11; unavailable for new tasks; (historical free tier was limited tasks/day, no longer relevant) | **Unavailable.** Keep in fixed six-tool set with zero task assignments; do not recommend as fallback | Next eligible fixed tool below; if a Jules scenario is simulated, mark dry-run/unavailable |

**Unverified/unknown items:** user's Freebuff region tier; Devin free local/cloud quota exact numbers; Antigravity weekly numeric limits; Codespaces idle max and per-user policy variations; Copilot free premium-request counts/current plan; any provider change after 2026-12-17. All must be re-verified in the provider account before assignment, and the quota registry updated with a new date.

---

## 3. Quota-aware fallback protocol (same-day and any time)

When an owner reaches a usage limit, is interrupted, or becomes unavailable:

1. **Stop safely and preserve.** Do not start new edits. Checkpoint and preserve uncommitted work per [`CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md`](CROSS_AGENT_HANDOFF_AND_RECOVERY_SPECIFICATION.md) §8 (same workspace, worktree, authorised checkpoint commit, or patch/bundle + hashes). Never clean/reset/delete.
2. **Create/update handoff packet.** Task state → `HANDOFF_PENDING`; record task ID, branch, base/latest verified commit, working tree, files, scope, tests/commands/exit codes/timestamps, remaining work, blockers, security restrictions, reason `quota_limit`/`tool_unavailable`, last checkpoint, next action.
3. **Identify eligible next agents.** Apply selection order (§4) excluding unavailable tools (Jules), quota-exhausted tools, tools that cannot comply with policy (co-author defaults unresolved), and tools lacking access to the repo/data class. If none is eligible, pause and tell the user — do not lower security or quota rules.
4. **Check receiving tool readiness.** Plan/quota available **same day**, repository access/branch permissions, data-class permission (local vs cloud), policy configuration (no co-author trailers, identity mode), capability for the task, hardware constraints (one heavy workload).
5. **Transfer the task packet.** Coordinator updates owner/state; receiver gets the handoff record; task → `HANDOFF_VERIFICATION`. The task ID never changes.
6. **Verify repository and work independently.** Receiver checks branch/commit/working tree/diff/checksums, re-runs relevant tests where practical, compares against acceptance criteria, flags stale claims, confirms it is the sole owner before writing.
7. **Resume from the verified checkpoint.** Record ownership transfer → `READY_TO_RESUME` → `IN_PROGRESS`; continue incomplete work only; no duplicate work; no restart from scratch.
8. **Record outcome.** Update checkpoint/evidence with switch time, reason, tools, quota status and remaining budget risk. If the receiving tool also nears a limit, repeat the protocol — preserve first.

**Same-day rule:** A valid handoff must be resumable the same day by another eligible free tool or the next day by the refreshed tool, without losing work or context. The user is never told to "start over".

---

## 4. Selection order and eligibility

Suggested default order (the user can override; record the override in the task):

1. **Freebuff** — primary paired coding (local, free daily pool) while eligible.
2. **Devin** — bounded autonomous/local tasks or resumed task when Freebuff is out/unsuitable and Devin's available plan/account/quota permits (no paid upgrade assumed).
3. **Antigravity** — local driver or independent review under free weekly quota.
4. **GitHub Copilot** — in-editor assistance, tests, review; not autonomous owner; cloud agent commit path restricted.
5. **Google Jules** — unavailable for new tasks; never select.
6. **GitHub Codespaces** — environment switch for clean/Linux verification, not an agent; does not count as an owner; requires an eligible owner/human to operate it.
7. **Human/user or pause** — when no tool is eligible, pause with preserved state.

Exclusions from day one: tools with unresolved no-coauthor violations cannot own commit-authorised work; tools not approved for the data class cannot receive the task; tools without repo access cannot own the task; tools that cannot run the required tests/hardware cannot take a heavy task.

---

## 5. Resource allocation

### 5.1 Task weight classification

| Class | Examples | Default environment | Constraints |
|---|---|---|---|
| **Lightweight** | Docs, schema/design, small fixes, unit tests, fake-provider tests, review, registry checks | Local CPU; Freebuff/Devin local/Antigravity/Copilot assistance | One session; no GPU; no cloud; ≤ expected 1–2 h single sitting |
| **Medium** | Module slice with local SQLite, offline tests, multiple files, contract tests | Local CPU/worktree; one heavy workload at a time | Run targeted tests; avoid full-doc/vision jobs concurrently; checkpoint before long test runs |
| **Heavy** | Local LLM inference (Ollama), Whisper/Piper, vision/video, SentinelMind Java+Python, full-stack builds | Local CPU first; Ollama optional; Codespaces only when justified and free quota available; no GPU | **One heavy workload at a time**; stop other heavy services; prefer small models/few frames; no mandatory cloud/GPU; use fake providers for CI |

### 5.2 CPU-first and local-first rules

- Fake providers and synthetic fixtures are the default for development and CI; real local models (Ollama, faster-whisper, Piper) are optional and explicit.
- No model weights in Git; obtain locally on demand; never download large models in CI or on metered connections without user approval.
- Prefer SQLite; PostgreSQL only when A8/parity work requires it and user approves the local setup; no cloud databases.
- Limit concurrent heavy jobs, test parallelism and image/video jobs; do not start another heavy task until the current one finishes.
- Codespaces use only when: clean Linux environment needed, local environment cannot run the check, or the user chooses it; free quota monitoring; stop idle codespaces; do not develop daily in Codespaces; no secrets/private data there.

### 5.3 Paid-service and network rule

No paid plan, GPU, cloud VM, API credit or always-on service is mandatory or assumed. Any optional paid capability, credit-funded service or paid plan requires explicit user approval (D7; budget recorded at assignment) before use; the default remains ₹0/month and local-first. Q10 (optional Oracle Always Free ARM VM for Java) is not required and remains open. Any external API use is opt-in, budgeted and key-managed centrally by the user/central vault — never hard-coded by an agent.

---

## 6. Quota and cost monitoring record

Maintain a simple, version-controlled table (proposed `docs/coordination/registry/tools.yaml`, not created in Part 8; human-readable copy in coordination docs). Every entry is date-stamped and re-verified before important implementation work.

| Field | Content |
|---|---|
| `tool` | One of the six fixed tools |
| `role` | Primary paired dev, bounded autonomous, in-editor assistance, environment, reviewer, unavailable |
| `plan` | Free / local / current plan label (no secrets, no account credentials) |
| `quota_information` | Published limit summary and source URL |
| `last_verified_date` | ISO date of last check by the user (account-level) and source access date |
| `verification_method` | Official docs / account dashboard / measured |
| `known_limits` | Daily/weekly limits, concurrency, idle timeout, storage, region, sandbox, GPU |
| `task_suitability` | Lightweight / medium / heavy; commit-policy status; data-class permission |
| `fallback_options` | Ordered eligible alternatives |
| `status` | available / quota_exhausted / unavailable / restricted / unverified |
| `notes` | Changes, warnings, user overrides |

Rules: quota information must be date-stamped; reverify before assigning heavy or multi-day work; when a provider changes limits, update the registry and the fallback order rather than relying on old numbers; never record tokens/credentials here.

---

## 7. Monitoring and incident handling

- Check quota at assignment and before long sessions; checkpoint at natural boundaries so a quota hit is cheap.
- If a tool stops unexpectedly, treat as quota/interruption and follow §3; do not retry blindly or duplicate work.
- If Codespaces quota is low/exhausted, return to the local environment; committed branch/patch is the transfer medium.
- If the only available tool cannot comply with policy or access the data safely, pause and ask the user; do not bypass controls.
- Track fallback events in the handoff history (reason, from/to tool, time to resume) as evidence for Part 9 and future planning.

---

## 8. Relationship to decisions and pending items

- **D7** (technology defaults, including cloud/sandbox permissions), **D8** (waves and timing) and **Q1–Q17** remain pending/open. Those most relevant here: **Q1** (fix baseline lint/format in untracked eval scripts), **Q3** (repository visibility), **Q9** (first-slice scope), **Q10** (optional Oracle Always Free VM, not required), **Q12** (SentinelMind timing), **Q16** (A5 no-coauthor enforcement) and **Q17** (disposition of uncommitted work). Canonical numbering follows [`APPROVAL_DECISION_REGISTER.md`](../part-04/APPROVAL_DECISION_REGISTER.md).
- No paid commitment is made. The user can override the suggested tool selection at any time; the override is recorded in the task packet and handoff.
- Part 9 tests the same-day fallback path (SIM-07, SIM-08, SIM-10) at simulation/documentation level only; actual account quotas are re-verified before real use.
