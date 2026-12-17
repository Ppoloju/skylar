# First implementation slice assessment

**Status:** Part 7 assessment only. **The recommended slice is not approved and not authorised.**
**Date:** 2026-12-17
**Baseline:** `main` @ `72edc70`
**Inputs:** [`DEVELOPMENT_WAVES_AND_MILESTONES.md`](../part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md), [`EFFORT_ESTIMATES_AND_TIMELINE.md`](../part-04/EFFORT_ESTIMATES_AND_TIMELINE.md), [`ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md`](../part-04/ENGINEERING_FOUNDATION_AND_CONTRACT_PLAN.md), [`MODULE_READINESS_MATRIX.md`](MODULE_READINESS_MATRIX.md), [`DEVPILOT_REQUIREMENTS.md`](../../research/devpilot/DEVPILOT_REQUIREMENTS.md).

---

## 1. Proposed Wave 1A candidates (Part 4/6), evaluated without accepting the sequence

| Candidate | Scope | Dependencies satisfied? | Decisions approved? | Hardware | Task decomposition | Prerequisites | Tool suitability (subject to Part 8) | Acceptance evidence | Current status |
|---|---|---|---|---|---|---|---|---|---|
| **M12 DevPilot MVP** | Read-only software-intelligence audit of a bundled sample repo; MVP capabilities 1–6, 8–9, 11, 18 + reports | **No**: D4 pending; Wave 0 evidence schema/contract not frozen; shared gates open | **No** (D4 + D2/D5/D6/D7/D8/D10) | Feasible: Python 3.12, tree-sitter, SQLite/JSON, CPU, no GPU | Yes: 8–10 bounded tasks (repo inventory, git diff, AST, dependency graph, docs consistency, test-impact, evidence report, read-only guard tests) | D4; Wave 0 schema; clean working baseline; read-only test spec | Copilot/Freebuff for paired local tasks; Devin/Jules for isolated scanner tasks only after Part 8 task packets; no writes | 12 criteria in `DEVPILOT_REQUIREMENTS.md` §5: offline sample scan, file/line evidence, evidence levels, stale-test detection, redaction, no execution, path safety, determinism, valid reports, read-only, clean-clone 12 checks | **`CONDITIONAL` — blocked now** |
| **E03 LLM module (fake/optional Ollama)** | Provider contract with deterministic fake provider, optional Ollama CPU provider, error normalization, secret-safe config, embeddings adapter | **No**: Wave 0 contract/token/template absent; extraction requires A1/A9 | **No** (D5/D6/D7/D8/D10 + Q9) | Feasible: 1B model comfortable; 3B slow; 1.5B/3B CPU measured in research | Yes: 6–8 tasks (provider interface, fake provider, config/redaction, Ollama adapter, health/capabilities, contract tests, error/timeout tests) | Frozen Contract v1 schemas/kit; Wave 0 template; A1/A9 green; D7 approved | Freebuff/Copilot for contract-driven local work; Devin/Jules for isolated provider adapter after Part 8 | Fake determinism, ≥2 provider modes, normalized failures, no secret output, `/health` `/capabilities` `/v1/execute` contract tests, clean clone Stage C, offline demo | **`CONDITIONAL` — preferred first module after Wave 0** |
| **E11 research wrapper (if D1 approved)** | Standalone wrapper around existing `packages/research` helper with egress/SSRF guards, replay provider, provenance | **No**: E09 egress policy interface undefined (P7-B07); library exists only | **No** (D1, Q13/A3) | Feasible: low–medium CPU; offline replay | Yes: 5–7 tasks (wrapper API, replay provider, egress/redirect/size guards, citations/provenance, contract tests) | D1 approved; A3/Q13 resolved; E09 egress interface; Wave 0 contract; A1/A9 | Copilot/Freebuff for guards/tests; async agent for isolated replay adapter after Part 8 | Offline replay; private/metadata IP block; redirect hop check; size/hidden-text tests; citations; unsupported-claim test; README matches runtime | **`BLOCKED`** on D1, A3, P7-B07 |
| **E08 evaluation (fake mode)** | Deterministic golden-dataset evaluation with fake target and report | **No**: A1/Q1 red baseline; E03/E06 contract/interface; Wave 0 report schema | **No** (A1/Q1 + shared D) | Feasible: lightweight SQLite/JSONL CPU | Yes: 4–6 tasks (golden fixture, fake target, scoring, report schema, cleanup of scripts) | A1/Q1 fixed; Wave 0 report schema; contract freeze; A1/A9 | Freebuff/Copilot for paired test work; async agent for isolated runner after Part 8 | Deterministic scores/reports on golden fixture; fake model; and future E03/E06 adapters; no remote unpinned judge | **`BLOCKED`** on A1/Q1 + shared gates |
| **Initial adapter and contract proofs (C1)** | Contract test kit, `ModuleClient`, registry, scoped module token, one fake module behind feature flag | **No**: contract is draft; no schemas/fixtures; no central registry/token code | **No** (D5/D6/D8/D9/D10 + Q4) | Feasible: central FastAPI + SQLite; no extra service | Yes: 8–12 tasks (JSON schemas, fixtures, kit, client, registry config, hashed token, 401/403 tests, flag ON/OFF, clean 503, audit sink) | Wave 0 contract freeze; Wave 0 repo/CI template; central owner; user authorisation | Central owner + Freebuff/Copilot; tests can be delegated only with strict file ownership; no agent merges | Contract kit 100% pass; auth scope tests; kill-switch/cancel; failure 503; flag ON/OFF regression; registry rejects version mismatch | **`BLOCKED`** until Wave 0 |

