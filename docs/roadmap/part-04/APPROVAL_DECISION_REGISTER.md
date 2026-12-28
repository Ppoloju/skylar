# Approval and Decision Register (D1–D10, Q1–Q17)

**Status:** **Resolved 18 December 2026; Wave 0 and contract v1 done 19 December 2026.** D1–D10 are approved and Q1–Q17 are resolved. Wave 0 and the frozen contract are recorded in `docs/architecture/WAVE_0_FOUNDATION.md`. Repository creation and code extraction still wait for the user's go-ahead on the Wave 1A first slice and the open real-phone check under Gate 12.  
**Baseline Source:** [`docs/research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md`](../../research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md).

---

## 1. Core Architectural Decisions (D1–D10)

### D1 — E11 `skylar-module-research` boundary
- **Original Question:** Should web research (`backend/packages/research/`) become an 11th existing module repository `skylar-module-research`, or stay merged/central?
- **Evidence (Parts 1–4):** `backend/packages/research/` (`search`, `fetch`, `pipeline`, `verify`, `cache`) is an independent tested package; `main.py` imports only `PageFetcher` for `open_url`; zero `/api/research` routes or UI tabs exist today, while `README.md` line 33 inaccurately claims end-to-end web research works.
- **Engineering Recommendation:** **Approve E11 (`skylar-module-research`).** Wire `/api/research` + UI only in a separate user-approved step after fixing `README.md` (`A3`).
- **Alternatives:** (a) Fold into `E05` RAG; (b) Keep in central `skylar`; (c) Defer until a research UI exists.
- **Advantages:** Clean separation between outbound web egress/SSRF rules (`E11`) and local PDF/DOCX document RAG (`E05`); single clear owner.
- **Disadvantages:** Increases module repo count from 27 to 28; requires standalone wrapper and later `E07` `open_url` HTTP adapter.
- **Cost & Maintenance Impact:** +1 repo CI/lockfile/release workflow (`~9–14 focus-days`).
- **Security Implications:** Positive — isolates SSRF, private-IP blocking, hop-by-hop redirects, and `UntrustedText` web-fetch policy inside one egress-controlled service.
- **Consequence of Postponing:** `E05` cannot cleanly absorb `research` without mixing egress/document threat models; `README.md` truth gap (`A3`) persists.
- **Blocks Part 5 or Implementation?** Blocks `E11` repo creation and `E05`/`E07` boundary freeze. Does **not** block Part 5 design or `M12`/`E03` Wave 1A work.
- **Approval Status:** **Resolved 18 December 2026 — approved:** E11 `skylar-module-research` is the 11th existing-module boundary. The research route and Research mode were wired on 18 December 2026, so the earlier "library only" evidence is superseded; extraction still waits for its wave gate.

### D2 — 28 module repositories (29 total including central `skylar`)
- **Original Question:** Approve 28 module repositories (`E01–E11` + `M01–M17`) + 1 central `skylar` = 29 total repositories?
- **Evidence (Parts 1–4):** Solo developer at 10–18 h/wk requires ~19–25 months realistically for all 28 modules + integration (~22–30 with SentinelMind). Creating 28 repos simultaneously guarantees burnout (`R01`).
- **Engineering Recommendation:** **Approve 28 as the long-term architectural target, gated by just-in-time staged repository creation** (`Cohort 1A` = 3–4 repos first; Wave 4 research repos created only when reached).
- **Alternatives:** (a) 27 module repos (reject D1); (b) Consolidate specialised modules into fewer repos (e.g., 10–12 mega-modules); (c) Keep everything in one monorepo with `uv` workspace packages.
- **Advantages:** Clean independent execution, portfolio modularity, strict isolation of licences and optional heavy ML stacks.
- **Disadvantages:** High cumulative CI, dependency-audit, documentation, and pin-management burden across 29 repos.
- **Cost & Maintenance Impact:** ₹0 infra cost (within GitHub free tiers if repos stay lean), but `+35–65 focus-days` lifecycle maintenance tax across waves.
- **Security Implications:** Smaller blast radius per scoped token vs more CI/token surfaces to rotate and monitor.
- **Consequence of Postponing:** Cannot freeze `config/modules.yaml` target catalog or begin Wave 1 repository creation.
- **Blocks Part 5 or Implementation?** **Yes — blocks repository creation and Wave 1 implementation.**
- **Approval Status:** **Resolved 18 December 2026 — approved:** 28 module repositories plus central `skylar` (29 total) as the long-term target; repositories are created just-in-time in staged waves, none now.

