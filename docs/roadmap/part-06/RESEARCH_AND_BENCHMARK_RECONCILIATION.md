# Research and benchmark reconciliation

**Status:** Part 6 reconciliation of Part 3 research outputs and the Part 5 benchmark inventory against `idea/` and each other.
**Date:** 2026-12-16
**Canonical docs:** [`docs/research/`](../../research/README.md) — profiles, matrices, registers; raw data [`idea/benchmarks/`](../../01-idea-and-vision/idea/benchmarks/README.md).

---

## 1. Research base verified

- 46 repository comparison rows / 43 unique repos ([`REPOSITORY_COMPARISON.md`](../../research/github-repository-intelligence/REPOSITORY_COMPARISON.md)).
- 28 module research profiles (11 existing + 17 specialised) under [`module-research/`](../../research/module-research/README.md) — each with the 21-field profile and five-level evidence classification.
- Technology decision matrix ([`MODULE_TECHNOLOGY_DECISION_MATRIX.md`](../../research/MODULE_TECHNOLOGY_DECISION_MATRIX.md)) covers every stack choice with licence/resource/approval columns.
- Source register ([`SOURCE_REGISTER.md`](../../research/SOURCE_REGISTER.md)) carries access dates; all research dated 2026-12-16 — point-in-time snapshots, flagged as such.
- Domain sets: DevPilot (18 capability areas, 5 evidence levels), cybersecurity/SentinelMind (S1–S6 gated plan), cloud/DevOps (₹0 workflow).

## 2. Technology recommendation reconciliation

Classification per Part 6 §9 requirements (existing / proposed default / optional / rejected / pending / needs research):

| Technology | Class | Module(s) | Why | Limitations | Licence | Approval |
|---|---|---|---|---|---|---|
| Python 3.12 | Existing + proposed default | All Python modules | Monolith standard; uv workspace | — | PSF | n/a (existing) |
| FastAPI | Existing + proposed default | Central + Python modules | Already in monolith | — | MIT | n/a |
| Pydantic | Existing + proposed default | Contracts/schemas | Already in monolith | — | MIT | n/a |
| uv | Existing + proposed default | All Python repos | Existing toolchain | — | MIT/Apache | n/a |
| pytest | Existing + proposed default | All modules | Existing convention | — | MIT | n/a |
| SQLite + JSONL | Proposed default | Module stores | ₹0, local, no server | Single-writer limits; Postgres parity unverified (A8) | Public domain | Pending D7 |
| NetworkX | Proposed default | M03 graph experiments | Pure Python, CPU-fit | Toy-scale graphs only | BSD | Pending D7 |
| React + TypeScript | Existing — central only | `skylar` UI | Already built | — | MIT | n/a |
| Java 21 / Spring Boot | Proposed — **SentinelMind only** | M14/SentinelMind platform boundary | Spec-defined dual-service boundary | Heavy; gated behind A7+M14 | Various | Pending D3/D7 |
| Ollama local models | Existing | Central/LLM routing | ₹0 local inference | 1b default on this CPU | MIT (Ollama) | n/a |
| Optional providers (cloud LLM etc.) | Optional | E03 router | Existing routing supports them | Keys/cost — never required | Varies | User opt-in only |
| Optional storage (Postgres) | Optional | Central/E10 | `DATABASE_URL` path exists | **Untested locally** — A8 | PostgreSQL licence | Pending A8 |
| Optional GPU execution | Optional | M-modules via free tiers | Kaggle ~30 GPU h/wk, public data only | Quota/session limits; no local CUDA | Varies | Per-use opt-in |
| GitHub Actions CI | Proposed default | All repos | Free tier, Codespaces-compatible | Free quota | — | Pending D8/D10 repo creation |
| Codespaces Free | Proposed verification env | Linux/Postgres/Java checks | ~60 h/mo 2-core | **Not an agent**; hours limited | — | Pending use |
| Security scanning | Proposed (gitleaks existing; Semgrep CE/Trivy optional) | All repos | Supply-chain controls | Semgrep CE/Trivy licence/ops check needed | Mixed | Pending licence check |
| Neo4j/FalkorDB/Redis/vector DBs | **Rejected as defaults** | — | Hardware/licence/ops cost vs benefit | — | Varies | Rejected for defaults; revisit only with evidence |
| AutoGen / LangGraph / CrewAI / Composio | **Rejected** | — | Archived/heavy/framework-lock-in per Part 3 comparison | — | Varies | Rejected (research) |
| Opik/Langfuse heavy observability | **Rejected as default** | — | Resource cost; JSONL+E08 suffice | — | Varies | Rejected for defaults |
| Docker/Kubernetes | **Rejected** | — | Spec + ADR-017: native process, ₹0 | — | — | Rejected |
| Zphisher-derived code | **Rejected** | M14/SentinelMind | Licence contamination risk | — | AGPL concerns | Rejected |

