# Master Implementation Roadmap

**Status:** Proposed execution strategy (Part 4 planning stage; implementation not started).

---

## 1. Strategic Architecture & Two-Roadmap Structure

The SKYLAR ecosystem will execute along two coordinated tracks:

1. **Roadmap A — Existing SKYLAR Stabilisation (`A1–A9`):** Fix the broken `tasks.py check` baseline (`A1`), reconcile security/README/ledger documentation drift (`A2–A5`), close or formally settle Phase 6B (`A6`) and Phase 12 (`A7`), verify PostgreSQL parity in CI/Codespaces (`A8`), and re-verify the full clean baseline (`A9`).
2. **Roadmap B — Modular Ecosystem Development (`Waves 0–4`):** Build the shared contract and central platform foundation (`Wave 0`), develop and verify standalone modules (`E01–E11`, `M01–M17`) in staged waves under a strict **standalone-first** model, and integrate them into central `skylar` via thin HTTP adapters behind feature flags without rewriting module internals.

```mermaid
flowchart LR
  subgraph RA["Roadmap A: Existing SKYLAR Stabilisation"]
    A1["A1: Fix tasks.py check"] --> A2["A2-A5: Docs, HSTS, Research claim, CI hooks"]
    A2 --> A9["A9: Clean baseline re-verify"]
    A2 --> A7["A7: Phase 12.5-12.8 & Gate 12"]
    A2 --> A8["A8: PostgreSQL CI/Codespaces verify"]
  end

  subgraph RB["Roadmap B: Modular Ecosystem"]
    W0["Wave 0: Contracts, Repo Template, Registry Design"] --> W1["Wave 1: Low-coupling (M12 MVP, E03, E11*, E08, E06, M11, M02, M15)"]
    W1 --> W2["Wave 2: Data & Agent Core (E04, E05, E01, E07, E02)"]
    W2 --> W3["Wave 3: Specialised & Cross-Cutting (M01, M09, M03, E09p, E10p, M13, M14 base)"]
    W3 --> W4["Wave 4: Heavy & Domain Research (M04, M06, M07, M08, M10, M17, M05, M16) + SentinelMind*"]
  end

  A1 -. unblocks extraction .-> W1
  A9 -. required before E03/E11/E08/E06 split .-> W1
  A8 -. required before E10/Wave 2 DB parity .-> W2
  A7 -. required before SentinelMind runtime .-> W4
```

*Note: `E11` extraction depends on approval D1; SentinelMind runtime stays inside `M14`, mock-only, after Phase 12.*

---

## 2. Existing SKYLAR Decomposition Strategy (`E01–E11`)

Existing packages (`backend/packages/*`) and monolithic API logic (`backend/api/skylar_api/main.py`, `db.py`, `models.py`) will be separated using a **Strangler-Port Pattern** rather than a big-bang rewrite:

1. **Preserve working monolith routes:** Existing `/api/*` endpoints in `skylar_api/main.py` stay operational throughout.
2. **Introduce domain ports inside the monolith first:** Separate coupled logic (e.g., `memory/documents.py` from `memory/service.py`; `db.py` queries split into domain repositories; `main.py` route handlers thinned to delegate to services).
3. **Extract cleanly ordered packages first (`Wave 1`):** `E03` (`llm` + embedding interface), `E08` (eval runner), `E06` (`voice` engines), and `E11` (`research`, if D1 approved) already have Python package boundaries and minimal DB coupling.
4. **Extract stateful core modules second (`Wave 2`):** `E04` (memory), `E05` (documents/RAG), `E01` (chat), `E07` (tools/approvals), and `E02` (agent orchestration) move only after `E03` HTTP contract and storage ports are proven.
5. **Keep cross-cutting security & vault authoritative (`Wave 3`):** `E09` exports policy/audit/redaction/backup helpers only while gateway auth, headers, rate limits, kill switch, and approval enforcement stay in central `skylar`. `E10` exports storage ports/migration runners while domain modules own schema semantics and central `skylar` owns the user's vault.
6. **Switch behind feature flags with rollback:** For each extracted `E0x`, central `skylar` keeps the legacy in-process path behind a config flag (e.g., `USE_MODULE_E03=false` -> `true`) until central parity + failure-isolation tests pass. Legacy in-monorepo package code is removed only after explicit user approval following parity verification.

### E11 Boundary Assessment (`skylar-module-research`)

Code inspection of `backend/packages/research/` (`search.py`, `fetch.py`, `pipeline.py`, `verify.py`, `cache.py`) and `backend/api/skylar_api/main.py` confirms Part 1–3 findings:
- `research` has distinct outbound-network egress, SSRF/host-blocking, HTML-stripping, claim-verification, and short-TTL cache responsibilities that are **not** part of `E05` PDF/DOCX document RAG.
- `main.py` imports only `PageFetcher` for `E07`'s `open_url` tool.
- **Recommendation:** Approve D1 (`E11 skylar-module-research`) as an independent boundary, extract it after `A3` (README truth fix) and `E09` egress-policy contract alignment, and keep any new central `/api/research` UI/route as a separate user-approved feature rather than bundling UI expansion into extraction.

---

## 3. Specialised Module Strategy (`M01–M17`)

The 17 specialised modules are **not** monolithic core features required on day one; they are a staged portfolio of independent capabilities:

