# SKYLAR MASTER DEVELOPMENT — PART 3 FINAL REPORT

**Comprehensive Technical Research, Open-Source Intelligence, Architecture Validation and Development Blueprint**

Date: **2026-12-16**  
Status: **Part 3 research and documentation complete; awaiting approval. No implementation started.**

Authoritative sources unchanged:
- Scope: `idea/` (specification index `idea/README.md`).
- Implementation ledger: `idea/part-06-implementation-plan.md` (no box changed).
- Architecture baseline: `docs/architecture/` (Part 2, unchanged).
- ADR log: `idea/part-10-appendices-g-m.md` (unchanged by Part 3).

---

## A. Completion status

| Branch | Topic | Status | Evidence / limits |
|---|---|---|---|
| A | Master architecture validation | **Completed** | Validated 14 Part 2 architecture docs against current repository and research. Found contract gaps, overlap risks, cross-cutting extraction risks and maintenance burden. No runtime prototype built. |
| B | Open-source repository intelligence | **Completed with limitations** | 46 comparison rows covering 43 unique repositories/libraries/standards from the brief plus AISVS. Verified from official repository pages, GitHub API metadata and official docs on access date. No repo cloned, built or audited. Activity/quota data is point-in-time. Ambiguous names marked. |
| C | DevPilot research and design | **Completed** | 18 capability areas, evidence model, read-only architecture and Option A/B/C decision. Recommendation: inside M12. No code exists. |
| D | AI agent architecture and orchestration | **Completed** | E02 versus central registry boundary, checkpoint/idempotency, approvals, observability, framework decisions. |
| E | Memory, RAG and knowledge intelligence | **Completed** | Ownership E04/E05/M03/M04, SQLite-first graph, temporal provenance, hybrid retrieval limits. |
| F | Token efficiency and LLM optimisation | **Completed** | Findings plus M01 experiment plan with hypotheses, variables, baselines, fixtures, metrics, reproducibility and limits. Existing SKYLAR measurements reused; no new benchmark run. |
| G | Cybersecurity and software security | **Completed** | Ownership, defensive tools, licences, OWASP standards, SentinelMind/M15/M13/DevPilot boundaries. No penetration test performed. |
| H | Cloud, DevOps and hardware feasibility | **Completed with limitations** | Zero-budget strategy and comparisons from official docs on access date. Quotas/free tiers can change; no cloud account was used or billed. |

No branch remains pending or blocked.

---

## B. Repository changes

All changes are Markdown documentation. No code, tests, configuration, dependency, ADR, ledger or existing file was modified. No repository was created. No file was deleted or renamed.

### Created files (24)

| Exact path | Reason |
|---|---|
| `docs/research/README.md` | Part 3 package index, branch status and conclusion summary |
| `docs/research/REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md` | Current vs proposed structure, exact names, module repo templates |
| `docs/research/github-repository-intelligence/README.md` | Repository research method, ambiguous identities, priorities and licence cautions |
| `docs/research/github-repository-intelligence/REPOSITORY_COMPARISON.md` | Snapshot comparison of reference repositories |
| `docs/research/github-repository-intelligence/REPOSITORY_TO_MODULE_MAPPING.md` | Repository-to-module mapping and integration complexity |
| `docs/research/devpilot/README.md` | DevPilot overview and recommended ownership |
| `docs/research/devpilot/DEVPILOT_REQUIREMENTS.md` | 18 capability areas, evidence levels, requirements and acceptance criteria |
| `docs/research/devpilot/DEVPILOT_ARCHITECTURE.md` | DevPilot components, data flow, storage, security and tests |
| `docs/research/devpilot/DEVPILOT_MODULE_DECISION.md` | Options A/B/C impact analysis and M12 recommendation |
| `docs/research/ai-agents/README.md` | Branch D findings and E02 boundary |
| `docs/research/memory-and-rag/README.md` | Branch E findings and ownership rules |
| `docs/research/llm-optimisation/README.md` | Branch F findings and M01 experiment plan |
| `docs/research/cybersecurity/README.md` | Branch G findings, tools, standards and safety boundaries |
| `docs/research/cloud-and-devops/README.md` | Branch H free-first development/deployment plan |
| `docs/research/module-research/README.md` | Module profile method, common defaults and readiness labels |
| `docs/research/module-research/EXISTING_MODULE_RESEARCH.md` | 21-field research profiles for E01–E11 |
| `docs/research/module-research/SPECIALISED_MODULE_RESEARCH.md` | 21-field research profiles for M01–M17 |
| `docs/research/MODULE_TECHNOLOGY_DECISION_MATRIX.md` | Proposed stack/reference/hardware/effort matrix for all 28 modules |
| `docs/research/MODULE_DEVELOPMENT_ROADMAP.md` | Staged extraction waves, priority matrix, dependencies, estimates |
| `docs/research/MODULE_RESOURCE_FEASIBILITY.md` | Resource classes and scheduling for all 28 modules |
| `docs/research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md` | 10 approval decisions and 12 additional open questions |
| `docs/research/RISK_REGISTER.md` | 22 risks with mitigation and early warning signs |
| `docs/research/SOURCE_REGISTER.md` | Source URLs, access dates, uses and limitations |
| `docs/archive/reports/part-03/PART_03_FINAL_REPORT.md` | This report |