---

## 2. Direct answers to the Part 7 slice questions

1. **Is the proposed Wave 1A sequence still appropriate?** Partly. The direction (foundation → E03/provider proof → DevPilot → evaluation → research wrapper) fits the critical path, but the full four-module sequence is too large for a first slice and depends on four unresolved decisions/gates. A **smaller E03 + central adapter proof** is safer.
2. **Are dependencies satisfied?** **No.** No Wave 0 contract/kit/templates exist; D1/D4 are pending; A1 fails; A9 not rerun; E09 policy/audit interface is unowned. E11 and M12 have specific unresolved dependencies.
3. **Are decisions approved?** **No.** D1–D10 pending; Q1–Q17 open; no implementation authorisation.
4. **Can the hardware support the slice?** **Yes for CPU/fake E03, M12 read-only MVP, E08, and E11 offline replay**, one at a time. No local training/GPU is required. Parallel heavy runs are not feasible.
5. **Can the workload be broken into small independent tasks?** **Yes.** Each candidate decomposes into 4–12 small tasks with synthetic fixtures and explicit file ownership; E03 + contract kit is the smallest end-to-end proof.
6. **Is a simpler or safer first slice preferable?** **Yes.** Start with Roadmap A A1/A9 + Wave 0, then **E03 standalone with a fake provider + optional Ollama**, then a **single-module C1 adapter proof** with feature flag ON/OFF. Add M12 MVP only if D4 is approved; E08 after A1; E11 after D1/A3; defer Wave 1B until the first slice passes Stage C–E.
7. **What must be completed before the slice can start?** All preconditions in §4: decisions, ADR alignment, A1/A9, Wave 0 contract/kit/templates, scoped token/registry design, module acceptance/contract evidence, docs/Git baseline, and explicit Part 10 authorisation.
8. **Which coding tool is suitable for each task?** Subject to Part 8, Freebuff/GitHub Copilot fit paired, contract-driven tasks; Devin/Antigravity/Jules fit isolated, bounded tasks with a task packet after Part 8/9; Codespaces is an environment, not an agent. No tool may push/merge/deploy or own two overlapping file sets.
9. **What acceptance criteria prove success?** See §5.

---

## 3. Recommended first implementation slice (not approved)

**Phase S0 — after explicit user authorisation only:**

1. Record D/Q decisions and resolve ADR-019–026 status.
2. Execute Roadmap A **A1** (preserve data; fix lint/format or relocate scripts with approval) and **A9** (security/E2E/clean checks). A2/A7/A8 remain required before the stages/modules they gate.
3. Complete **Wave 0**: freeze Contract v1 JSON Schemas, fixtures and contract-test kit; create repo/CI templates and Stage C report template; define ports/data conventions and scoped-token/registry design; assign E09 policy/audit interface owner (P7-B07).

**Phase S1 — smallest end-to-end proof (after S0):**