### D3 — SentinelMind stays inside M14
- **Original Question:** Keep SentinelMind as a mock-only research subproject inside `M14 skylar-module-security-compliance` at `sentinelmind/`, rather than an 18th specialised module/repo?
- **Evidence (Parts 1–4):** `modules/sentinelmind/` is spec-only (`module.yaml`: `mode: mock_only`, `allowed_hosts: []`, Python `8710` + Java `8711`, heavy); ADR-023 proposed placing it in `M14`; `modules/sentinelmind/README.md` specifies S1–S6 build order **after Phase 12**.
- **Engineering Recommendation:** **Confirm SentinelMind stays inside `M14`, mock-only, public/synthetic data only, and deferred until after Phase 12 (`A7`) and `M14` base.**
- **Alternatives:** (a) Create `skylar-module-sentinelmind` (29th module / 30th repo); (b) Keep in central `modules/sentinelmind/`; (c) Defer indefinitely.
- **Advantages:** Avoids a 30th repo; keeps offensive/defensive cyber-research isolated from core vault; shares `M14` compliance context.
- **Disadvantages:** `M14` becomes dual-stack (Python + Java 21 Spring Boot); heavy JVM RAM pressure (~1–2 GB+) when started.
- **Cost & Maintenance Impact:** Saves 1 repo overhead; Java CI builds best run in GitHub Actions / Codespaces at ₹0.
- **Security Implications:** Preserves `allowed_hosts: []`, mock-only response proposals, and strict vault isolation.
- **Consequence of Postponing:** `M14` architecture and repository layout cannot be finalised.
- **Blocks Part 5 or Implementation?** Blocks `M14` design (`Wave 3/4`); does **not** block Wave 0/1.
- **Approval Status:** **Resolved 18 December 2026 — confirmed:** SentinelMind stays inside M14, mock-only, public/synthetic data only, and starts only after Phase 12 and the M14 base (see Q12).