- **Engineering & Quality Multiplier First (`Wave 1`):** `M12` (Software Engineering + DevPilot MVP), `M11` (LLM Benchmarking), `M02` (Agent Evaluation), and `M15` (Agent Security) directly accelerate verification, prevent coding-agent overclaiming, and catch regressions across all later modules.
- **Core Intelligence Extensions (`Wave 3`):** `M01` (LLM Optimisation — addresses the measured `llama3.2:1b` prefill/token-budget bottleneck), `M03` (Adaptive Memory/GraphRAG — SQLite+NetworkX first, building on `E04`/`E05`), `M09` (Explainable AI), `M13` (Cloud/DevOps static analysis), and `M14` base (Security & Compliance defensive scanning).
- **Domain, Multi-Modal, RL & Heavy Research (`Wave 4`):** `M04`, `M06`, `M07`, `M08`, `M10`, `M17`, `M05`, `M16`, plus SentinelMind `S1–S6` inside `M14`. These modules **must pass Stage C standalone verification with lightweight CPU synthetic demos**, and only those with an explicit user-facing SKYLAR workflow need central UI integration (`Stage D/E`). Research-only prototypes can remain standalone verified repositories without bloating central `skylar` UI.

---

## 4. Repository Count & Staged Creation Strategy

- **Proposed target (pending D2 approval):** 11 existing (`E01–E11`) + 17 specialised (`M01–M17`) + 1 central (`skylar`) = **29 repositories** (28 module repos). SentinelMind stays inside `M14`; DevPilot stays inside `M12` (pending D3 & D4).
- **Maintenance Reality Check:** Creating 28 repositories upfront for a solo developer (2–3 focused hours/day, 5–6 days/week) would generate immediate CI, lockfile, Dependabot/audit, docs, and contract-sync overhead across empty shells.
- **Mandatory Staged Creation Rule:** **Zero repositories are created in Part 4 or before Wave 0.** A new GitHub repository `skylar-module-<name>` is created **just-in-time** only when:
  1. D1–D10 approvals covering that module are recorded;
  2. Wave 0 contract schemas v1, repo template, and CI template are frozen;
  3. All required upstream module contracts are available (or fake-adapter stubbed); and
  4. The user explicitly approves starting that module's Stage B work packet.

| Creation Cohort | Trigger Gate | Repos Created | Cumulative Module Repos |
|---|---|---|---|
| **Cohort 0 (Pre-split)** | Part 4 approval + Wave 0 complete | `0` (central `skylar` only) | `0` |
| **Cohort 1A (First Slice)** | Roadmap A `A1` + Wave 0 Gate | `M12`, `E03`, `E08`, (`E11` if D1 approved) | `3–4` |
| **Cohort 1B (Wave 1 Remainder)** | Cohort 1A Stage C + 1st central adapter proof | `E06`, `M11`, `M02`, `M15` | `7–8` |
| **Cohort 2 (Wave 2 Core)** | Wave 1 Gate + `A8` Postgres verified | `E04`, `E05`, `E01`, `E07`, `E02` | `12–13` |
| **Cohort 3 (Wave 3)** | Wave 2 Gate + `A7` Phase 12 Gate (for `M14`/security) | `M01`, `M09`, `M03`, `E09`*, `E10`*, `M13`, `M14` | `19–20` |
| **Cohort 4 (Wave 4 Research)** | Wave 3 Gate + per-module go/no-go | `M04`, `M06`, `M07`, `M08`, `M10`, `M17`, `M05`, `M16` | `27–28` |

*\*Note: `E09` and `E10` repositories in Cohort 3 hold extracted non-enforcement helpers and storage-port packages/adapters only; central gateway enforcement and vault remain in `skylar`.*

---

## 5. Build, Test, Package, Release & Integration Lifecycle

1. **Build & Package:** Python 3.12 + `uv` (`pyproject.toml` + `uv.lock`) + FastAPI + Pydantic v2; Java 21 + Maven/Gradle only inside `M14/sentinelmind/platform/`. No model weights or large datasets in Git.
2. **Test:** Offline unit tests + pinned contract tests (`contracts/modules/v1/`) + security/redaction/egress tests + clean-clone CPU demo (`scripts/demo.*`) with fake providers.
3. **Release:** Semantic versioning (`VERSION` + `CHANGELOG.md` + immutable tag `vMAJOR.MINOR.PATCH`), separate from common contract version (`1.x`), gated by offline CI (`ruff`, `mypy`, `pytest`, `gitleaks`, `pip-audit`, contract suite).
4. **Integrate:** Central `skylar` pins an exact module version and contract range in `config/modules.yaml`, wires a thin HTTP adapter with scoped bearer token and timeouts, runs central parity/failure-isolation tests, and rolls out behind a feature flag. Module internal source code is **never** edited solely to fit SKYLAR.

---

## 6. Realistic Scope, Deferrals & Non-Negotiables

- **Realistic 6-month target:** Complete Roadmap A, Wave 0 foundation, and Wave 1A (`M12` DevPilot MVP, `E03`, `E08`, `E11` if approved) + central adapter proof for `E03` and `M12`/`E11`.
- **High-risk / Deferred:** `E09`/`E10` helper/port extraction (`Wave 3`), `M16` Video Intelligence (`Wave 4`), `M05` Federated Learning (`Wave 4`), `M07` Multilingual NLP models (`Wave 4`), SentinelMind `S2–S6` runtime (`Wave 4` / post-Phase 12), and MCP server adapters (off by default per D9).
- **Non-negotiable budget & hardware ceiling:** ₹0/month recurring cloud spend; CPU-first demos on 2-core i3-7100U / 16 GB RAM; one heavy workload and one Ollama model at a time; public/synthetic data only on Kaggle/Colab/Codespaces.
