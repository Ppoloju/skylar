# SKYLAR MASTER DEVELOPMENT — PART 4 FINAL REPORT
## Comprehensive Implementation Roadmap, Dependency Engineering, Execution Strategy, Resource Feasibility and Development Planning

**Date:** 2026-12-16  
**Repository:** `Ppoloju/skylar` (`d:\skylar`)  
**Branch / Commit Inspected:** `main` @ `72edc70` ("Add per-device tokens with revoke and rate limit")  
**Status:** **Part 4 planning and architecture-delivery stage complete. Zero code implemented, zero repositories created, zero ledger statuses changed, zero commits made. Awaiting user approvals (D1–D10, Q1–Q17) before Part 5.**

---

## A. Executive summary

- **What Part 4 accomplished:** Produced a complete 18-document implementation roadmap package ([`docs/roadmap/part-04/`](../../../roadmap/part-04/README.md) + this consolidated report) transforming Parts 1–3 and a freshly verified repository baseline into a dependency-engineered, ₹0/month execution strategy. Every one of the 28 proposed modules (`E01–E11` + `M01–M17`) now has a 32-field execution profile, dependency classification, security/quality gates, standalone-first verification criteria, central-adapter integration plan, 6-tool coordination model, DevPilot roadmap inside `M12`, SentinelMind isolation inside `M14`, and realistic solo effort scenarios.
- **Overall roadmap recommendation:** Execute a **gated dual-roadmap strategy**:
  1. **Roadmap A (`A1–A9`):** Fix the currently failing `tasks.py check` baseline (`eval_memory.py` and `model_compare.py` Ruff lint/format errors without discarding user eval data), reconcile documentation discrepancies (HSTS absence in `headers.py`, missing `/api/research` route/UI vs `README.md` claim, stale `idea/README.md` and `part-05` tables, missing `.github/workflows/no-coauthor.yml`), verify PostgreSQL in CI/Codespaces, and finish Phase 12 (`12.5–12.8` & Gate 12).
  2. **Roadmap B (`Waves 0–4`):** Freeze Contract v1 + repo/CI templates (`Wave 0`), then execute a disciplined **first slice (`Wave 1A`: `M12 DevPilot MVP`, `E03`, `E08`, plus `E11` if D1 approved, plus central adapter proof)** before creating Wave 1B–4 repositories just-in-time.
- **Whether the project is ready for implementation:** **Not yet.** Implementation is blocked on two mandatory prerequisites: (1) explicit user approval of **D1–D10** and key open questions (**Q1, Q9, Q13–Q17**), and (2) **Roadmap A Task A1** (`tasks.py check` exit 0) before any existing-package extraction begins.
- **Most important constraints:**
  - **₹0/month recurring infrastructure budget** and **2-core i3-7100U / 16 GB RAM / no CUDA / Windows 11** baseline (`setup/environment.md`): CPU synthetic demos mandatory, one heavy workload and one Ollama model at a time, zero Docker/Neo4j/Redis/Opik/Langfuse defaults, Kaggle/Colab optional for public/synthetic GPU runs only.
  - **Solo bandwidth (`10–18` focused hours/week):** Realistic full completion spans **~19–25 months** without SentinelMind (**~22–30 months** with SentinelMind `S1–S6`), making staged repository creation essential.
  - **Strict authority & isolation:** `idea/` remains scope truth; `idea/part-06-implementation-plan.md` remains the sole ledger; SentinelMind stays inside `M14` (`mock_only`, `allowed_hosts: []`, post-Phase 12); DevPilot stays read-only inside `M12` (`Option B`).
- **Decisions still awaiting approval:** All ten Part 3 decisions (**D1–D10**) and 17 open questions (**Q1–Q12** preserved + **Q13–Q17** added for Roadmap A & uncommitted tree handling) remain **unapproved and pending user sign-off**.

---

## B. Source review and evidence