### Modified, deleted, renamed

- **Modified:** none by Part 3.
- **Deleted:** none.
- **Renamed/moved:** none.

### Pre-existing work preserved (not part of Part 3)

Git status still shows earlier uncommitted work: `idea/benchmarks/agent_eval_llama3.2_1b.json`, `idea/part-10-appendices-g-m.md`, untracked `backend/logs/`, `backend/scripts/eval/memories.json`, `backend/scripts/eval_memory.py`, `backend/scripts/model_compare.py`, `idea/benchmarks/model_compare.json`, and `docs/architecture/` from Part 2. These were inspected or referenced only; they were not changed in Part 3. Sensitive files `backend/.env` and `backend/data/skylar.db` were not opened or altered.

---

## C. Research evidence

All web sources accessed **2026-12-16** unless noted. See `docs/research/SOURCE_REGISTER.md` for the full list.

| # | Recommendation | Source / URL | Evidence | Reasoning | Confidence / limitation |
|---|---|---|---|---|---|
| 1 | Validate Part 2 direction, but do not implement all 28 repos at once | Local `docs/architecture/*.md`; roadmap estimates; GitHub metadata for multi-repo overhead | 28 repos × CI/security/release/docs; solo 2–3 focused h/day; 62–96 weeks module work + integration | Staged waves preserve working SKYLAR and reduce delivery risk | Medium; time estimates are rough |
| 2 | Approve E11 `skylar-module-research` | Local `backend/packages/research`; Part 1/2 audit; existing tests | Separate search/fetch/pipeline/verify/cache package; only `PageFetcher` wired; no UI/route | Distinct egress/security boundary from E05 RAG | Medium–High; no runtime extraction tested |
| 3 | Keep SentinelMind inside M14, mock-only | Local `modules/sentinelmind/README.md`, `module.yaml`, `research.md`; ADR-023 | Manifest `mode: mock_only`, empty allowed hosts; spec only, no runnable code; heavy Python+Java | Avoid extra repo and preserve safety boundary | High |
| 4 | DevPilot as subsystem inside M12 (Option B) | Local M12 scope; `docs/research/github-repository-intelligence/*`; Graphify/Code System Graph/Repowise | 18 capabilities overlap M12 parsers/repo review; separate repo duplicates graph/parsing | Clear ownership without 30th repo/circular dependency | Medium–High; management design choice |
| 5 | HTTP v1 contract with streaming, idempotency and evidence additions; MCP optional | MCP tools/security: https://modelcontextprotocol.io/docs/concepts/tools ; https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices ; local FastAPI stack | MCP requires host consent/validation/no token passthrough; HTTP fits local FastAPI; streaming/async gaps exist in draft | Simple local contract; avoid protocol complexity until needed | Medium; schema not yet frozen |
| 6 | Scoped per-module bearer tokens; no master token sharing | OWASP AI Agent/MCP cheat sheets; Part 2 security standard | Least privilege, approvals outside model, no token passthrough; loopback is not identity | Limits breach blast radius and matches existing auth style | High for direction; local sandbox not complete |
| 7 | Keep E09/E10 central longer; extract helpers/ports only | Local `headers.py`, `limits.py`, `db.py`, `main.py`; Part 2 dependency matrix | Security/DB touched by every request; current routes share central DB | Early extraction would risk auth/audit/data regressions | High |
| 8 | SQLite/NetworkX graph first; no default graph server | FalkorDB https://github.com/FalkorDB/FalkorDB ; Graphiti https://github.com/getzep/graphiti ; Hindsight https://github.com/vectorize-io/hindsight ; GraphRAG studies | FalkorDB SSPL/AGPL and Valkey runtime; Hindsight 0.5–2 GB RAM; GraphRAG narrow wins; Graphiti needs graph backend+LLM | Fits 16 GB laptop and avoids licence/ops burden | Medium–High; local retrieval gain unmeasured |
| 9 | Keep single-agent default; durable checkpoints/idempotency; reject AutoGen dependency | Anthropic multi-agent https://www.anthropic.com/engineering/multi-agent-research-system ; LangGraph checkpointers https://docs.langchain.com/oss/python/langgraph/checkpointers ; AutoGen https://github.com/microsoft/autogen | Multi-agent token variance; LangGraph replay re-executes nodes; AutoGen archived | Avoid heavy framework and repeated side effects | Medium; vendor-reported multi-agent results |
| 10 | M01 token/quality/latency experiment with calibrated judge and pinned config | LLMLingua-2 https://aclanthology.org/2024.findings-acl.57.pdf ; Prompt Compression in the Wild https://arxiv.org/html/2604.02985 ; small-model quantisation https://www.ijcai.org/proceedings/2025/0902.pdf ; judge paper https://aclanthology.org/2026.groundlm-1.64.pdf | Compression ROI conditional; small models degrade at 4-bit; judge flip rates significant | Prevents unsupported cost/quality claims | Medium; some 2026 preprints need re-check |
| 11 | Use pytest/Gitleaks/Trivy/Semgrep CE + ASVS/AISVS/OWASP 2026; avoid heavy stacks | Trivy https://github.com/aquasecurity/trivy ; Gitleaks https://github.com/gitleaks/gitleaks ; Semgrep https://docs.semgrep.dev/licensing ; ASVS https://github.com/OWASP/ASVS ; AISVS https://github.com/OWASP/AISVS ; Opik/Langfuse docs | Single-binary scanners fit laptop; ASVS 5.0.0/AISVS 1.01 current; Opik ~16 containers, Langfuse asks ≥16 GiB | Practical, licence-aware, CPU-first | High for facts; verify versions/feeds before release |
| 12 | DevPilot must independently verify tests/claims | Prolific https://labs.prolific.com/posts/honest-finish-reports ; Transluce https://transluce.org/docent/blog/coding-agent-behaviors ; ThruLine https://thrulinehq.com/research/done-claims-benchmark ; Programming the Loop https://programmingtheloop.com/experiments/broken-tools ; NIST CAISI https://www.nist.gov/caissi/2-examples-cheating-caisis-agent-evaluations | Reports of failed tests called passing, stale passes, skipped tests; benchmark gaming | Evidence must come from commands/exit codes/timestamps/test diffs | Medium; several are blogs/non-peer-reviewed |
| 13 | Free-first workflow: local + Codespaces/Actions + Kaggle; no trial/always-on dependency | GitHub Codespaces https://docs.github.com/en/billing/concepts/product-billing/github-codespaces ; Kaggle https://www.kaggle.com/docs/notebooks ; AWS https://aws.amazon.com/free/free-tier-faqs ; Oracle https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm | Codespaces Free 120 core-h; Kaggle ~30 GPU h/week; AWS new-account credits end after 6 months or credits; Oracle A1 2 OCPU/12 GB with capacity/reclaim limits | ₹0 plan must not depend on expiring credits/always-on hosting | High for access-date snapshot; quotas can change |

