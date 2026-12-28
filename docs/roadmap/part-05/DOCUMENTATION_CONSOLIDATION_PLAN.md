# Documentation consolidation plan and registers

**Status:** Executed as part of Part 5. Records the live baseline, classification of every inspected file, duplicates/overlaps, manifests, benchmark inventory, discrepancies and traceability.
**Baseline commit:** `72edc70` on `main` ("Add per-device tokens with revoke and rate limit"), inspected 2026-12-16.
**Date:** 2026-12-16

---

## 1. Live repository baseline

### 1.1 Git state (verified)

Command: `git status --short && git log --oneline -5 && git branch --show-current` (exit 0).

- Branch: `main`, HEAD `72edc70`.
- Modified (tracked): `idea/benchmarks/agent_eval_llama3.2_1b.json`, `idea/part-10-appendices-g-m.md` (ADR-019..026 additions from Part 2).
- Untracked: `docs/` (entire Part 2–4 documentation tree), `backend/logs/`, `backend/scripts/eval/memories.json`, `backend/scripts/eval_memory.py`, `backend/scripts/model_compare.py`, `idea/benchmarks/model_compare.json`.
- **All preserved untouched.** No reset, clean, checkout or deletion performed.

This matches the Part 4 baseline observation; the only difference is that `docs/` has since grown (this Part 5 work) and remains untracked.

### 1.2 Directory inventory (relevant scope)

| Path | Nature |
|---|---|
| `idea/` | 10 spec parts + `README.md` + `benchmarks/` (6 JSON + README) — SOURCE_SPECIFICATION / BENCHMARK |
| `docs/architecture/` | 14 files — ARCHITECTURE (Part 2) + 5 new Part 5 standards |
| `docs/research/` | ~24 files incl. subfolders — RESEARCH (Part 3) |
| `docs/reports/` | PART_01..04 flat + new `part-05/` — FINAL_REPORT |
| `docs/roadmap/part-04/` | 17 files — ROADMAP (Part 4) |
| `docs/roadmap/part-05/` | this Part 5 set — ROADMAP/ENGINEERING_STANDARD |
| `setup/` | environment.md, free-gpu.md, agentic-ai.md, searxng.md — REFERENCE |
| `modules/sentinelmind/` | spec + research notes only, no runnable code — SOURCE_SPECIFICATION |
| `backend/`, `frontend/` | application code — out of documentation scope |

## 2. `idea/` file classification

| File | Classification | Status | Canonical? |
|---|---|---|---|
| `idea/README.md` | SOURCE_SPECIFICATION (index) | Current | Yes — index of record |
| `idea/part-01-vision.md` … `part-08-time-and-profile.md` | SOURCE_SPECIFICATION | Current | Yes — authoritative spec |
| `idea/part-06-implementation-plan.md` | SOURCE_SPECIFICATION + ledger | Current; Section 16 is sole ledger | Yes — DO NOT EDIT status |
| `idea/part-09-appendices-a-f.md` | SOURCE_SPECIFICATION (SentinelMind spec, architecture of record, security) | Current | Yes |
| `idea/part-10-appendices-g-m.md` | SOURCE_SPECIFICATION + DECISION_RECORD (ADR-001..026) | Modified-uncommitted (ADR-019..026); current | Yes — ADR log of record |
| `idea/benchmarks/*.json` (6 files) | BENCHMARK (raw data) | See §5 | Yes — original data, never edited |
| `idea/benchmarks/README.md` | BENCHMARK (methodology index) | Current | Yes |

## 3. `docs/` file classification and canonical destinations

### docs/architecture/ (Part 2 + Part 5)