4. Build **E03 standalone** in its approved repo with deterministic fake provider and optional Ollama CPU provider, contract tests, Stage C clean-clone report and Stage D security evidence.
5. Integrate **E03 only** into central SKYLAR through a registry entry, `ModuleClient`, scoped token, feature flag and adapter; prove contract parity, 401/403, failure 503, cancellation/kill switch, audit metadata and ON/OFF regression.

**Phase S2 — conditional additions (only after S1 evidence):**

- **M12 DevPilot MVP** if D4 approved: read-only offline audit of a bundled sample repo and/or `skylar`; all 12 requirements §5 criteria; no write actions.
- **E08** after A1/Q1 and E03/E06 contract/fixture interface: deterministic evaluation on golden fixture.
- **E11** only after D1 approved and A3/Q13 resolved plus E09 egress policy interface.
- Do **not** start Wave 1B or parallel multi-repo expansion until S1 passes Stage E and the user reviews evidence.

**Why this recommendation:** E03 has no required upstream module, is light on hardware, has a clear fake mode and proves the contract, auth, adapter, error, timeout, cancellation, feature-flag and rollback path. It yields a working module-to-central skeleton without requiring M12/D4, E11/D1, E08/A1 or multi-module coordination.

**Alternative orders (all conditional):**

- **M12-first:** acceptable only if D4 and Wave 0 evidence schema are approved; it can audit docs/baseline read-only and is low hardware risk, but it does not exercise central module auth/adapter integration.
- **E11-first:** acceptable only if D1/A3 and E09 egress interface are decided; it is meaningful for research functionality but currently has a false README claim and an unresolved home.
- **E08-first:** acceptable only after A1/Q1 is fixed and E03/E06 fake interfaces exist; low risk but narrow, and it depends on evaluation fixtures.
- **Full Wave 1A at once:** not recommended for the first slice; four modules and four prerequisites overload review and 2-core hardware.

---

## 4. Preconditions before any slice starts

| Precondition | Status | Evidence needed |
|---|---|---|
| D1–D10 approved/recorded; Q1–Q17 dispositioned | **Not met** | Canonical register entries |
| ADR-019–026 aligned and committed per user decision | **Not met** | P2/P3 |
| A1 green; A9 verified; `tasks.py check` exit 0 | **Not met** | Command logs |
| Wave 0 contract v1 frozen: schemas, fixtures, kit, Stage C template, CI template | **Not met** | Files + reference implementation pass |
| Scoped token/registry/ModuleClient design and E09 policy interface assigned | **Not met** | D6 + Wave 0 design |
| Q9 slice decision and Q17/Q18 Git handling | **Not met** | User record |
| User explicit authorisation under Part 10 | **Not met** | Part 10 authorisation record |

## 5. Acceptance criteria for the recommended S1 slice

1. Contract v1 schemas/fixtures/kit exist and E03 reference implementation passes 100% of kit items.
2. E03 Stage C clean clone with `uv sync --frozen` passes tests and serves `/health`, `/capabilities` and one execute capability offline with fake provider.
3. Optional Ollama CPU mode works within declared envelope on the baseline laptop (1B comfortable; no 3B/7B requirement).
4. Central `ModuleClient`/registry loads E03 only with matching contract version and valid scoped token; missing/wrong/expired/insufficient-scope tokens return 401/403.
5. Feature flag OFF preserves existing baseline; flag ON passes full central regression with zero new failures.
6. Module down/timeout/cancel returns clean degraded/503 and does not crash `skylar`; KillSwitch cancels active E03 tasks.
7. No secrets appear in logs, reports or error envelopes; egress is deny-by-default for the module.
8. Audit metadata is recorded centrally without private payloads.
9. `tasks.py check` exits 0; Playwright/security/clean-check evidence as required by A9 is attached; skipped/unrun checks are marked `unverified`.
10. README/status docs distinguish implemented vs planned; ledger unchanged until authorised update process; no unapproved source edits or pushes.

## 6. Safety exclusions preserved

- **SentinelMind** stays unimplemented, spec-only, mock-only inside M14; no runtime start before D3, M14 base, Q12, A7/Phase 12 and S1–S6. It is not part of the first slice.
- **DevPilot** stays unimplemented and read-only; M12 is a conditional S2 candidate, not part of S1.
- This assessment **does not approve or execute** any slice, decision or repo creation.