---

## D. Architecture findings

### D1. Confirmed design

- Central `skylar` stays the only owner of UI, user auth, gateway policy, module registry, scheduler, platform audit sink and vault.
- Modules own domain logic and local data. Modules never read central vault/DB/secrets or another module's DB.
- 28 proposed module repositories (E01–E11 + M01–M17) plus central = 29 total. Target count is still unapproved.
- SentinelMind stays mock-only inside M14; DevPilot inside M12 (recommended).
- Versioned HTTP is the primary module contract; MCP is optional.
- CPU-first, SQLite/JSONL first, on-demand heavy workloads, one heavy workload at a time.
- E02 owns agent orchestration; central registry owns module orchestration.

### D2. Recommended design changes (for approval before implementation)

| Area | Recommendation | Reason |
|---|---|---|
| API contract | Add streaming event schema, untrusted/provenance fields, data classification, idempotency keys, task TTL/retention, explicit rate-limit headers, retry rules, health vs readiness and contract-test fixtures | Part 2 draft lacks detail for E01/E03/E06 streaming, evidence/trace and safe retries |
| Auth | Require per-module scoped bearer tokens on loopback in integrated mode; rotation/revocation; separate tokens for module-to-module routes | Localhost is not a trust boundary; MCP/OWASP least-privilege guidance |
| E09/E10 | Do not extract full modules early. Move non-enforcement helpers and storage ports behind stable interfaces while central enforcement/vault stays authoritative | Highest regression/security/data risk |
| Evidence/trace | Shared OTel-compatible trace ID across central calls, E02 runs and M02 traces; M12 evidence levels (verified → unverified) | Prevents agent self-report being treated as proof |
| Memory/RAG | SQLite/NetworkX graph prototype; temporal validity + provenance; no Neo4j/FalkorDB default; preserve E04/E05 ownership | Laptop limits, licence, GraphRAG narrow benefit |
| Tech stack | Python/FastAPI/Pydantic/uv default; heavy ML libs optional; Java only SentinelMind; no whole framework adoption | Maintenance, RAM, licence, existing stack |
| DevPilot | Put inside M12 as read-only subsystem with own internal architecture/tests | Avoid duplicate repository and circular dependency |
| Docs | Keep future profile filenames equal to exact repository names; create profiles when repos are approved | Navigation and registry consistency |
| Scope | Approve 28 target but start Wave 0/1 only; many specialised modules remain standalone research | Avoid 28 simultaneous repos for one student |