| File | Classification | Overlap | Disposition |
|---|---|---|---|
| README.md | ARCHITECTURE index | — | Retain; updated to list Part 5 standards |
| SKYLAR_MASTER_ARCHITECTURE.md | ARCHITECTURE | Lists E/M IDs (catalog overlap is intentional) | Retain — canonical master architecture |
| EXISTING_MODULE_CATALOG.md | ARCHITECTURE | Subject overlap with research profiles (different detail) | Retain — canonical boundary/catalog doc |
| SPECIALISED_MODULE_CATALOG.md | ARCHITECTURE | Same as above | Retain |
| MODULE_REPOSITORY_PLAN.md | ARCHITECTURE + REPOSITORY plan | Naming overlap with research naming standard | Retain — canonical repo plan (proposal) |
| MODULE_API_STANDARD.md | ENGINEERING_STANDARD (proposed contract) | — | Retain — canonical contract doc |
| MODULE_REGISTRY_ARCHITECTURE.md | ARCHITECTURE | — | Retain |
| MODULE_DEPENDENCY_MATRIX.md | ARCHITECTURE | — | Retain |
| MODULE_DATA_OWNERSHIP.md | ARCHITECTURE | — | Retain |
| STANDALONE_EXECUTION_STANDARD.md | ENGINEERING_STANDARD | — | Retain |
| MODULE_SECURITY_STANDARD.md | ENGINEERING_STANDARD | Complementary to research cybersecurity README | Retain — canonical module security standard |
| MODULE_HARDWARE_FEASIBILITY.md | ARCHITECTURE/RESEARCH | Overlaps MODULE_RESOURCE_FEASIBILITY.md | Retain — canonical resource-class labels used by contract |
| MODULE_VERSIONING_AND_RELEASE_POLICY.md | ENGINEERING_STANDARD | — | Retain |
| FINAL_INTEGRATION_STRATEGY.md | ARCHITECTURE/ROADMAP | — | Retain |
| **ENGINEERING_STANDARDS.md** | ENGINEERING_STANDARD (new Part 5) | Consolidates coding/testing/config rules | Created |
| **REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md** | ENGINEERING_STANDARD (new) | Normative layout; plan doc keeps proposal role | Created |
| **API_AND_CONTRACT_ENGINEERING_STANDARD.md** | ENGINEERING_STANDARD (new) | Adds engineering obligations to MODULE_API_STANDARD | Created |
| **SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md** | ENGINEERING_STANDARD (new) | Implementation rules extending MODULE_SECURITY_STANDARD | Created |
| **INTEGRATION_AND_RELEASE_STANDARD.md** | ENGINEERING_STANDARD (new) | Workflow-level integration/release rules | Created |

### docs/research/ (Part 3)

All 24 files classified RESEARCH (or REFERENCE for SOURCE_REGISTER). Retained in place — `docs/research/` is already the canonical research home. Notable overlaps (registered, not merged — different purposes):

- `EXISTING_MODULE_RESEARCH.md` / `SPECIALISED_MODULE_RESEARCH.md` (21-field research profiles) vs architecture catalogs — research evidence vs boundary design; both retained.
- `MODULE_RESOURCE_FEASIBILITY.md` vs `MODULE_HARDWARE_FEASIBILITY.md` — research matrix vs contract-facing resource classes; both retained, cross-linked.
- `REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md` vs `MODULE_REPOSITORY_PLAN.md` — naming research baseline vs proposed plan; both retained.
- `cybersecurity/README.md` vs `MODULE_SECURITY_STANDARD.md` — research findings vs normative standard; both retained.

### docs/reports/

| File | Classification | Disposition |
|---|---|---|
| PART_01_FINAL_REPORT.md … PART_03_FINAL_REPORT.md | FINAL_REPORT | Retain flat (existing convention, links verified) |
| part-04/PART_04_FINAL_REPORT.md | FINAL_REPORT | **Moved** from `docs/reports/PART_04_FINAL_REPORT.md` — internal links were authored for the `part-04/` subdir (37 broken links otherwise); matches `docs/roadmap/part-04/README.md` placement note |
| part-05/PART_05_FINAL_REPORT.md | FINAL_REPORT (new) | Created |

**Naming note:** Parts 1–3 reports sit flat in `docs/reports/` (link-verified); Parts 4+ use `docs/reports/part-NN/PART_NN_FINAL_REPORT.md`, matching each report's authored relative links and the Part 4 placement note. The research README's link to `archive/reports/part-03/` was a broken path — corrected (see §7).

### docs/roadmap/

- `part-04/` (17 files): ROADMAP — retained unchanged.
- `part-05/` (11 files): this Part 5 set — created.

## 4. Duplicate and overlap register

| # | Files | Overlap type | Outcome |
|---|---|---|---|
| O1 | `docs/architecture/EXISTING_MODULE_CATALOG.md` ↔ `docs/research/module-research/EXISTING_MODULE_RESEARCH.md` | Same E01–E11 subjects | NOT merged — catalog = boundary/extraction design; research = 21-field evidence profiles. Cross-linked. |
| O2 | `docs/architecture/SPECIALISED_MODULE_CATALOG.md` ↔ `docs/research/module-research/SPECIALISED_MODULE_RESEARCH.md` | Same M01–M17 subjects | NOT merged — same reasoning as O1. |
| O3 | `docs/architecture/MODULE_HARDWARE_FEASIBILITY.md` ↔ `docs/research/MODULE_RESOURCE_FEASIBILITY.md` | Resource classes for 28 modules | NOT merged — architecture doc defines contract-facing labels; research doc holds feasibility analysis. Cross-linked. |
| O4 | `docs/architecture/MODULE_REPOSITORY_PLAN.md` ↔ `docs/research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md` | Repo names/layout | NOT merged — plan = proposed target pending D2/D10; research = naming analysis baseline. New `REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md` is the normative standard referencing both. |
| O5 | `docs/architecture/MODULE_SECURITY_STANDARD.md` ↔ `docs/research/cybersecurity/README.md` | Security rules | NOT merged — standard vs research findings. New `SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md` adds engineering rules. |
| O6 | `docs/reports/` flat PART_01–04 ↔ `docs/roadmap/part-04/README.md` mention of report placement | Report location convention | Resolved: flat files are canonical; new subdir convention from Part 5. Broken link in research README fixed. |
| O7 | `idea/part-09-appendices-a-f.md` Appendix A (SentinelMind M01–M10) ↔ `docs/architecture/SPECIALISED_MODULE_CATALOG.md` M14 ↔ `modules/sentinelmind/` | SentinelMind naming collision | **Discrepancy registered**: Appendix A uses M01–M10 for SentinelMind *internal* components; Part 2+ uses M01–M17 for specialised modules and places SentinelMind inside M14. Different namespaces — documented, not merged. See §7 D-3. |