### Exact Reports and Specifications Reviewed
- **Part 1–3 Final Reports (actual paths located on disk):**
  - [`docs/archive/reports/part-01/PART_01_FINAL_REPORT.md`](../part-01/PART_01_FINAL_REPORT.md) *(path updated by Part 6: the file sat directly in `docs/reports/` at Part 4 time and was moved to the canonical `part-01/` subfolder; content unchanged)*
  - [`docs/archive/reports/part-02/PART_02_FINAL_REPORT.md`](../part-02/PART_02_FINAL_REPORT.md) *(path updated by Part 6; content unchanged)*
  - [`docs/archive/reports/part-03/PART_03_FINAL_REPORT.md`](../part-03/PART_03_FINAL_REPORT.md) *(path updated by Part 6; Part 3's own file table always listed this canonical path)*
- **Authoritative Specification (`idea/`):**
  - [`idea/README.md`](../../../01-idea-and-vision/idea/README.md) *(replaces split single `idea.md` since 2 Dec 2026)*
  - [`idea/part-05-repository-and-setup.md`](../../../01-idea-and-vision/idea/part-05-repository-and-setup.md)
  - [`idea/part-06-implementation-plan.md`](../../../01-idea-and-vision/idea/part-06-implementation-plan.md) *(only official ledger)*
  - [`idea/part-07-costs-data-tooling-risks.md`](../../../01-idea-and-vision/idea/part-07-costs-data-tooling-risks.md)
  - [`idea/part-08-time-and-profile.md`](../../../01-idea-and-vision/idea/part-08-time-and-profile.md)
  - [`idea/part-10-appendices-g-m.md`](../../../01-idea-and-vision/idea/part-10-appendices-g-m.md) *(including ADR-001 through ADR-026)*
  - [`setup/environment.md`](../../../../setup/environment.md), [`modules/sentinelmind/README.md`](../../../../modules/sentinelmind/README.md), [`modules/sentinelmind/module.yaml`](../../../../modules/sentinelmind/module.yaml)
- **Part 2 Architecture (`docs/architecture/`):** All 14 files (`README.md`, `SKYLAR_MASTER_ARCHITECTURE.md`, `EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `MODULE_REPOSITORY_PLAN.md`, `MODULE_API_STANDARD.md`, `MODULE_REGISTRY_ARCHITECTURE.md`, `MODULE_DEPENDENCY_MATRIX.md`, `MODULE_DATA_OWNERSHIP.md`, `STANDALONE_EXECUTION_STANDARD.md`, `FINAL_INTEGRATION_STRATEGY.md`, `MODULE_SECURITY_STANDARD.md`, `MODULE_HARDWARE_FEASIBILITY.md`, `MODULE_VERSIONING_AND_RELEASE_POLICY.md`).
- **Part 3 Research (`docs/research/`):** `README.md`, `RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md`, `MODULE_DEVELOPMENT_ROADMAP.md`, `REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md`, `SOURCE_REGISTER.md`, `RISK_REGISTER.md`, `MODULE_RESOURCE_FEASIBILITY.md`, `MODULE_TECHNOLOGY_DECISION_MATRIX.md`, `github-repository-intelligence/*`, `devpilot/*`, `ai-agents/README.md`, `memory-and-rag/README.md`, `llm-optimisation/README.md`, `cybersecurity/README.md`, `cloud-and-devops/README.md`, and `module-research/*` (all 28 profiles).
- **Live Code & Config Inspected:** `README.md`, `AGENTS.md`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `backend/pyproject.toml`, `backend/.env.example`, `backend/scripts/tasks.py`, `backend/scripts/eval_memory.py`, `backend/scripts/model_compare.py`, `backend/api/skylar_api/main.py`, `headers.py`, `db.py`, `models.py`, `backend/packages/core/core/config.py`, `frontend/package.json`, `frontend/src/App.tsx`, `idea/benchmarks/model_compare.json`, and `git diff idea/benchmarks/agent_eval_llama3.2_1b.json`.

### Repository Commit, Branch & Working Tree Condition (2026-12-16)
- **Branch / Commit:** `main` @ `72edc70`, tracking `origin/main` (`remotes/origin/4-track-the-seven-remaining-hardening-tasks` also present).
- **Pre-existing Uncommitted Work (Preserved Untouched):**
  - Modified: `idea/benchmarks/agent_eval_llama3.2_1b.json` (updated live run timestamp `2026-12-16T02:51:51+00:00`: 2/6 objective checks passed, 2 runs hit 4000-token budget stop, `review_memory` added to `approved_tools`).
  - Modified: `idea/part-10-appendices-g-m.md` (+48 lines adding ADR-019..026 from Part 2).
  - Untracked: `backend/logs/`, `backend/scripts/eval/memories.json`, `backend/scripts/eval_memory.py`, `backend/scripts/model_compare.py`, `idea/benchmarks/model_compare.json`, and `docs/` (Parts 1–4).

### Missing / Inaccessible Sources & Evidence Limits
- **No missing Part 1–3 documents** (all located despite minor path variations noted above).
- **Hardware CIM query (`Get-CimInstance`)** returned `CimException` inside the sandbox; hardware specs rely on `setup/environment.md` (**Verified in a previous report only**), supplemented by live PATH checks (`uv 0.11.19`, `Python 3.12.13`, `Node v24.12.0`, `npm 11.6.2`, `ollama.exe`, `java.exe` JDK 21.0.11.10; `psql` and `mvn` absent).
- **Checks NOT re-executed in Part 4:** Playwright E2E (`14` tests), `tasks.py security`, `clean_check.py`, `gitleaks.sh` scan, live Ollama/SearXNG/voice/real-phone runs, and PostgreSQL tests (`psql` absent). Those remain **Verified in a previous report only** or **Unknown** locally.
- Every finding in [`CURRENT_PROJECT_BASELINE.md`](../../../roadmap/part-04/CURRENT_PROJECT_BASELINE.md) is tagged explicitly (`Verified in the current repository`, `Verified in a previous report only`, `Reported by an agent but not independently verified`, `Inferred`, or `Unknown`).

---

## C. Current project condition

- **Existing application health:** Core modular monolith (`skylar_api` + 8 packages) is functional on SQLite. In live Part 4 checks on 2026-12-16:
  - `cd backend; uv run mypy` -> **PASSED** (`Success: no issues found in 63 source files`).
  - `cd backend; uv run pytest -q` -> **PASSED** (`726` tests: `725 passed, 1 skipped` Windows symlink case, `3m13s` alongside mypy).
  - `cd frontend; npm test` -> **PASSED** (`12` Vitest files, `51` tests in `110.52s`).
  - `cd frontend; npm run build` -> **PASSED** (`tsc --noEmit && vite build`, 34 modules, `258.95 kB` main bundle in `4.83s`).
  - `cd backend; uv run python scripts/tasks.py check` -> **FAILED (exit 1)** at `ruff check .` due to 6 lint errors (`I001`, 2×`B905`, `E501` in untracked `scripts/eval_memory.py`; 2×`E501` in `scripts/model_compare.py`). `ruff format --check .` also failed (`2 files would be reformatted, 181 already formatted`).
- **Existing unfinished work & documentation drift:**
  - `main.py` imports only `from research import PageFetcher`; zero `/api/research` routes or Research UI tab exist, contradicting `README.md` line 33.
  - `headers.py` emits **6 security headers** (`CSP`, `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options`, `Cross-Origin-Opener-Policy`, `Permissions-Policy`) — Part 1 counted 5 — and **zero `Strict-Transport-Security` (HSTS)** header despite Phase 11.5 claiming HSTS.
  - `.github/workflows/no-coauthor.yml` and `backend/scripts/sync_agent_rules.py` (documented in `idea/part-07` Section 19) **do not exist** in the repo.
  - Phase 6B (`6B.1–6B.7` Figma art & Gate 6B real-mic bullet) and Phase 12 (`12.5–12.8` & Gate 12) remain open `[]` in `part-06-implementation-plan.md`.
  - `idea/README.md` (257 tests, Phase 8 next), `part-05` 15.7, and Part 6 follow-up summary table rows 5 & 11 remain stale/contradictory.
- **Readiness summary:**
  - **Existing module extraction readiness:** `0/11` extracted; `E03`, `E06`, `E08`, `E11` have clean package boundaries once `A1/A9` pass; `E01/E04/E05/E07/E02` require `main.py`/`db.py` port splits; `E09/E10` must remain centrally enforced until Wave 3.
  - **Specialised module readiness:** `17/17` research-profiled; `0/17` implemented, verified, or integrated.
  - **Central-platform readiness:** Has composition-root (`app.state`), SHA-256 device token hashing (`devices.py`), `KillSwitch`, `DBAuditLog`, and `ConcurrencyLimiter`, but **zero module registry, `ModuleClient`, scoped module tokens, or heavy-slot scheduler** exist today.

---

## D. Master implementation roadmap

1. **Roadmap A — Existing SKYLAR Stabilisation (`A1–A9`):** Restore `tasks.py check` (`A1`), reconcile HSTS & `ANTHROPIC_API_KEY` (`A2`), resolve `README` research claim (`A3`), update stale doc tables (`A4`), add `no-coauthor.yml` & rule-sync (`A5`), close/settle Phase 6B (`A6`), complete Phase 12 `12.5–12.8` + Gate 12 (`A7`), verify PostgreSQL in CI/Codespaces (`A8`), and run clean baseline security/E2E/clean-check (`A9`). Details: [`EXISTING_SKYLAR_STABILISATION_ROADMAP.md`](../../../roadmap/part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md).
2. **Roadmap B — Modular Ecosystem (`Waves 0–4`):**
   - **Wave 0 (`10–15 fd`):** Freeze Contract v1 schemas, SSE/async/idempotency/provenance specs, contract test kit, repo/CI templates, Stage C template, and central registry/token design.
   - **Wave 1A (`30–46 fd`):** `M12` DevPilot MVP + `E03` + `E08` + (`E11` if D1 approved) + central `ModuleClient` / registry proof (`C1`) behind feature flags.
   - **Wave 1B (`35–55 fd`):** `E06` Voice + `M11` + `M02` + `M15` + `M12 1.1`.
   - **Wave 2 (`62–91 fd` + central `C2`):** `E04` -> `E05` -> `E01` -> `E07` -> `E02` (after `A8` Postgres parity).
   - **Wave 3 (`94–145 fd` + central `C3`):** `M01`, `M09`, `M03`, `E09` non-enforcement helpers, `E10` storage ports, `M13`, `M14` base.
   - **Wave 4 (`100–152 fd` + SentinelMind `40–70 fd`):** `M04`, `M06`, `M07`, `M08`, `M10`, `M17`, `M05`, `M16`, plus SentinelMind `S1–S6` inside `M14` (gated behind `A7` Phase 12 Gate).
3. **Just-in-Time Repository Creation:** **0 repos created before Wave 0.** Repos are created per cohort (`Cohort 1A = 3–4` -> `1B = 7–8` -> `2 = 12–13` -> `3 = 19–20` -> `4 = 27–28` max) only after approvals and upstream prerequisites pass.
4. **Critical Path:** `D1–D10 Approvals` -> `Roadmap A (A1, A9)` -> `Wave 0` -> `E03` -> `E04/E05 & E07` -> `E02` -> `E09p/E10p` -> `Central Stage E`. Details: [`MASTER_IMPLEMENTATION_ROADMAP.md`](../../../roadmap/part-04/MASTER_IMPLEMENTATION_ROADMAP.md), [`DEVELOPMENT_WAVES_AND_MILESTONES.md`](../../../roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md).

---

## E. Module-by-module roadmap

All **28 modules (`E01–E11`, `M01–M17`)** have complete **32-field execution roadmaps** plus the **16-item standard repository template** in [`MODULE_BY_MODULE_ROADMAP.md`](../../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md).

- **Existing Boundaries (`E01–E11`):** `E03`, `E06`, `E08`, `E11` (pending D1) extract in Wave 1; `E04`, `E05`, `E01`, `E07`, `E02` in Wave 2; `E09` helpers and `E10` storage ports in Wave 3 while central gateway enforcement and vault stay in `skylar`.
- **Specialised Modules (`M01–M17`):** `M12` MVP (`Wave 1A`) and `M11`/`M02`/`M15` (`Wave 1B`) serve as early quality/security multipliers; `M01`/`M09`/`M03`/`M13`/`M14` base (`Wave 3`) extend core intelligence; `M04–M08`/`M10`/`M16`/`M17` (`Wave 4`) require offline CPU synthetic demos and optional central UI integration only where justified.
- **DevPilot Treatment (`M12`, pending D4 Option B):** Read-only 18-capability engineering intelligence subsystem inside `M12 skylar-module-software-engineering`, enforcing the 5 evidence levels (`verified`..`unverified`), zero repo edits/commits/script execution, delivered in MVP (`Wave 1A`), 1.1 (`Wave 1B/2`), and 1.2 (`Wave 2/3`). See [`DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md`](../../../roadmap/part-04/DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md).
- **SentinelMind Treatment (`M14`, pending D3):** Remains a mock-only, public/synthetic-data subproject inside `M14` (`sentinelmind/`), preserving `allowed_hosts: []`, Python AI (`8710`) + Java 21 Spring Boot (`8711`), its own git-ignored `data/`, and gated strictly behind `M14` base and **Phase 12 Gate (`A7`)**.
- **Acceptance Gates (`Stage A–F`):** Every module must pass `Stage A` (scope/contract approved) -> `Stage B` (repo/architecture) -> `Stage C` (standalone clean-clone + CPU demo + offline tests) -> `Stage D` (security/licence review) -> `Stage E` (central adapter + regression + failure isolation) -> `Stage F` (SemVer release & pin). `part-06-implementation-plan.md` is updated only after `Stage E` / verified checks pass.

---

## F. Dependency and integration report

- **Dependency Matrix & Graph:** Complete 10-type dependency matrix across all 28 modules, critical-path Mermaid diagram, and overlap-ownership enforcement table are in [`DEPENDENCY_AND_CRITICAL_PATH.md`](../../../roadmap/part-04/DEPENDENCY_AND_CRITICAL_PATH.md).
- **Standalone-First Model & Contract v1:** Every module runs standalone on `127.0.0.1` with fake providers/fixtures, module-prefixed `.env.example`, graceful missing-optional-dependency handling, `<1s` `/health` without model loads, uniform error envelope, and clean-clone Stage C proof. Part 2 HTTP v1 (`/health`, `/capabilities`, `/v1/execute`, `/v1/status/{id}`, `/cancel`) is retained with Part 3 additions frozen in Wave 0 (SSE stream events, `Idempotency-Key`/`409`, `UntrustedText`/provenance/evidence fields, `ttl_s >= 3600`, scoped loopback bearer tokens, `X-SKYLAR-Trace-ID`, and pytest contract-test kit).
- **5-Layer Integration Separation:** (1) Module internal logic (*never edited for SKYLAR integration*), (2) Module public Contract v1, (3) Central thin adapter (`skylar_api/adapters/`), (4) Central registry/policy/scheduler (`config/modules.yaml`), and (5) Contract & central integration tests.
- **Failure Isolation, Versioning & Central Evolution:** Central `skylar` evolves in three lean increments (`C1–C3`, [`CENTRAL_SKYLAR_PLATFORM_ROADMAP.md`](../../../roadmap/part-04/CENTRAL_SKYLAR_PLATFORM_ROADMAP.md)) covering all 21 platform capabilities: circuit breakers, cooperative cancel via `KillSwitch`, single-heavy-workload slot mutex, SemVer pins (`>=1.0 <2.0` contract check at registration, never auto-upgraded), feature-flag rollouts, and instant pin rollback. Details: [`STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md`](../../../roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md).

---

## G. Technology, security and resource feasibility

- **Technology & Licensing:** Python 3.12 + FastAPI + Pydantic v2 + `uv` + `pytest` + SQLite/JSONL/NetworkX default; React 19/TS stays central; Java 21 Spring Boot restricted to `M14/sentinelmind/platform/`. Avoid AutoGen (archived), LangGraph/CrewAI/Opik/Langfuse/Neo4j/FalkorDB/Redis as defaults. Enforce `docs/licence-assessment.md` (Piper stays separate process per ADR-013 GPL-3.0 boundary; Lessac voice restricted to non-commercial prototype; reject Zphisher & AGPL code copying).
- **Security Controls (`E09` / `M14` / `M15`):** Enforces all 21 controls in [`SECURITY_AND_QUALITY_GATES.md`](../../../roadmap/part-04/SECURITY_AND_QUALITY_GATES.md): SHA-256 hashed per-module scoped bearer tokens, loopback-first binding, default-deny egress (`allowed_hosts: []`), `Workspace` real-path/symlink confinement, secret redaction, `UntrustedText` + `RunTaint` lethal-trio, single-use argument-bound approvals, Gitleaks + `pip-audit` + optional Trivy/Semgrep CE, aligned with OWASP ASVS 5.0.0, AISVS 1.01, and LLM/Agentic Top 10 2026.
- **Hardware & ₹0/month Feasibility:** Respects i3-7100U (2 cores, 16 GB RAM, no CUDA, Windows 11): `FakeProvider` & synthetic CPU fixtures in CI/default demos; sequential test execution; `OLLAMA_MAX_LOADED_MODELS=1` (`llama3.2:1b` chat default); zero paid APIs or trial-credit dependencies; GitHub Actions CI, Codespaces Free (~60h 2-core/mo) for Linux/Postgres/Java checks, and Kaggle Free (~30 GPU h/week, public/synthetic only) for Wave 4/SentinelMind GPU experiments. Details: [`TECHNOLOGY_LICENCE_AND_RESOURCE_PLAN.md`](../../../roadmap/part-04/TECHNOLOGY_LICENCE_AND_RESOURCE_PLAN.md).

---

## H. Engineering effort and schedule

At the solo pace of **2–3 focused hours/day, 5–6 days/week** (`~5.5 focus-days/week`):

| Milestone / Scenario | Best-Case | Realistic | Conservative |
|---|---|---|---|
| **MS1: Stabilised Monolith & Wave 0** (`Roadmap A` + `Wave 0`) | ~1.0 month | **~1.5 months** | ~2.0 months |
| **MS2: First Usable Slice** (`MS1` + `Wave 1A`: `M12 MVP`, `E03`, `E08`, `E11*`, `C1`) | ~3.0 months | **~4.5–5.5 months** | ~6.5–7.5 months |
| **MS3: Verified Core & Mobile** (`Wave 1B` + `Wave 2` + `A7` Phase 12 + `A8` Postgres) | ~7.5 months | **~10–13 months** | ~15–18 months |
| **MS4: Optimised Intelligence & Security Base** (+ `Wave 3`) | ~11 months | **~15–19 months** | ~22–26 months |
| **MS5a: All 28 Modules (without SentinelMind)** (+ `Wave 4`) | ~14–16 months | **~19–25 months** | ~28–34 months |
| **MS5b: Full Ecosystem + SentinelMind `S1–S6`** | ~16–18 months | **~22–30 months** | ~32–39 months |

Evaluation of Part 3's 16–26 month estimate confirms its raw module sum (`339–517 fd`) matches our Best-to-Realistic module-only window, while accounting explicitly for Roadmap A (`12–22 fd`), integration (`50–90+ fd`), multi-repo security/maintenance overhead (`35–65 fd`), and SentinelMind (`40–70 fd`) yields **~22–30 months** realistic for the entire portfolio. Details: [`EFFORT_ESTIMATES_AND_TIMELINE.md`](../../../roadmap/part-04/EFFORT_ESTIMATES_AND_TIMELINE.md).

---

## I. AI development-tool strategy

The fixed six-tool roster is allocated explicitly without assuming shared state ([`AI_DEVELOPMENT_TOOL_ALLOCATION.md`](../../../roadmap/part-04/AI_DEVELOPMENT_TOOL_ALLOCATION.md)):

- **Freebuff:** Lightweight bounded scripts, lint fixes (`A1`), small fixtures/tests (subject to regional quota/mode verification).
- **Devin:** Larger delegated standalone multi-file modules (`M12` collectors, `M02`, `M11`) on isolated branches (author hygiene verified).
- **GitHub Copilot:** Interactive VS Code coding, PR/diff reviews, unit/contract test authoring.
- **GitHub Codespaces:** Reproducible cloud Linux/Postgres/Java verification environment (**not** an autonomous coding agent; manual stop, ~60h/mo free 2-core quota caveat).
- **Antigravity:** Core architecture, security/port refactoring (`E03`, `E07`, `E02`, `E09`), central `ModuleClient` adapters, Roadmap A/Wave 0 verification.
- **Google Jules:** Asynchronous well-scoped standalone module PRs (`M09`, `M08`, `M15` fixtures) on dedicated branches.

Coordination prevents duplicate work via **9 coordination structures** (Tool, Module, Capability Ownership, Task, Dependency, Active-Work lock, Approval registries + read-only link to `part-06` ledger + immutable Evidence store), **13-field Task Packets**, **one implementation owner per task/branch**, and mandatory independent post-edit verification (`M12` DevPilot + peer/human command re-run).

---

## J. Risks and unresolved decisions

- **Top Technical, Security, Resource & Maintenance Risks (`RR-01`–`RR-18` in [`ROADMAP_RISK_REGISTER.md`](../../../roadmap/part-04/ROADMAP_RISK_REGISTER.md)):**
  - `RR-01` / `RR-02`: `E09`/`E10`/`E02` extraction coupling & security enforcement regression.
  - `RR-03` / `RR-04` / `RR-05` / `RR-06`: Contract drift, cross-module DB/vault leakage, scoped-token leakage, SSRF/egress bypass.
  - `RR-07` / `RR-18` / `RR-19`: AI coding-tool task duplication, stale/skipped test overclaiming, stale README/ledger docs.
  - `RR-08`: Untrusted repo/doc execution in `M12`/`E05`/`E11`.
  - `RR-09` / `RR-10`: Licence contamination (AGPL/SSPL/ELv2/GPL/Lessac) & data migration loss (`A8` Postgres parity).
  - `RR-11` / `RR-12` / `RR-13`: 2-core/16 GB RAM limits, free-tier quota shifts, 29-repo solo maintenance overload.
  - `RR-14` / `RR-15` / `RR-16`: Current `A1` `tasks.py check` failure, `llama3.2:1b` agent token-budget ceiling, SentinelMind premature/live-action creep.

- **Unresolved Decisions (`D1–D10`) & Open Questions (`Q1–Q17`) in [`APPROVAL_DECISION_REGISTER.md`](../../../roadmap/part-04/APPROVAL_DECISION_REGISTER.md):**
  - **D1:** Approve `E11 skylar-module-research` boundary — *Pending*.
  - **D2:** Approve 28-module / 29-repo target with staged creation — *Pending*.
  - **D3:** Confirm SentinelMind stays inside `M14` (mock-only, post-Phase 12) — *Pending*.
  - **D4:** Approve DevPilot inside `M12` (Option B) — *Pending*.
  - **D5:** Approve Contract v1 + Part 3 additions & Wave 0 freeze — *Pending*.
  - **D6:** Approve scoped per-module bearer tokens on loopback — *Pending*.
  - **D7:** Approve per-module tech stacks & SQLite-first policy — *Pending*.
  - **D8:** Approve Waves 0–4 order (`Wave 1A` first slice + `E09`/`E10` Wave 3 helpers/ports) — *Pending*.
  - **D9:** Confirm MCP remains optional & off by default — *Pending*.
  - **D10:** Approve canonical repo names & documentation layout — *Pending*.
  - **Q1–Q12** preserved verbatim; **Q13–Q17** added covering `README` research claim (`A3`), HSTS (`A2`), Phase 6B closure (`A6`), missing `no-coauthor.yml` / `sync_agent_rules.py` (`A5`), and uncommitted Git working-tree handling.

---

## K. Repository changes and documentation inventory

### Created Files (18 Part 4 Deliverables)
1. `docs/roadmap/part-04/README.md`
2. `docs/roadmap/part-04/CURRENT_PROJECT_BASELINE.md`
3. `docs/roadmap/part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md`
4. `docs/roadmap/part-04/MASTER_IMPLEMENTATION_ROADMAP.md`
5. `docs/roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md`
6. `docs/roadmap/part-04/DEPENDENCY_AND_CRITICAL_PATH.md`
7. `docs/roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md`
8. `docs/roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md`
9. `docs/roadmap/part-04/CENTRAL_SKYLAR_PLATFORM_ROADMAP.md`
10. `docs/roadmap/part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`
11. `docs/roadmap/part-04/AI_DEVELOPMENT_TOOL_ALLOCATION.md`
12. `docs/roadmap/part-04/DEVPILOT_ENGINEERING_INTELLIGENCE_ROADMAP.md`
13. `docs/roadmap/part-04/SECURITY_AND_QUALITY_GATES.md`
14. `docs/roadmap/part-04/TECHNOLOGY_LICENCE_AND_RESOURCE_PLAN.md`
15. `docs/roadmap/part-04/EFFORT_ESTIMATES_AND_TIMELINE.md`
16. `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md`
17. `docs/roadmap/part-04/ROADMAP_RISK_REGISTER.md`
18. `docs/archive/reports/part-04/PART_04_FINAL_REPORT.md` *(canonical location per Section 19; indexed from `docs/roadmap/part-04/README.md` without duplicate copy)*

### Confirmation of Non-Modification
- **Modified existing files:** **None** by Part 4.
- **Application code, tests, dependencies, configs, migrations, ADRs (`idea/part-10`), official ledger (`idea/part-06-implementation-plan.md`), pre-existing uncommitted user files (`eval_memory.py`, `model_compare.py`, `agent_eval_llama3.2_1b.json`, etc.):** **All untouched.**
- **GitHub repositories created / commits made:** **Zero.**

---

## L. SKYLAR MASTER DEVELOPMENT CHECKPOINT

- **Master project:** SKYLAR MASTER DEVELOPMENT (`Ppoloju/skylar`)
- **Current part:** Part 4 — Implementation Roadmap, Dependency Engineering, Execution Strategy, Resource Feasibility and Development Planning
- **Completed parts:** Part 1 (Existing Project Audit), Part 2 (Modular Architecture), Part 3 (Technical Research & OSS Intelligence), **Part 4 (Implementation Roadmap & Feasibility — awaiting user review)**
- **Part 4 status:** **Completed (planning documentation only).**
- **Repository baseline:** `main` @ `72edc70` with preserved uncommitted benchmark/eval/Part 2 ADR edits; `mypy` (63 files), `pytest` (725 passed, 1 skipped), `vitest` (51 passed), and `vite build` pass individually; `tasks.py check` fails at Ruff on 2 untracked scripts (`eval_memory.py`, `model_compare.py`).
- **Number of existing module boundaries:** **11 proposed (`E01–E11`; `E11` pending D1 approval)**.
- **Number of specialised modules:** **17 proposed (`M01–M17`; SentinelMind inside `M14`; DevPilot inside `M12`)**.
- **Proposed repository count:** **28 module repositories + 1 central `skylar` = 29 total (unapproved, staged creation)**.
- **Architecture decisions remaining unapproved:** **D1, D2, D3, D4, D5, D6, D7, D8, D9, D10** (plus **Q1–Q17**).
- **Modules planned but not implemented:** **All 28 (`E01–E11` exist only inside the `skylar` monolith; `0/28` standalone module repos exist; `0/17` specialised modules implemented)**.
- **Any code changed?** **No.**
- **Any repositories created?** **No.**
- **Implementation ledger changed?** **No.**
- **Commit made?** **No.**
- **Top blockers:**
  1. Unapproved decision register (**D1–D10**, **Q1**, **Q9**, **Q13–Q17**).
  2. Failing `tasks.py check` baseline due to untracked scripts (**Roadmap A Task A1**).
  3. Unfrozen Wave 0 Contract v1 JSON schemas & contract test fixtures (**D5/D6**).
  4. Documentation/code discrepancies (HSTS in `headers.py`, `README` web-research claim, missing `no-coauthor.yml`).
  5. Phase 12 (`12.5–12.8` / Gate 12) & PostgreSQL parity (`A8`) open for later Core/SentinelMind gates.
- **Next recommended step:** User reviews Part 4, records explicit decisions on **D1–D10** and **Q1, Q9, Q13–Q17**, and authorises **Part 5** (Detailed Engineering Specification / Wave 0 Foundation Contract Design or Roadmap A `A1–A5` execution).
- **Whether Part 5 can begin:** **Conditionally yes — ONLY after explicit user approval of D1–D10 and Part 5 scope.** Do not start Part 5 or implementation automatically.

---

## M. Handover to the next part (Part 5)

### What Part 5 Should Read First
1. [`docs/archive/reports/part-04/PART_04_FINAL_REPORT.md`](PART_04_FINAL_REPORT.md) (this report) and [`docs/roadmap/part-04/README.md`](../../../roadmap/part-04/README.md).
2. [`docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md`](../../../roadmap/part-04/APPROVAL_DECISION_REGISTER.md) (check which D1–D10 and Q1–Q17 decisions the user approved).
3. [`docs/roadmap/part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md`](../../../roadmap/part-04/EXISTING_SKYLAR_STABILISATION_ROADMAP.md) & [`CURRENT_PROJECT_BASELINE.md`](../../../roadmap/part-04/CURRENT_PROJECT_BASELINE.md).
4. [`docs/roadmap/part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`](../../../roadmap/part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md), [`CENTRAL_SKYLAR_PLATFORM_ROADMAP.md`](../../../roadmap/part-04/CENTRAL_SKYLAR_PLATFORM_ROADMAP.md), and [`MODULE_BY_MODULE_ROADMAP.md`](../../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md).
5. [`idea/part-06-implementation-plan.md`](../../../01-idea-and-vision/idea/part-06-implementation-plan.md) & [`idea/part-10-appendices-g-m.md`](../../../01-idea-and-vision/idea/part-10-appendices-g-m.md).

### What Part 5 Must Preserve
- `idea/` as scope truth and `idea/part-06-implementation-plan.md` as the **only** implementation ledger (no ticking boxes without passing checks).
- Working `v0.1-prototype` SKYLAR monolith, all passing tests (`725` pytest + `51` Vitest + `14` Playwright), and existing security controls.
- Pre-existing uncommitted user files (`agent_eval_llama3.2_1b.json`, `eval_memory.py`, `model_compare.py`, `eval/memories.json`, `model_compare.json`, `backend/logs/`) unless explicitly disposed by the user.
- ₹0/month budget, i3-7100U / 16 GB RAM limits, SentinelMind mock-only isolation inside `M14`, DevPilot read-only isolation inside `M12`, and zero AI co-author commit trailers.

### What Part 5 Should Produce (Once Authorised)
1. **Record User Approvals:** Log formal ADRs/decisions for approved D1–D10.
2. **Execute Approved Roadmap A Stabilisation (`A1–A5, A9`):** Restore `tasks.py check` exit `0`, reconcile HSTS/`README`/Part 5–6 doc drift, add `.github/workflows/no-coauthor.yml` + rule-sync.
3. **Build Wave 0 Frozen Foundation in Central `skylar`:** Exact `contracts/modules/v1/` JSON Schemas (including SSE stream, async task, idempotency, untrusted/provenance, 5-level evidence), reusable pytest contract-test kit, repository & CI templates, Stage C verification template, and central `config/modules.yaml` + scoped-token design.
4. **Prepare Wave 1A Task Packets:** Detailed Task Packets for `M12` DevPilot MVP, `E03` extraction, `E08` cleanup/wrapper, (`E11` if D1 approved), and Central Adapter Proof (`C1`).

### Decisions Part 5 Depends On
- **Hard Dependencies:** **D2, D4, D5, D6, D7, D8, D10**, plus **Q1 (`A1`)**, **Q9 (Wave 1A slice)**, **Q13 (`A3`)**, **Q14 (`A2`)**, **Q16 (`A5`)**, **Q17 (working-tree handling)**.
- **Module-Specific Dependency:** **D1** (blocks `E11`), **D3** (blocks `M14` SentinelMind layout), **D9** (freezes `/capabilities` `mcp` flag).

### What Must NOT Be Implemented Yet Without Explicit Separate Authorisation
- Do **not** create all 28 module repositories at once.
- Do **not** extract `E09` / `E10` / `E01` / `E02` / `E04` / `E05` / `E07` in Wave 1.
- Do **not** start SentinelMind runtime (`S2–S6`) before Phase 12 Gate (`A7`) and `M14` base.
- Do **not** start Wave 4 heavy modules (`M04–M08`, `M10`, `M16`, `M17`) or enable MCP servers.

### Connection to the Ten-Part SKYLAR Process
- Roadmap A (`A1–A9`) directly closes the remaining honest gaps in **Part 6 (`idea/part-06-implementation-plan.md`)** Phases 6B, 8, 11, and 12 and aligns **Part 5 (`15.7`)** and **Part 7 (`Section 19` commit hygiene)**.
- Part 5 of SKYLAR Master Development builds on the **Part 1 (Audit) -> Part 2 (Architecture) -> Part 3 (Research) -> Part 4 (Roadmap)** chain, turning the Wave 0 design and approved Wave 1A slice into verified, ledger-honest engineering artifacts.