### D3. Unresolved design decisions

See `docs/research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md`:

**Approval-required:** D1 E11; D2 28-repo count; D3 SentinelMind inside M14; D4 DevPilot/M12; D5 API contract; D6 token model; D7 stacks; D8 extraction order; D9 MCP optional; D10 naming/docs structure.

**Additional open questions:** fix baseline script lint timing; default licence/visibility; ports/data dirs; optional Phoenix UI; scanner optionality; Corsair/Hindsight identity confirmation; Part 4 subset; Oracle VM need; profile generation timing; SentinelMind timing.

### D4. Overlapping responsibilities and ownership controls

| Overlap | Owner / boundary |
|---|---|
| E08 vs M02 vs M11 | E08 = SKYLAR regression suites/runner; M02 = agent trace/reliability analytics; M11 = public/versioned LLM/prompt benchmarks |
| E03 vs M01 | E03 = runtime provider/router; M01 = optimisation experiments and recommendations |
| E04 vs M03 vs E05/M04 | E04 = canonical memory; M03 = derived graph/temporal indexes; E05 = docs/chunks/citations; M04 = multimodal indexes not citations |
| E09 vs M14 vs M15 vs M13 | E09 = platform security enforcement/audit; M14 = vulnerability/compliance assessment; M15 = controlled agent security tests; M13 = static cloud/IaC/config analysis |
| M12/DevPilot vs E08/M14/M15 | M12 = read-only development evidence/analysis; calls optional read-only tool adapters; does not replace owners |
| M10 vs M17 | M10 = RL algorithms/environments; M17 = recommendation domain and evaluation |
| E02 vs central registry | E02 = agent loop/tasks/checkpoints; central = module routing/process lifecycle/scheduler |

Circular dependency rules: central registry calls modules; modules never call registry control plane. E07→E09 audit is one-way; E09 does not synchronously call E07. E02 does not manage module processes. E04/E05 and M03/M04 must use directional contracts.

### D5. Remaining risks

Top risks (full list `docs/research/RISK_REGISTER.md`): 28-repo maintenance/burnout; scope creep; contract drift; E09/E10 extraction regression; local module/token/egress compromise; prompt injection/tool abuse/memory poisoning; secret leakage; licence contamination; hardware limits; free-tier/trial changes; agent overclaiming; SentinelMind scope creep; DevPilot running untrusted repo code; data migration loss; unresolved approvals.

---

## E. DevPilot decision

**Recommended ownership:** **Option B — DevPilot is the named product/subsystem inside M12 `skylar-module-software-engineering`.** Repository count stays 28 module repos (+ central = 29). No `skylar-module-devpilot` repository now.

**Capabilities:** all 18 required areas — repo scanner; Git analyser; AST analyser; dependency/call graph; architecture discovery/Mermaid; code quality; static security; test discovery/impact; docs consistency; coding-agent session report analyser; module tracker; cross-repo dependency analyser; integration readiness; OSS reference intelligence; history/decision tracking; regression detection; next-task recommendation; report/evidence collection.

**Architecture:** read-only collectors → tree-sitter/parsers → graph → analysers → SQLite/JSONL evidence store → JSON/Markdown reports and deterministic next-task recommender. CLI + FastAPI share the same service layer. Optional local LLM via E03 for explanation only; off by default. Optional read-only pytest/Semgrep/Gitleaks/Trivy adapters. No network/GPU required in static mode.

**Evidence rules:** five levels `verified`, `partially_verified`, `documentation_only`, `agent_reported`, `unverified`. Every finding needs repo/commit, file/line or command, exit code/timestamp/evidence ID. Stale passes and deleted/skipped/weakened tests must be flagged. Agent closing summaries are never proof.

**Boundaries:** read-only by default; no edit/commit/merge/rebase/push/delete/deploy; no repo script/install execution during scan; no central vault/DB; redact secrets; path/symlink guards; no replacement for E08, M02, M11, E09, M13, M14, M15.

**Integration plan:** M12 registry entry/central adapter after Stage C standalone verification; CLI/API capabilities `repo.scan`, `repo.report`, `repo.compare`, `session.analyse`, `contract.check`, `repo.next_tasks`, `repo.explain`. Any future write workflow needs a new explicit approval and security review.