### D4 — DevPilot ownership
- **Original Question:** Choose Option A (label on `M12`), Option B (named subsystem inside `M12 skylar-module-software-engineering`), or Option C (separate 29th module repo)?
- **Evidence (Parts 1–4):** Part 3 `DEVPILOT_MODULE_DECISION.md` showed all 18 capabilities share `M12`'s AST/Git/quality/docs substrate; separate repo creates circular dependency or parser duplication.
- **Engineering Recommendation:** **Approve Option B** (DevPilot as read-only subsystem inside `M12`, MVP delivered in Wave 1A).
- **Alternatives:** Option A (dilutes DevPilot's 5-level evidence model) or Option C (30th repo, duplicated AST/Git collectors).
- **Advantages:** Single adapter, shared AST/graph store, immediate Wave 1A value to verify AI coding tools without extra repo overhead.
- **Disadvantages:** `M12` repo is larger (`XL` full scope) and requires disciplined internal sub-packaging (`devpilot/`).
- **Cost & Maintenance Impact:** Saves 1 repository; MVP runs on CPU offline (`14–21 focus-days` total w/ docs).
- **Security Implications:** Must enforce read-only default (`no git write/script exec`), secret redaction, and path/symlink guards.
- **Consequence of Postponing:** **Blocks Wave 1A first slice (`M12` MVP)** and automated anti-overclaiming checks for the 6-tool workflow.
- **Blocks Part 5 or Implementation?** **Yes — blocks Wave 1A start.**
- **Approval Status:** **Resolved 18 December 2026 — approved:** Option B, DevPilot as a read-only subsystem inside M12; no separate repository.

### D5 — Common API contract
- **Original Question:** Approve HTTP v1 contract (`/health`, `/capabilities`, `/v1/execute`, `/v1/status/{task_id}`, cancel) plus Part 3 additions (SSE stream schema, 5-level evidence, untrusted/provenance fields, data classification, `Idempotency-Key`, task TTL, scoped tokens, error envelope, timeouts/retries, contract test kit)?
- **Evidence (Parts 1–4):** Required for `E01/E03/E06` streaming Stop semantics, `E02/E07` at-least-once idempotency, `E04/E05/E11` `UntrustedText` preservation, and `M12` evidence tracking.
- **Engineering Recommendation:** **Approve HTTP v1 + all Part 3 additions and freeze schemas in Wave 0.**
- **Alternatives:** Part 2 draft without additions (insufficient for SSE/idempotency/provenance); gRPC (extra toolchain/proto complexity); MCP-first (higher security/consent surface).
- **Advantages:** Language-neutral, FastAPI-native, testable offline via pinned JSON Schemas.
- **Disadvantages:** ~10–15 focus-days upfront Wave 0 schema/fixture work before first module integration.
- **Cost & Maintenance Impact:** Low runtime cost; prevents costly cross-repo contract rewrites later.
- **Security Implications:** Enforces unknown-field `400` rejection, `Idempotency-Key` `409` conflict guard, and untrusted metadata propagation.
- **Consequence of Postponing:** **Blocks Wave 0 and every module's Stage A/C contract tests.**
- **Blocks Part 5 or Implementation?** **Yes — hard blocker for Wave 0.**
- **Approval Status:** **Resolved 18 December 2026 — approved:** HTTP contract v1 with the Part 3 additions; schemas and fixtures are frozen at Wave 0 (still draft today).

### D6 — Authentication and token model
- **Original Question:** Approve scoped per-module bearer tokens (hashed at rest centrally, required even on `127.0.0.1` in integrated mode, separate module-to-module tokens, no user master/device token or vault access for modules)?
- **Evidence (Parts 1–4):** Localhost is not a trust boundary on multi-process Windows (`OWASP AI Agent/MCP Cheat Sheets`); `devices.py` in `skylar` already implements SHA-256 token hashing cleanly.
- **Engineering Recommendation:** **Approve D6** while explicitly documenting that scoped tokens are least-privilege access control, not a full OS sandbox.
- **Alternatives:** Shared single secret (high blast radius); no auth on loopback (unsafe); mTLS/OIDC per local module (excessive local ops overhead).
- **Advantages:** Limits compromise blast radius; supports per-module revocation; fits existing `devices.py` & `secrets.compare_digest` patterns.
- **Disadvantages:** Requires token injection/rotation plumbing in central `ModuleClient` and module startup tests.
- **Cost & Maintenance Impact:** Low (~2–3 focus-days in central Increment C1).
- **Security Implications:** Mandatory protection against accidental master-token or vault leakage.
- **Consequence of Postponing:** **Blocks Wave 0 security spec and central `ModuleClient` implementation.**
- **Blocks Part 5 or Implementation?** **Yes — hard blocker for Wave 0/1A.**
- **Approval Status:** **Resolved 18 December 2026 — approved:** scoped per-module bearer tokens, hashed at rest, with rotation and revocation and separate module-to-module tokens; not a full OS sandbox.

### D7 — Technology stack per module
- **Original Question:** Approve `MODULE_TECHNOLOGY_DECISION_MATRIX.md` defaults (Python 3.12 + FastAPI + Pydantic + `uv` + pytest; SQLite/JSONL/NetworkX first; optional heavy ML libs; Java Spring Boot only for SentinelMind inside `M14`)?
- **Evidence (Parts 1–4):** Matches existing `backend/` stack, 16 GB RAM limits (`setup/environment.md`), ADR-017 (no Docker), and ₹0 budget.
- **Engineering Recommendation:** **Approve D7 as the default baseline**, requiring a per-module `docs/licence-assessment.md` before adding any optional ML/scanner dependency.
- **Alternatives:** Uniform heavy ML stack; Dockerised microservices; Node/Java across all modules; wholesale LangGraph/Opik/Neo4j adoption.
- **Advantages:** Reuses existing Python skills/code, keeps baseline RAM low, avoids AGPL/SSPL/ELv2 lock-in.
- **Disadvantages:** Optional extras (`torch`, `onnxruntime`, `opencv`, `java`) require careful conditional imports and separate CI verification.
- **Cost & Maintenance Impact:** ₹0; lowest solo maintenance overhead.
- **Security Implications:** Smaller dependency tree = fewer `pip-audit` advisories and supply-chain surfaces.
- **Consequence of Postponing:** **Blocks Wave 1 module scaffolding and `pyproject.toml` locking.**
- **Blocks Part 5 or Implementation?** **Yes — blocks Stage B.**
- **Approval Status:** **Resolved 18 December 2026 — approved:** the technology matrix is the default (Python 3.12, FastAPI, Pydantic, uv, pytest; SQLite/JSONL/NetworkX first; optional heavy libraries with a licence check; Java Spring Boot only in SentinelMind inside M14).

### D8 — Module extraction and development order
- **Original Question:** Approve staged Waves 0–4 (`Wave 1A` = `M12 MVP`, `E03`, `E08`, `E11*`; `Wave 1B` = `E06`, `M11`, `M02`, `M15`; `Wave 2` = `E04`, `E05`, `E01`, `E07`, `E02`; `Wave 3` = `M01`, `M09`, `M03`, `E09p`, `E10p`, `M13`, `M14 base`; `Wave 4` = `M04–M08`, `M10`, `M16`, `M17`, + `SentinelMind`), keeping `E09`/`E10` enforcement/vault central?
- **Evidence (Parts 1–4):** Dependency DAG, `main.py`/`db.py` coupling audit, and `llama3.2:1b` eval benchmarks confirm `E03`/`M12`/`E08` must precede `E01/E02/E04/E05/E07`, and `E09/E10` are highest risk.
- **Engineering Recommendation:** **Approve D8 with Roadmap A gating** (`A1` & `A9` before Wave 1 extraction; `A8` before Wave 2/E10; `A7` Phase 12 before SentinelMind runtime).
- **Alternatives:** Extract all `E01–E11` first; start with Wave 4 specialised ML modules; extract `E09`/`E10` first.
- **Advantages:** Preserves working `v0.1-prototype` SKYLAR, proves integration early, avoids breaking auth/DB early.
- **Disadvantages:** Heavy domain AI modules (`M04`, `M07`, `M16`, SentinelMind) arrive in later waves.
- **Cost & Maintenance Impact:** Bounds active repo count to solo capacity.
- **Security Implications:** Protects central auth, `PermissionGate`, and vault during early waves.
- **Consequence of Postponing:** **Blocks Wave 1 task assignment and repo creation order.**
- **Blocks Part 5 or Implementation?** **Yes — blocks Wave 1 start.**
- **Approval Status:** **Resolved 18 December 2026 — approved:** the Waves 0–4 order with the named gates; E09/E10 enforcement and vault stay central.

### D9 — MCP support
- **Original Question:** Keep MCP optional and off by default, with HTTP v1 as the primary module interface?
- **Evidence (Parts 1–4):** MCP spec requires explicit host consent, strict input/output sanitisation, no token passthrough, and sandboxing (`OWASP MCP Cheat Sheet`); most SKYLAR modules (`E01`, `E04`, `E06`, `M05`, `M08`, `M16`) are domain services, not external MCP tool servers.
- **Engineering Recommendation:** **Approve D9 — keep MCP optional and off by default**; consider an optional MCP adapter later only for tool-facing modules (`M12`, `E07`) after explicit security review.
- **Alternatives:** MCP-first across all 28 modules; prohibit MCP permanently.
- **Advantages:** Minimises Wave 0 contract complexity and prompt-injection/consent attack surface.
- **Disadvantages:** External MCP clients (IDE/desktop) cannot connect directly to SKYLAR modules until a later optional adapter is built.
- **Cost & Maintenance Impact:** Saves significant Wave 0–2 protocol/security engineering effort.
- **Security Implications:** Avoids premature token-passthrough and tool-poisoning risks (`R20`).
- **Consequence of Postponing:** Ambiguity in `/capabilities` `mcp.supported` field and Wave 0 contract scope.
- **Blocks Part 5 or Implementation?** Blocks Wave 0 contract freeze (`mcp` flag semantics).
- **Approval Status:** **Resolved 18 December 2026 — approved:** MCP stays optional and off by default; HTTP v1 is the primary interface; an adapter needs a concrete use case and a security review.

### D10 — Repository naming and documentation structure
- **Original Question:** Approve canonical names (`skylar`, `skylar-module-<name>`), future per-repo profiles at `docs/architecture/repositories/<exact-name>.md`, separated `architecture/`/`research/`/`roadmap/`/`reports/`, keeping ADR log in `idea/part-10-appendices-g-m.md`, and creating profiles only when repos are approved?
- **Evidence (Parts 1–4):** Part 3 `REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md`; prevents name drift across 29 repos and keeps `idea/part-06` as the sole ledger.
- **Engineering Recommendation:** **Approve D10**, plus reconcile `docs/reports/` placement (`PART_01..03` directly in `docs/reports/` vs `docs/archive/reports/part-04/`).
- **Alternatives:** Shorter aliases; docs-only separate repo; flat ungrouped docs.
- **Advantages:** Zero naming ambiguity for 6 AI tools and DevPilot cross-repo tracking.
- **Disadvantages:** Long repository names (`skylar-module-security-compliance`).
- **Cost & Maintenance Impact:** Low; eliminates future repo/profile renames.
- **Security Implications:** Clear repo identity prevents supply-chain confusion.
- **Consequence of Postponing:** Cannot freeze repository template or `config/modules.yaml` schema.
- **Blocks Part 5 or Implementation?** **Yes — blocks repo template & creation.**
- **Approval Status:** **Resolved 18 December 2026 — approved:** canonical names `skylar` and `skylar-module-<name>`; profiles at `docs/architecture/repositories/<exact-name>.md` created just-in-time (Q11); the ADR log stays in `idea/part-10-appendices-g-m.md`; reports stay grouped by part under `docs/reports/`.

---

## 2. Preserved Open Questions (Q1–Q12) & New Part 4 Questions (Q13–Q17)

| ID | Question | Current Lean / Recommendation | Needed Before | Status |
|---|---|---|---|---|
| **Q1** | Should baseline lint/format failures in untracked `backend/scripts/eval_memory.py` and `model_compare.py` be fixed now? | Fix formatting/lint and track (or relocate) without discarding user benchmark data (`Roadmap A Task A1`). | **Wave 1 extraction / next backend check** | Resolved 17 Dec 2026: both scripts are tracked and `tasks.py check` passes (ruff, format, mypy, 725 tests) |
| **Q2** | Default licence for new module repos? | MIT unless dependencies force otherwise (`docs/licence-assessment.md` mandatory). | Repository creation | Resolved 18 Dec 2026: MIT by default, with third-party notices and a per-module licence record before adding dependencies |
| **Q3** | Repository visibility? | Private first; publish only after secret/privacy/licence review (note public repos relax GitHub Actions minute caps). | Repository creation | Resolved 18 Dec 2026: private first; publish only after a secret, privacy and licence review |
| **Q4** | Exact port allocation and data directory per module? | `127.0.0.1:8801–8828` (plus `8710`/`8711` reserved for SentinelMind per `module.yaml`), `${SKYLAR_HOME}/modules/<id>`. | Wave 0 config freeze | Resolved 18 Dec 2026: loopback ports `8801–8828` from the registry config (`8710`/`8711` reserved for SentinelMind), data under `${SKYLAR_HOME}/modules/<id>` |
| **Q5** | Adopt optional Phoenix trace UI for `M02`? | Defer; start with SQLite/OTel-compatible spans; ELv2 review required before optional Phoenix use. | `M02` build (Wave 1B) | Resolved 18 Dec 2026: defer; SQLite/OTel-compatible spans first; ELv2 review before any optional Phoenix use |
| **Q6** | Are Semgrep/Trivy required or optional adapters? | Optional adapters (`unverified` if absent); Gitleaks remains mandatory. | `M12 1.1` / `M13` / `M14` | Resolved 18 Dec 2026: Semgrep and Trivy are optional adapters; Gitleaks stays mandatory in CI |
| **Q7** | Confirm Corsair identity is `corsairdev/corsair`? | Study only; no dependency adopted, non-blocking. | Any future integration | Resolved 18 Dec 2026: `corsairdev/corsair` confirmed on GitHub (18 December 2026); study only, no dependency adopted |
| **Q8** | Confirm canonical Hindsight owner/URL (`vectorize-io/hindsight` vs `hindsightai/hindsight`)? | Study only; verify URL before linking/adoption. | Any future ref update | Resolved 18 Dec 2026: canonical URL is `hindsightai/hindsight` (https://github.com/hindsightai/hindsight); Vectorize renamed to Hindsight AI on 1 December 2026, so `vectorize-io/hindsight` is the old location; study only |
| **Q9** | Should Part 5 / first coding slice target `Wave 1A` (`M12 MVP` + `E03` + `E08` + `E11*`) or full 8-module `Wave 1`? | **Smaller `Wave 1A` slice** (`M12 MVP` + `E03` + `E08` + `E11*` + central adapter proof) before `Wave 1B`. | Wave 1 start | Resolved 18 Dec 2026: start with the smaller Wave 1A slice (`M12` DevPilot MVP + `E03` + `E08` + `E11` + one or two central adapters) before Wave 1B |
| **Q10** | Is an Oracle Always Free ARM VM wanted for Java/demo hosting? | Not required; architecture must never depend on it (capacity/reclaim risks). | SentinelMind Java hosting | Resolved 18 Dec 2026: no Oracle VM is required; the architecture must never depend on one |
| **Q11** | Should `docs/architecture/repositories/` profiles be generated in Part 4 or at repo creation? | Generate each profile just-in-time when that repo's creation is approved (not prematurely in Part 4). | Repo creation | Resolved 18 Dec 2026: generate each repository profile just-in-time when that repository's creation is approved |
| **Q12** | Should `M14` include SentinelMind immediately or only after `M14` base + Phase 12? | `M14` base first (Wave 3); SentinelMind `S1–S6` later on demand after Phase 12 Gate (`A7`). | `M14` Wave 3 | Resolved 18 Dec 2026: M14 base first (Wave 3); SentinelMind S1–S6 later, on demand, after Phase 12 and the M14 base |
| **Q13** *(New)* | How should `Roadmap A Task A3` (missing `/api/research` & UI vs `README.md` claim) be resolved? | Update `README.md` / Phase 8 notes to library-only immediately (`A3a`), wire `/api/research` + UI later as a separate approved feature (or after `E11` extraction). | Roadmap A / `E11` integration | Resolved 17 Dec 2026 via `A3a`: root `README.md` and `idea/README.md` now describe research as a package used through `open_url`, not a wired route; wiring stays a separate feature decision |
| **Q14** *(New)* | How should `Roadmap A Task A2` (absent HSTS claimed in Phase 11.5) and unused `ANTHROPIC_API_KEY` be resolved? | Emit HSTS only when TLS certs are active (or correct Phase 11.5 doc); document `ANTHROPIC_API_KEY` as reserved/unused. | Roadmap A / `E09` / Phase 12 Gate | Resolved 17 Dec 2026: `SecurityHeaders` emits HSTS only when `settings.tls_enabled`, the Phase 11.5 ledger note is corrected, and `.env.example` marks `ANTHROPIC_API_KEY` reserved |
| **Q15** *(New)* | How should `Roadmap A Task A6` (Phase 6B `6B.1–6B.7` Figma art & Gate 6B real-mic proof) be closed? | Either schedule real-mic test + Figma SVGO export, or formally accept code-drawn `SkylarAvatar` as prototype substitute. | Phase 6B / `E06` Stage E | Resolved 18 Dec 2026: accept the code-drawn `SkylarAvatar` as the prototype substitute. Gate 6B's real-microphone exchange passed on 18 December 2026; Figma artwork (6B.1–6B.7) remains optional later polish and its ledger boxes stay open |
| **Q16** *(New)* | Implement missing `.github/workflows/no-coauthor.yml` and `sync_agent_rules.py` (`part-07` Sec 19) before multi-tool delegation? | **Yes — implement `no-coauthor.yml` and verify rule sync (`A5`)** before delegating branches to the 6 AI tools. | Part 5 / Multi-tool coding | Resolved 17 Dec 2026 (`A5`): `no-coauthor.yml`, `scripts/sync_agent_rules.py` with generated `knowledge.md`/`GEMINI.md`/`.cursor`/`.devin`/copilot files, `.githooks/commit-msg`, `scripts/install_hooks.ps1`, and a CI drift check all exist; run `install_hooks.ps1` once locally |
| **Q17** *(New)* | How should uncommitted `idea/benchmarks/agent_eval_llama3.2_1b.json`, `model_compare.json`, `eval/memories.json`, and `idea/part-10` ADR-019..026 be handled in Git? | Review diffs with user, commit `part-10` ADR-019..026 (if Part 2 approved) and benchmark/eval artifacts deliberately in clean separate commits (`A1/A9`). | Before creating branches or extracting code | Resolved: the named files were committed in `8b8920c` and the tree is clean; `git status` shows nothing uncommitted |

---

## 3. Resolution record (18 December 2026)

On 18 December 2026 the user asked for D1–D10 and Q2–Q12, Q15 to be resolved and recorded. The answers are in the status lines above and summarised here. Q1, Q13, Q14, Q16 and Q17 were resolved on 17 December 2026.

| Item | Answer |
|---|---|
| D1 | Approve E11 `skylar-module-research` as the 11th existing-module boundary |
| D2 | Approve 28 module repositories plus central `skylar` (29 total) as the long-term target, created just-in-time in staged waves |
| D3 | Confirm SentinelMind inside M14, mock-only, public/synthetic data only, after Phase 12 and the M14 base |
| D4 | Approve Option B: DevPilot as a read-only subsystem inside M12 |
| D5 | Approve HTTP contract v1 with the Part 3 additions; freeze schemas and fixtures at Wave 0 |
| D6 | Approve scoped per-module bearer tokens, hashed at rest, with rotation and revocation; not an OS sandbox |
| D7 | Approve the technology matrix defaults, with a licence check before optional heavy libraries |
| D8 | Approve the Waves 0–4 order with its gates; E09/E10 stay central |
| D9 | Keep MCP optional and off by default; HTTP v1 is primary |
| D10 | Approve the canonical names and documentation layout; profiles created just-in-time |
| Q2 | MIT by default, with third-party notices per module |
| Q3 | Private repositories first, published only after a review |
| Q4 | Loopback ports `8801–8828` from the registry config; data under `${SKYLAR_HOME}/modules/<id>` |
| Q5 | Defer Phoenix; SQLite/OTel-compatible spans first |
| Q6 | Semgrep and Trivy optional adapters; Gitleaks mandatory |
| Q7 | `corsairdev/corsair` confirmed; study only, no dependency adopted |
| Q8 | Canonical Hindsight is `hindsightai/hindsight` (renamed from Vectorize on 1 December 2026); study only |
| Q9 | Start with the smaller Wave 1A slice before Wave 1B |
| Q10 | No Oracle Always Free VM; the architecture must never depend on one |
| Q11 | Generate repository profiles just-in-time when each repository is approved |
| Q12 | M14 base first; SentinelMind later, on demand, after Phase 12 |
| Q15 | Accept the code-drawn `SkylarAvatar` as the prototype substitute; Gate 6B's real-microphone exchange passed; Figma artwork stays optional later polish (its boxes stay open) |

These answers clear the decision gate. They do not create a repository or start modular implementation: Wave 0, the frozen contract and the live checks in `idea/part-06-implementation-plan.md` still gate that work.