No file was deleted. No true byte-level duplicates were found.

## 5. Benchmark inventory

All files in `idea/benchmarks/` inspected directly (JSON parsed for keys/metrics). Raw data remains in `idea/`; the canonical index is `docs/research/BENCHMARK_INVENTORY.md`.

| File | Model/component | Purpose | Environment | Status |
|---|---|---|---|---|
| `token_bench_t1.json` | llama3.2:1b | T1 prompt-shape benchmark (6 shapes × 3 runs) | i3-7100U, no GPU, Ollama Q4_K_M | Complete; reproducible method documented in README |
| `t2_curve.json` | llama3.2:3b, qwen2.5-coder:7b | Prefill/TTFT vs input-length curve (300/1000/2000 tok) | Same machine | Complete |
| `agent_eval_llama3.2_1b.json` | llama3.2:1b | 12-request agent routing/source/citation eval (modified, uncommitted — preserved) | Same | Complete; current working-tree version |
| `agent_eval_llama3.2_3b.json` | llama3.2:3b | Same 12-request eval | Same | Complete; one case timeout recorded (75,293 s) — treat as experimental |
| `long_prompt_llama3.2_1b.json` | llama3.2:1b | Rule-adherence vs prompt length/placement (5 cases) | Same | Complete; small-n experimental |
| `model_compare.json` | llama3.2:1b vs 3b | 10-question accuracy + latency comparison (untracked, new — preserved) | Same | Complete; uncommitted user work |
| `README.md` | — | Methodology: machine, Ollama, Q4_K_M, fixed prompts | — | Current |

Limitations recorded in the index: small case counts, single machine, Q4_K_M only, agent-eval 3b timeout outlier, `model_compare.json` uncommitted. No benchmark was promoted to a verified performance claim beyond its evidence level.

## 6. Move/rename manifest

| Original path | Final path | Reason |
|---|---|---|
| `docs/reports/PART_04_FINAL_REPORT.md` | `docs/archive/reports/part-04/PART_04_FINAL_REPORT.md` | File's internal links were written for the `part-04/` subdir; move fixes 37 broken links and matches the Part 4 README placement note. Content unchanged. |

## 7. Deletion manifest and discrepancy register

### Deletion manifest

**No files deleted.** Every candidate was retained: no byte-level duplicates found; all overlaps are complementary-detail (register §4); all `idea/` files are authoritative source; all benchmark JSONs are unique data.

### Documentation discrepancy register

| # | Discrepancy | Authority | Status |
|---|---|---|---|
| D-1 | `docs/research/README.md` linked `../archive/reports/part-03/PART_03_FINAL_REPORT.md` — file actually at `docs/reports/PART_03_FINAL_REPORT.md` | Live filesystem | **Fixed** — link corrected to `../reports/PART_03_FINAL_REPORT.md` |
| D-2 | Part 4 README/placement note expects the Part 4 report at `docs/archive/reports/part-04/`; the file was actually flat at `docs/reports/` with subdir-relative links (37 broken) | Live filesystem + link check | **Fixed** — moved to `docs/archive/reports/part-04/PART_04_FINAL_REPORT.md`; Parts 1–3 remain flat and link-clean |
| D-3 | SentinelMind internal modules named M01–M10 in `idea/part-09` Appendix A collide visually with specialised modules M01–M17 | `idea/` is authoritative for SentinelMind spec; Part 2 catalogs govern module IDs | Documented: SentinelMind subcomponents keep Appendix A names inside `M14/sentinelmind/`; no rename performed (would edit source spec — prohibited) |
| D-4 | Part 1 found `tasks.py check` failing (ruff errors in untracked `eval_memory.py`, `model_compare.py`); HSTS documented but absent; README claims research route that doesn't exist | Live code vs docs | Recorded — Roadmap A items A1–A3 own these; NOT fixed in Part 5 (code change prohibited). See PART_04_SCOPE_RECONCILIATION.md |
| D-5 | `idea/part-06` ledger has unchecked Phase 6B/12 items while Part 1/4 describe them as open — consistent, but README/status docs drift (Q13/Q14/Q15) | `idea/` ledger is sole authority | Open — owned by Roadmap A, pending user |
| D-6 | `docs/` is entirely untracked in git | Live `git status` | Informational — user decides when to commit; Part 5 made no commits |