---

## F. Module readiness

All 28 modules have complete research profiles and a proposed technology choice. **No module is implemented, verified or integrated.** "Tech" = proposed, pending D7 approval. "Deps" = mapped in profile/dependency matrix. AC = acceptance criteria summary; full criteria are in the module profile.

| ID / repository | Research ready | Tech | Deps understood | Hardware | Acceptance criteria (summary) | Outstanding question(s) |
|---|---|---|---|---|---|---|
| E01 `skylar-module-chat` | Yes | Proposed | E03; opt E04/E05/E02/E09 | Lightweight CPU | Standalone fake chat, stream/stop, history/context, citations, contract | Exact streaming event schema D5; E04/E05 adapter parity |
| E02 `skylar-module-agent-orchestration` | Yes | Proposed | E03, E07; opt E04/E09/E08 | Lightweight CPU | Fake run, budgets, locks, approvals, idempotent resume, no module lifecycle | Store port design; E07 contract details |
| E03 `skylar-module-llm` | Yes | Proposed | None core; opt Ollama/cloud | Moderate CPU | Fake complete/stream/embed, timeout/retry/fallback/budget, no key leak | Embedding adapter move timing; cloud policy |
| E04 `skylar-module-memory` | Yes | Proposed | E03 embed; opt E10/M03 | Lightweight CPU | Scopes, review, hybrid recall, edit/delete/export, no raw embeddings | Split from E05 package timing |
| E05 `skylar-module-rag` | Yes | Proposed | E03 embed; opt E04/E10/M04 | Moderate CPU | PDF/DOCX ingest, bad-file checks, retrieval/citations, delete cascade | Parser dependency/limits; shared retrieval helper |
| E06 `skylar-module-voice` | Yes | Proposed | None core; opt models | Moderate CPU | Fake STT/TTS, worker shutdown, corrupt audio, temp cleanup, licence notice | Model packaging/GPL notice |
| E07 `skylar-module-tools` | Yes | Proposed | E09 audit/policy; opt E11 | Lightweight CPU | Approval matrix, expiry/replay/args binding, command/path confinement, audit | Approval race/atomic consume design; voice origin |
| E08 `skylar-module-evaluation` | Yes | Proposed | Opt all module adapters | Lightweight CPU | Fake eval, metric/report/threshold tests, no private data, lint clean | Fix untracked script lint; report retention |
| E09 `skylar-module-security` | Yes | Proposed | None core; opt E10 | Lightweight CPU | Helpers/interfaces pass; central enforcement unchanged; audit/backup/redaction tests | Staged extraction boundary; central regression |
| E10 `skylar-module-data` | Yes | Proposed | None core; SQLite/Postgres | Lightweight CPU | Per-domain adapters, migration parity, export/backup verify, namespace isolation | Split timing; central DB refactor scope |
| E11 `skylar-module-research` | Yes | Proposed | E09 egress; opt E03/E07 | Lightweight CPU | Fake pipeline, blocked hosts/limits, verification, untrusted marking, no route/UI claim | D1 approval; route/UI timing; README stale claim |
| M01 `skylar-module-llm-optimisation` | Yes | Proposed | E03/E08/M11 | Moderate CPU; opt GPU/cloud | Token ledger, A0–A6 experiments, CI/calibration, no cloud default | Experiment dataset/owner; compressor choice |
| M02 `skylar-module-agent-evaluation` | Yes | Proposed | Opt E02/E08/M11 | Lightweight CPU | Trace schema, metrics, regression, redaction, deterministic replay | Phoenix optional UI/ELv2 decision; trace schema with E02 |
| M03 `skylar-module-adaptive-memory` | Yes | Proposed | E04/E05; opt E03/M04 | Moderate CPU; opt GPU | Graph fixture, temporal query, consolidation idempotence, provenance, CPU demo | Graph backend adapter later; extraction model |
| M04 `skylar-module-multimodal` | Yes | Proposed | Opt E03/E05/M03 | Moderate CPU; opt GPU | Offline fake encoder, ranking fixture, missing modality, E05 citations | Small encoder/model licence choice |
| M05 `skylar-module-federated-learning` | Yes | Proposed | Opt M08 | Lightweight CPU; cloud GPU | Aggregation/DP accounting, non-IID, seed, no privacy overclaim | Evaluate FL/DP libraries separately |
| M06 `skylar-module-industrial-anomaly` | Yes | Proposed | Opt M08/M09 | Moderate CPU; opt GPU | Synthetic sensor/image benchmark, thresholds, missing values, explanation shape | Real dataset/model licence; OT never connect |
| M07 `skylar-module-multilingual-nlp` | Yes | Proposed | Opt E03/E06/M04 | Moderate CPU; opt GPU | Lang-ID/code-mix fixtures, adapter contract, fallback, eval report | Indic model/dataset/licence selection |
| M08 `skylar-module-mlops` | Yes | Proposed | Opt M05/M06/M10/M16 | Lightweight CPU; cloud GPU | Experiment log, artifact hash, model versions, drift fixture, no deploy | Optional MLflow-compatible adapter need |
| M09 `skylar-module-explainable-ai` | Yes | Proposed | Opt M06/M17/E09 | Lightweight–Moderate CPU | Attribution determinism, fairness/uncertainty metrics, limitations, adapter | SHAP/fairlearn dependency review |
| M10 `skylar-module-rl-decision` | Yes | Proposed | Opt M08/M09 | Lightweight CPU; cloud GPU | Toy policy improvement, safety constraint, checkpoint round-trip | RL library choice; real-world use forbidden |
| M11 `skylar-module-llm-benchmarking` | Yes | Proposed | E03; opt E08/M01 | Lightweight CPU | Fake benchmark, dataset pinning, scoring/latency/token, no key leak | lm-eval adapter scope; dataset licences |
| M12 `skylar-module-software-engineering` | Yes | Proposed | Opt E03/E05/M14 | Lightweight CPU | Offline read-only scan, 5 evidence levels, stale/deleted tests, redaction, deterministic report | D4 approval; write workflow excluded |
| M13 `skylar-module-cloud-devops` | Yes | Proposed | Opt M14 | Lightweight CPU | IaC/container/CI fixtures, no network/write, redaction, adapter failure | Scanner adapter set; live cloud disabled |
| M14 `skylar-module-security-compliance` | Yes | Proposed | Opt E09/E11 | Lightweight CPU; SentinelMind heavy on demand | Synthetic scan/SBOM/compliance report, mock-only guard, no exploitation | D3 approval; SentinelMind timing/resources |
| M15 `skylar-module-agent-security` | Yes | Proposed | E07 contract; opt E02/M02/E09 | Lightweight CPU | Mock injection/permission tests fail closed, synthetic-only, report | Corpus maintenance/ethics review |
| M16 `skylar-module-video-intelligence` | Yes | Proposed | Opt M04/M08 | Heavy CPU; opt/cloud GPU | Synthetic clip, event timeline, camera isolation, privacy/retention guard | Detector model/licence; GPU scope |
| M17 `skylar-module-recommendation-rl` | Yes | Proposed | Opt M10/M09/E03 | Lightweight–Moderate CPU; cloud GPU | Reproducible simulation, baseline comparison, cold-start, labelled explanations | Feedback privacy/consent; LLM need |