**D7 is pending** — no per-module stack is approved. The matrix above reflects *proposals*.

## 3. Research consistency findings

| Check | Result |
|---|---|
| Conflicting technology recommendations across Parts 3/4/5 | None found — Part 4 roadmap consumes Part 3 matrix; Part 5 standards encode the same defaults |
| Outdated sources | Source register dated; quotas/hardware labelled point-in-time; no stale-version claims found in spot check |
| Licence differences | Consistent: Piper GPL process-boundary (ADR-013), Lessac non-commercial avoided, AGPC/Zphisher rejected, Paperclip MIT notice rule in AGENTS.md |
| Benchmark misinterpretation | Inventory explicitly limits claims to measured single-machine data; blueprint repeats limitations — no extrapolation found |
| Unsupported claims | DevPilot/SentinelMind/M-modules all labelled proposed; research profiles carry evidence levels |
| Resource feasibility conflicts | `MODULE_RESOURCE_FEASIBILITY.md` classes consistent with `MODULE_HARDWARE_FEASIBILITY.md` and setup/environment.md measured baseline |

## 4. Benchmark reconciliation

| Item | State | Evidence |
|---|---|---|
| Raw JSON files | All present in `idea/benchmarks/` (6 JSON + README); two uncommitted (`agent_eval_llama3.2_1b.json` modified, `model_compare.json` untracked) — preserved, not committed | `verified` via git status |
| Inventory | `docs/research/BENCHMARK_INVENTORY.md` indexes all six with methodology, environment, sample-size and limitation notes | `documentation_only` |
| Measured vs estimated | Blueprint and inventory report only measured figures (llama3.2:1b ~12.1 tok/s, 0.47s TTFT; 3b ~5.5 tok/s; voice 2.5s vs 5s target; retrieval 12/12) sourced from Appendix L | `agent_reported` (published spec data; single machine) |
| Limitations preserved | Single-machine, small n, Q4_K_M quantisation, CPU-only, 20.9h outlier in agent_eval 3b, uncommitted files | Preserved verbatim in inventory + blueprint §16 |
| Uncommitted data | Flagged in inventory and blueprint; not treated as committed evidence | `verified` |
| Extrapolation check | No doc converts single-machine results into general claims; estimates always labelled `documentation_only` | Verified by read |

## 5. Findings

| ID | Sev | Finding | Status |
|---|---|---|---|
| P6-R1 | Low | Free-tier quotas (Codespaces ~60h/mo, Kaggle ~30 GPU h/wk) are point-in-time snapshots; could change | Recorded; inventory carries access date |
| P6-R2 | Informational | Security-scanner licence/ops fit (Semgrep CE vs Trivy) not fully resolved in research | Open — flagged for Wave 0/Part 7 check |
| P6-R3 | Medium | Benchmark evidence base is thin for M-module hardware claims (toy/synthetic only) — acceptable for planning, must be re-verified per module at Stage C | Recorded; Stage C gates enforce it |

No research contradiction, licence conflict, or benchmark misuse found.
