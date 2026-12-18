# Research decisions and open questions

Access date: **2026-12-16**. Status: **resolved 18 December 2026**. The user resolved D1–D10 and Q2–Q12, Q15 on 18 December 2026 (Q1, Q13, Q14, Q16 and Q17 were resolved on 17 December 2026). The answers and reasons are recorded in the canonical register [`docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md`](../roadmap/part-04/APPROVAL_DECISION_REGISTER.md). The research below is kept as written on 16 December 2026.

## Resolution (18 December 2026)

- **D1:** approve E11 `skylar-module-research` as the 11th existing-module boundary. The research route and Research mode were wired on 18 December 2026.
- **D2:** approve 28 module repositories plus central `skylar` (29 total) as the long-term target, created just-in-time in staged waves; none created now.
- **D3:** SentinelMind stays inside M14, mock-only, public/synthetic data only, after Phase 12 and the M14 base.
- **D4:** Option B — DevPilot is a read-only subsystem inside M12, no separate repository.
- **D5:** approve HTTP contract v1 with the Part 3 additions; schemas and fixtures freeze at Wave 0.
- **D6:** approve scoped per-module bearer tokens, hashed at rest, with rotation and revocation; not a full OS sandbox.
- **D7:** approve the technology matrix defaults; Python 3.12, FastAPI, Pydantic, uv and pytest, SQLite/JSONL/NetworkX first, optional heavy libraries with a licence check, Java Spring Boot only in SentinelMind inside M14.
- **D8:** approve the Waves 0–4 order with the named gates; E09/E10 stay central.
- **D9:** MCP stays optional and off by default; HTTP v1 is the primary interface.
- **D10:** approve the canonical names `skylar` and `skylar-module-<name>`, the docs layout, and profiles created when each repository is approved.
- **Q2:** MIT by default, with third-party notices and a per-module licence record.
- **Q3:** private repositories first; publish only after a secret, privacy and licence review.
- **Q4:** loopback ports `127.0.0.1:8801–8828` from the registry config (8710/8711 reserved for SentinelMind); data under `${SKYLAR_HOME}/modules/<id>`.
- **Q5:** defer Phoenix; start with SQLite/OTel-compatible spans; ELv2 review before any optional Phoenix use.
- **Q6:** Semgrep and Trivy are optional adapters; Gitleaks stays mandatory in CI.
- **Q7:** `corsairdev/corsair` confirmed on GitHub on 18 December 2026; study only, no dependency adopted.
- **Q8:** canonical Hindsight is `hindsightai/hindsight` (https://github.com/hindsightai/hindsight); Vectorize renamed to Hindsight AI on 1 December 2026, so `vectorize-io/hindsight` is the old location; study only.
- **Q9:** start with the smaller Wave 1A slice (`M12` DevPilot MVP + `E03` + `E08` + `E11` + one or two central adapters) before Wave 1B.
- **Q10:** no Oracle Always Free VM is required; the architecture must never depend on one.
- **Q11:** generate each repository profile just-in-time when that repository's creation is approved.
- **Q12:** M14 base first (Wave 3); SentinelMind S1–S6 later, on demand, after Phase 12 and the M14 base.
- **Q15:** accept the code-drawn `SkylarAvatar` as the prototype substitute; Gate 6B's real-microphone exchange passed on 18 December 2026; Figma artwork (6B.1–6B.7) stays optional later polish with its ledger boxes open.

## A. Approval decisions

### D1 — E11 `skylar-module-research` boundary

- **Current proposal:** Approve E11 as the eleventh existing module boundary, with repository `skylar-module-research`.
- **Alternatives:** Fold web research into E05 RAG; leave it in central SKYLAR with no separate owner; delay the decision until a research UI exists.
- **Evidence:** `backend/packages/research/` has a separate search, bounded fetch, pipeline, claim verification and cache package with tests. Only `PageFetcher` is imported by the central API (`open_url` tool); no research route or UI is wired. Part 1/Part 2 audit and E11 profile.
- **Advantages:** Clear owner; separate egress/SSRF policy; web acquisition stays separate from PDF/DOCX RAG and citations; package boundary is already clean for extraction.
- **Disadvantages:** Adds one repository (28 rather than 27 module repositories); requires a standalone wrapper and later central route/UI; extra CI/release overhead.
- **Risks:** SSRF/private-network fetch, prompt injection, live-web test flakiness, stale README claim that research works end to end.
- **Recommendation:** **Approve E11.**
- **Explicit approval required:** **Yes.**

### D2 — 28 module repositories (29 total including central `skylar`)

- **Current proposal:** Keep 28 module repositories as the target (E01–E11 + M01–M17), but implement them in waves. Only Wave 1 should start after approval.
- **Alternatives:** 27 module repositories (reject E11); fewer repositories by merging modules; keep a monorepo with workspace packages only.
- **Evidence:** Part 2 count; solo schedule estimate 62–96 weeks for all modules plus integration; 17 specialised modules are broad research areas; each repository adds CI, lock file, security/licence checks and versioning. The student works 2–3 focused hours/day, 5–6 days/week.
- **Advantages:** Clear ownership; independent tests/releases; portfolio and learning value; each module can run alone.
- **Disadvantages:** High maintenance load; many CI pipelines/security updates; higher risk of unfinished repositories; integration effort spread across 29 repos.
- **Risks:** Burnout, half-built modules, stale documentation, duplicated utilities, quality drop.
- **Recommendation:** **Approve 28 as the target count, with staged waves and strict scope control.** Do not try to build all at once.
- **Explicit approval required:** **Yes.**

### D3 — SentinelMind stays inside M14

- **Current proposal:** SentinelMind remains a mock-only research subproject inside M14 `skylar-module-security-compliance` under `sentinelmind/`. No separate module or repository.
- **Alternatives:** Separate `skylar-module-sentinelmind` repository/module; keep it in central `modules/sentinelmind` outside M14; defer it entirely.
- **Evidence:** Current `modules/sentinelmind/` has specification/manifest/research only and no runnable code. Its manifest is `mode: mock_only`, `allowed_hosts: []`, read-risk tools. It uses Python AI + Java Spring Boot heavy processes. Part 2 ADR-023 puts it in M14; SentinelMind research plan is S1–S6.
- **Advantages:** No extra repository; aligns with security/compliance domain; keeps mock-only safety boundary; shares M14 security context.
- **Disadvantages:** M14 becomes large and contains a heavy Java+Python subproject; risk of SentinelMind dominating M14 scope; more complex CI/examples.
- **Risks:** Scope creep toward live monitoring/response; RAM/CPU pressure on 16 GB laptop; research delays M14 base.
- **Recommendation:** **Keep SentinelMind inside M14, mock-only, as a separate internal subproject started on demand.** Build M14 base first; SentinelMind S1–S6 later.
- **Explicit approval required:** **Yes (confirm).**

### D4 — DevPilot ownership

- **Current proposal:** Option B — DevPilot is the named product/subsystem inside M12 `skylar-module-software-engineering`.
- **Alternatives:** A — DevPilot is just a name for M12 capabilities; C — DevPilot is a separate repository/module (29 modules / 30 total repos).
- **Evidence:** M12 already includes repository analysis, code review, quality checks, docs analysis and maintenance. DevPilot's 18 capability areas overlap heavily. Separate repository would duplicate parsers/graph/evidence code or create a circular M12↔DevPilot dependency. Study of Graphify, Code System Graph, Repowise, Limoxel, Emerge supports a focused in-house read-only analyzer.
- **Advantages (B):** Clear product identity and internal architecture without adding a repo; M12 keeps ownership; one adapter; can split later if real independent use appears.
- **Disadvantages (B):** M12 repo grows large; needs disciplined internal package boundaries and tests.
- **Risks:** DevPilot scope overwhelms M12; write actions creep in; test-evidence overclaiming.
- **Recommendation:** **Choose Option B.** No separate DevPilot repository now.
- **Explicit approval required:** **Yes.**

### D5 — Common API contract

- **Current proposal:** Versioned HTTP contract v1: `GET /health`, `GET /capabilities`, `POST /v1/execute`, `GET /v1/status/{task_id}`, cancel. Add explicit streaming event schema (started/delta/done/error/stopped), five-level evidence where relevant, untrusted/provenance markers, data classification, idempotency keys, task TTL, scoped-token requirements, error envelope, rate-limit/timeouts, retry rules and contract-test fixtures. MCP stays optional.
- **Alternatives:** Use only the Part 2 draft without additions; gRPC for all modules; MCP-first integration; in-process Python library calls.
- **Evidence:** Research on MCP security/consent and token passthrough; SKYLAR's existing FastAPI/HTTP stack; streaming/stop requirements in E01/E03/E06; stale-test/evidence needs in M12; async heavy jobs on laptop.
- **Advantages:** One language-neutral boundary; fits FastAPI and local processes; supports standalone modules; testable schemas.
- **Disadvantages:** More schema/contract work; streaming and cancellation add complexity; HTTP overhead on localhost is small.
- **Risks:** Schema drift, version mismatch, streaming bugs, inconsistent error handling, modules bypassing auth.
- **Recommendation:** **Approve contract v1 with the listed additions, freeze schemas and contract fixtures in Wave 0.** Keep MCP optional.
- **Explicit approval required:** **Yes.**

### D6 — Authentication and token model

- **Current proposal:** Central user auth stays in the gateway. Each module gets its own scoped bearer token (hash stored by platform), capability/caller scopes, rotation/revocation; module auth required even on loopback in integrated mode; module-to-module calls use separate scoped tokens; no user master/device token or vault key is passed to modules.
- **Alternatives:** Shared single secret; no auth on loopback; OAuth2/OIDC for every module; mTLS between local modules.
- **Evidence:** Part 2 security standard; OWASP AI Agent/MCP cheat sheets (least privilege, no token passthrough); local processes are not inherently trusted; SKYLAR already uses token auth/constant-time compare.
- **Advantages:** Least privilege; limits damage from a compromised module; simple enough for localhost; revocable.
- **Disadvantages:** Token management/rotation overhead; loopback token required in tests/config; not a full OS sandbox.
- **Risks:** Token leakage in env/logs; misconfigured scopes; local process can still call open ports if token stolen; false sense of security.
- **Recommendation:** **Approve scoped per-module bearer tokens with hashing, rotation and default-deny.** Record that this is not a complete sandbox.
- **Explicit approval required:** **Yes.**

### D7 — Technology stack per module

- **Current proposal:** Default Python 3.12 + FastAPI + Pydantic + `uv` + pytest; SQLite/JSONL first; add ML/runtime libraries only where needed; optional local LLM via E03; Java Spring Boot only for SentinelMind inside M14; CLI + HTTP for analysis/experiment modules. See `MODULE_TECHNOLOGY_DECISION_MATRIX.md`.
- **Alternatives:** One uniform heavy ML stack for all modules; Node/TypeScript for all; Java microservices for all; framework-first adoption (LangGraph/CrewAI/Opik etc.); containers by default.
- **Evidence:** Existing backend/frontend stacks; laptop RAM/no GPU/no Docker default (ADR-017); free-tier constraints; research showing heavy observability stacks do not fit 16 GB; FastAPI already used.
- **Advantages:** Reuses existing skills/code; low baseline RAM; each module stays small; optional heavy adapters.
- **Disadvantages:** Python may be slow for heavy vision/ML; optional extras add packaging choices; no single ML framework.
- **Risks:** Dependency bloat; licence conflicts; tool-version drift; optional extras leaking into default tests.
- **Recommendation:** **Approve the matrix as the default, with a per-module dependency/licence check before adding any heavy library.**
- **Explicit approval required:** **Yes.**

### D8 — Module extraction and development order

- **Current proposal:** Waves 0–4 in `MODULE_DEVELOPMENT_ROADMAP.md`: Wave 1 = M12 DevPilot MVP, E03, E11, E08, E06, M11, M02, M15; Wave 2 = E04, E05, E01, E07, E02; Wave 3 = M01, M09, M03, E09 helpers, E10 ports, M13, M14 base (+ SentinelMind later); Wave 4 = M04, M06, M07, M08, M10, M17, M05, M16. E09/E10 central enforcement/vault stay in place.
- **Alternatives:** Split all existing modules first; start with visible specialised modules; extract E09/E10 early; follow alphabetical order.
- **Evidence:** Coupling/risk analysis in Part 2 and Part 3; E09/E10 touch every request; E03/E06/E08/E11 have clean boundaries; DevPilot helps track later work; hardware limits make heavy modules later.
- **Advantages:** Preserves working SKYLAR; early useful foundation; avoids dangerous early E09/E10 split; balances low coupling with value.
- **Disadvantages:** Visible new specialised features arrive later; E09/E10 remain central longer; Wave 1 is still large.
- **Risks:** Migration regressions; scope creep; heavy modules delayed or abandoned; schedule slip.
- **Recommendation:** **Approve the waves as a planning baseline; review scope at each wave gate before starting.**
- **Explicit approval required:** **Yes.**

### D9 — MCP support

- **Current proposal:** MCP is optional and off by default; no module requires MCP; the versioned HTTP contract is primary.
- **Alternatives:** MCP-first for all modules; no MCP support at all.
- **Evidence:** MCP spec requires explicit consent, input validation, access controls, no token passthrough and sandboxing; most SKYLAR modules are not tool servers; HTTP is simpler for local services. MCP may help later with M12/DevPilot or tool-facing integration.
- **Advantages:** Smaller attack surface and simpler contract; avoids extra auth/protocol work now.
- **Disadvantages:** External MCP clients would need an adapter later; less standard tool discovery.
- **Risks:** If added later without controls: prompt injection, consent bypass, token passthrough, over-privileged tools.
- **Recommendation:** **Keep MCP optional; add it only for a concrete use case after security review.**
- **Explicit approval required:** **Yes.**

### D10 — Repository naming and documentation structure

- **Current proposal:** Exact canonical names `skylar-module-<name>` and `skylar`; one future profile per repo at `docs/architecture/repositories/<exact-name>.md`; architecture/research/reports separated; ADR log stays in `idea/part-10-appendices-g-m.md`; no moves/renames during Part 3.
- **Alternatives:** Keep flat docs; shorter aliases; put docs in a separate repository; rename existing architecture docs now.
- **Evidence:** Section 6 requirements; 29 names; current docs/architecture set; need predictable navigation for one student + coding agents.
- **Advantages:** Consistent names/paths; easier registry/docs mapping; research evidence separated from status/ledger.
- **Disadvantages:** More files/folders to maintain; future profile files add review work; renaming later costs effort.
- **Risks:** Name drift; duplicate README/conflicting instructions; stale docs.
- **Recommendation:** **Approve exact names and structure; move nothing yet. Create repository profiles when repositories are approved/created.**
- **Explicit approval required:** **Yes.**

## B. Additional open questions (not approval-gated yet)

| ID | Question | Current lean | Needed before |
|---|---|---|---|
| Q1 | Should the baseline lint/format failures in untracked `backend/scripts/eval_memory.py` and `model_compare.py` be fixed now? | **Resolved 17 Dec 2026** — scripts tracked in `8b8920c`, lint-clean, `tasks.py check` passes | — |
| Q2 | Default licence for new module repos? | MIT unless dependency requires different; record third-party notices | Repository creation |
| Q3 | Repository visibility? | Private first; publish only after licence/privacy review | Repository creation |
| Q4 | Exact port allocation and data directory per module? | Registry config; loopback 127.0.0.1; isolated data dirs | Wave 0 contract/config |
| Q5 | Adopt optional Phoenix trace UI for M02? | Defer; start with SQLite/OTel-compatible traces; ELv2 review if used | M02 build |
| Q6 | Are Semgrep/Trivy required or optional adapters? | Optional adapters; Gitleaks already in CI | M12/M13/M14 build |
| Q7 | Confirm Corsair identity is `corsairdev/corsair`? | Study only; no dependency, so not blocking | Any future integration decision |
| Q8 | Confirm canonical Hindsight owner/URL (`vectorize-io/hindsight` vs `hindsightai/hindsight`)? | Study only; verify before citing/linking | Any future reference update |
| Q9 | Should Part 4 include Wave 1 with M12 DevPilot MVP + E03/E11/E08/E06, or a smaller subset? | Smaller subset: Wave 0 + M12 MVP + E03 + E11; add others after evidence | Part 4 planning |
| Q10 | Is a free Oracle Always Free VM wanted for Java/demo hosting? | Not required; architecture must not depend on it | Java/SentinelMind hosting decision |
| Q11 | Should `docs/architecture/repositories/` profiles be generated in Part 4? | Yes, when repos are approved; not in Part 3 | Part 4 start |
| Q12 | Should M14 include SentinelMind immediately or only after M14 base? | M14 base first; SentinelMind later on demand | M14 roadmap |

## C. Approval summary

Recommended for approval: **D1–D10**. These were resolved on 18 December 2026 as recorded in the Resolution section above and the canonical register.