**Readiness summary:** 28/28 research-ready; 0/28 technology-approved; 0/28 implemented; 0/28 standalone verified; 0/28 integrated.

---

## G. Cost and hardware

Budget rule: **₹0 monthly**. The architecture does not depend on paid or always-on cloud infrastructure.

| Workflow | Cost at ₹0 | Limits / potential cost |
|---|---|---|
| Daily development, chat, memory, RAG, tests on laptop | ₹0 | 2 cores, 16 GB RAM, no CUDA; slower 3B/7B; one heavy task at a time |
| Python/FastAPI + React/TypeScript local build/test | ₹0 | Native Windows; Node/Python toolchain already installed |
| CI lint/type/test/secret scan | ₹0 within GitHub Actions free quota/public repo policy | Private-repo included minutes; overage only with payment method |
| Clean Linux, Docker/Postgres or Java/Spring Boot checks | ₹0 within Codespaces Free quota (about 60 h/month on 2-core) | 30-min idle default, 12 h max; no GPU; must stop manually |
| Small CPU experiments | ₹0 on laptop/Kaggle CPU/Codespaces | Session/time/RAM limits |
| Optional GPU training/experiments | ₹0 on Kaggle (~30 GPU h/week, T4×2) or Colab free | Queues/preemption; no guaranteed GPU; public/synthetic data only; no hosting |
| Java SentinelMind / heavy M16 / local 7B | ₹0 on demand, one at a time | Heavy RAM/CPU; optional Codespaces/Oracle ARM for Java; never simultaneous with model load |
| Always-on public server | Not guaranteed at ₹0 | Oracle Always Free has ARM/capacity/reclaim limits; architecture must not require it |
| AWS/GCP trial credits | Temporary trial, not recurring free | 6-month/credit expiry, card/overage risk; not assumed |
| Paid cloud APIs/GPU beyond free quotas | Potential cost | Out of scope; explicit opt-in only |

Detailed free-tier sources and limits: `docs/research/cloud-and-devops/README.md` and `MODULE_RESOURCE_FEASIBILITY.md`. Quotas are snapshots from 2026-12-16.