## 8. Source-to-document traceability matrix (key subjects)

| Source (doc §) | Subject | Canonical destination | Status |
|---|---|---|---|
| `idea/` all parts | Project scope, requirements, security, ADRs | `idea/` itself (authoritative); derived docs link back | Fully documented as source |
| `idea/part-10` ADR-019..026 | Module architecture decisions | `docs/architecture/*` + ADR log | Documented; approval pending where noted |
| `idea/part-09` App. A | SentinelMind spec | `modules/sentinelmind/` + `docs/research/devpilot`-adjacent M14 research | Spec preserved; implementation not started |
| `idea/part-09` App. F + `part-10` App. J | Security model, threat model | `docs/architecture/MODULE_SECURITY_STANDARD.md`, `SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md` | Fully documented |
| `idea/benchmarks/*` | Performance data | `docs/research/BENCHMARK_INVENTORY.md` → links to raw JSON | Fully indexed |
| Part 2 outputs | Module boundaries, contracts, repos | `docs/architecture/` | Fully documented |
| Part 3 outputs | Research evidence, decisions D1–D10/Q1–Q12 | `docs/research/` + `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md` | Fully documented; all pending |
| Part 4 outputs | Roadmap, waves, gates, Q13–Q17 | `docs/roadmap/part-04/` | Fully documented; all pending |
| Part 5 outputs | Standards + workflow | `docs/architecture/*STANDARD*.md` (5 new), `docs/roadmap/part-05/` | Created this part |
| Engineering workflow (new) | Lifecycle, testing, PR/release, tool coordination | `docs/roadmap/part-05/` | Created this part |

## 9. Decision register reconciliation

All decisions remain **pending** — nothing in Part 5 approves or changes status. Full register: `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md`; research register: `docs/research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md`.

| Decision | Proposal (summary) | Status | Part 5 documents that depend on it |
|---|---|---|---|
| D1 | E11 `skylar-module-research` as 11th existing module | Pending | Lifecycle, wave plans, E11 rows |
| D2 | 28 module repos + central = 29 | Pending | REPOSITORY_AND_MODULE_STRUCTURE_STANDARD, repo plan |
| D3 | SentinelMind inside M14, mock-only | Pending | Security standard §7, M14 rows |
| D4 | DevPilot inside M12, read-only (Option B) | Pending | AI_TOOL_COORDINATION_WORKFLOW, security §7 |
| D5 | Contract v1 (+Part 3 additions), freeze Wave 0 | Pending | API_AND_CONTRACT_ENGINEERING_STANDARD (marked draft) |
| D6 | Scoped per-module bearer tokens | Pending | API standard §4, security §2 |
| D7 | Python 3.12/FastAPI/uv default; SQLite-first; Java only SentinelMind | Pending | ENGINEERING_STANDARDS §2 |
| D8 | Waves 0–4 order, Wave 1A first | Pending | DEVELOPMENT_WORKFLOW, lifecycle |
| D9 | MCP optional/off by default | Pending | API standard §6/§14 |
| D10 | Repo names `skylar-module-*` + docs layout | Pending | REPOSITORY_AND_MODULE_STRUCTURE_STANDARD |
| Q1–Q17 | Baseline fixes, licence, visibility, ports, Phoenix, Semgrep/Trivy, Corsair, Hindsight, Wave 1A scope, Oracle VM, repo profiles, M14/SentinelMind timing, research route, HSTS, Phase 6B, no-coauthor workflow, uncommitted files | All open | Noted where relevant; none resolved by documentation |

**Recommendation vs approval:** every "recommendation" in Parts 3–4 is a proposal. A document existing is not approval. Part 5 created standards describing the *proposed* target; each is labelled with its decision dependencies.

---

## 10. Part 6 update (2026-12-16)

Part 6 completed the report-location standardisation this plan deferred: `PART_01`, `PART_02` and `PART_03` final reports were moved from flat `docs/reports/` into `docs/archive/reports/part-01/`, `part-02/` and `part-03/` respectively — content unchanged, all incoming links updated and re-verified. Every part report (Parts 1–10) now follows `docs/reports/part-NN/PART_NN_FINAL_REPORT.md`, indexed by `docs/reports/README.md`. See `docs/roadmap/part-06/PART_06_CHANGE_REGISTER.md` for the full move manifest.