---

## H. Next phase recommendation (Part 4)

Part 4 should not attempt all 28 modules. Based on the research, recommend **Part 4 = Approval Gate + Foundation + first Wave 1 slice**, still with strict verification and no ledger tickboxes until checks pass.

Recommended Part 4 scope:

1. **Record decisions:** user approves/changes D1–D10 and confirms Part 4 scope. Do not start implementation before this.
2. **Foundation (Wave 0):**
   - Contract v1 schemas + contract-test fixtures (streaming, async status/cancel, idempotency, errors, auth, evidence/untrusted fields).
   - Module repository template + CI template + Stage C report template.
   - Registry config/token-scope design and evidence/risk rules.
   - Optionally fix the baseline lint issue in the untracked backend scripts only if the user includes it.
3. **First module slice (recommended Wave 1A):**
   - M12 DevPilot MVP (read-only static scanner, Git/AST graph, offline sample repo, evidence report; no LLM/writes).
   - E03 LLM extraction with fake provider + optional Ollama, standalone and contract tests.
   - E11 Research standalone wrapper with fake search/fixtures and strict egress policy (only if D1 approved).
   - E08 Evaluation with fake mode and clean lint/tests.
4. **Central adapter proof:** one or two module adapters behind feature flags with registry/token/health/timeout tests; old central routes remain until parity passes.
5. **Verification:** clean-clone standalone flows, contract tests, security/redaction/egress tests, CPU demo evidence. Update the official ledger only when each task's own check passes.

Deferred from Part 4 unless separately approved: E09/E10 extraction, SentinelMind runtime, E01/E02/E04/E05/E07 extraction, all heavy modules, creating all 28 repositories, MCP.

---

## I. Master development checkpoint

- **Current part:** Part 3 — research, open-source intelligence, architecture validation and development blueprint. **Completed** (research/docs); awaiting approval.
- **Completed parts:** Part 1 (project audit), Part 2 (modular architecture design), Part 3 (this package).
- **Proposed module count:** 28 module repositories (E01–E11 + M01–M17) plus central `skylar` = 29 total. **Not approved.**
- **Decisions awaiting approval:** D1 E11; D2 28-repo count; D3 SentinelMind inside M14; D4 DevPilot/M12; D5 contract; D6 token model; D7 stacks; D8 extraction order; D9 MCP; D10 naming/docs structure. Also Q1–Q12 open questions.
- **Research completion:** Branches A–H completed; B/H have snapshot/limitation caveats; no branch pending or blocked.
- **Architecture readiness:** Part 2 architecture validated in direction; recommended contract/ownership/evidence changes documented. **Not implementation-ready** until approvals and contract fixtures.
- **Implementation status:** unchanged. No module repository created; no module implemented, verified or integrated; no code/config/tests/source moved; no ledger box changed. Part 2 ADRs untouched. Part 1 baseline backend check was not re-run in Part 3; known untracked-script lint failure remains unresolved and untouched.
- **Top risks:** 28-repo maintenance; scope creep; contract drift; E09/E10 regression; local module/egress/token security; prompt injection/tool abuse; secrets/licences; hardware limits; free-tier dependency; coding-agent overclaiming.
- **Can Part 4 begin?** **Conditionally yes — only after explicit user approval of the decisions and Part 4 scope.** Do not begin implementation automatically.
- **No repositories created. No Git commit made.**

---

## J. Handover to ChatGPT

Copy the block below into the next session/prompt.

```text
SKYLAR MASTER DEVELOPMENT — HANDOVER AFTER PART 3 (2026-12-16)

Project: Ppoloju/skylar. Preserve existing working SKYLAR, monorepo code, uncommitted work, specification, ADRs, security rules and the only implementation ledger idea/part-06-implementation-plan.md. Never create repositories, move source, commit or update ledger boxes without explicit approval. Sensitive files by path only: backend/.env, backend/data/skylar.db.

Completed:
- Part 1 audit baseline.
- Part 2 proposed modular architecture under docs/architecture/ (14 files) + ADR-019..026 in idea/part-10-appendices-g-m.md.
- Part 3 research package under docs/research/ (23 files) and this report docs/archive/reports/part-03/PART_03_FINAL_REPORT.md. Access date for web research: 2026-12-16. No code changed; no repo created; ledger unchanged.

Proposed count (needs approval):
- 11 existing module boundaries E01–E11 (E11 skylar-module-research is the additional boundary needing explicit approval; evidence: separate backend/packages/research with search/fetch/pipeline/verify/cache, only PageFetcher wired, no route/UI).
- 17 specialised modules M01–M17.
- 28 module repositories + central skylar = 29 total.
- SentinelMind stays inside M14 skylar-module-security-compliance at sentinelmind/, mock-only/public-synthetic/own data folder/network none; not a separate module/repo.

Key recommendations:
- Validate Part 2 direction but do not implement 28 repos at once. Staged waves: Wave 0 foundation; Wave 1 low-coupling (M12 DevPilot MVP, E03, E11, E08, E06, M11, M02, M15); Wave 2 data/agent core (E04, E05, E01, E07, E02); Wave 3 M01/M09/M03 + E09 helpers + E10 ports + M13 + M14 base; Wave 4 M04/M06/M07/M08/M10/M17/M05/M16. Estimate 16–26 months for all 28+integration at 2–3 focused h/day, 5–6 days/week; first milestone ~4–6 months.
- Keep E09 and E10 central for longer; central enforcement/vault authoritative. Only non-enforcement helpers/storage ports later.
- DevPilot decision: Option B — DevPilot is a named read-only subsystem inside M12 skylar-module-software-engineering. All 18 capability areas, five evidence levels (verified/partially_verified/documentation_only/agent_reported/unverified), no edits/commits/deploy, no untrusted repo script execution. Separate DevPilot repo not justified now.
- HTTP v1 contract primary, MCP optional/off by default. Add streaming event schema, idempotency, untrusted/provenance, async task TTL, scoped tokens on loopback, contract-test fixtures.
- Scoped per-module bearer tokens, hashed at rest, rotation, no user master/device token or central vault/DB sharing. Default-deny egress.
- SQLite/JSONL/NetworkX first; no default Neo4j/FalkorDB/vector/observability servers. Avoid AutoGen (archived), Paperclip/CrewAI/LangGraph/Opik/Langfuse/Composio as default dependencies. Study patterns only.
- CPU-first stack: Python 3.12 + FastAPI + Pydantic + uv + pytest; optional ML libs; Java Spring Boot only SentinelMind in M14.
- Security tooling/standards: Gitleaks, Trivy optional, Semgrep CE optional, pytest; OWASP ASVS 5.0.0, AISVS 1.01, OWASP LLM/Agentic Top 10 2026. Defensive only; M14 SentinelMind mock-only; M15 controlled mock; M13 static only.
- ₹0 workflow: local laptop primary; GitHub Actions CI; Codespaces for occasional Linux/Java/DB checks (~60 h/month 2-core); Kaggle optional GPU (~30 h/week) public/synthetic only; do not depend on AWS trial credits or always-on servers.

Files to read first in next session:
- docs/archive/reports/part-03/PART_03_FINAL_REPORT.md
- docs/research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md
- docs/research/MODULE_DEVELOPMENT_ROADMAP.md
- docs/research/devpilot/DEVPILOT_MODULE_DECISION.md
- docs/research/devpilot/DEVPILOT_ARCHITECTURE.md
- docs/research/module-research/EXISTING_MODULE_RESEARCH.md and SPECIALISED_MODULE_RESEARCH.md
- docs/research/SOURCE_REGISTER.md, RISK_REGISTER.md
- docs/architecture/*.md (Part 2 baseline)
- idea/part-06-implementation-plan.md (only ledger)

Decisions needed from user before Part 4 (D1–D10):
D1 approve E11; D2 approve 28 target; D3 SentinelMind in M14; D4 DevPilot in M12; D5 API contract additions; D6 scoped token model; D7 per-module stacks; D8 extraction waves; D9 MCP optional; D10 naming/docs structure.

Recommended Part 4 scope (do not start before approval):
1) record approvals; 2) contract v1 + contract tests + repo/CI template + Stage C template; 3) first slice: M12 DevPilot MVP read-only, E03 fake+optional Ollama, E11 standalone+egress policy if approved, E08 fake mode; 4) central adapter proof behind feature flags for 1–2 modules; 5) clean-clone/contract/security/CPU-demo verification; update ledger only after each check passes. Defer E09/E10 full extraction, SentinelMind runtime, heavy modules, all 28 repos and MCP.

Known constraints/gaps:
- No module repos exist. No implementation or ledger status changed.
- Part 1 baseline `cd backend && uv run python scripts/tasks.py check` failed at ruff on untracked scripts/eval_memory.py and model_compare.py; not re-run or fixed in Part 3.
- Free-tier quotas/activity snapshots may be stale; re-check official sources before decisions. Corsair identity (corsairdev/corsair) and canonical Hindsight owner need confirmation only if used later.
- Do not use citations as proof of agent completion; verify with commands/exit codes/timestamps/test diffs.
- No AI co-author or generated-with commit trailers. Do not commit unless user asks.

Next action: ask user to approve or change D1–D10 and confirm Part 4 scope. Do not create repositories or code before that.
```

---

**End of Part 3 final report.**
