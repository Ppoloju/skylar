# Development workflow

**Status:** Proposed repeatable workflow for all SKYLAR module development. Applies once the relevant approvals (D1–D10) are recorded; until then it governs planning and documentation work only.
**Source documents:** [`MODULE_DEVELOPMENT_LIFECYCLE.md`](MODULE_DEVELOPMENT_LIFECYCLE.md) (stage detail), [`STANDALONE_EXECUTION_STANDARD.md`](../../architecture/STANDALONE_EXECUTION_STANDARD.md), [`INTEGRATION_AND_RELEASE_STANDARD.md`](../../architecture/INTEGRATION_AND_RELEASE_STANDARD.md), [`docs/roadmap/part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md`](../part-04/STANDALONE_AND_INTEGRATION_EXECUTION_PLAN.md), [`docs/roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md`](../part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md).
**Date:** 2026-12-16

---

## 1. Workflow overview

```text
governance (this folder)
   │
   ▼
module proposal ──► scope/dependency/architecture approval ──► repo prep ──► contract approval
   │                                                                      │
   ▼                                                                      ▼
independent development ──► local testing ──► standalone verification (Stage C)
   │                                              │
   ▼                                              ▼
security & licence review (Stage D) ──► pull request ──► independent review
   │                                              │
   ▼                                              ▼
central adapter prep ──► integration testing (Stage E) ──► regression ──► versioned release (Stage F)
   │                                              │
   ▼                                              ▼
registry update ──► implementation-ledger update (only after verification)
```

Two tracks run in parallel per Part 4: **Roadmap A** (existing SKYLAR stabilisation, A1–A9) and **Roadmap B** (modular ecosystem, Waves 0–4). This workflow governs Roadmap B module work; Roadmap A items follow `idea/` ledger rules.

## 2. Phase 1 — Proposal and approval (before any code)

1. **Module proposal:** identify the module ID (E01–E11/M01–M17), scope, non-goals, and which `idea/` sections it derives from.
2. **Scope verification:** check `docs/architecture/MODULE_DEPENDENCY_MATRIX.md` for overlaps; confirm no other module owns the capability; check `MODULE_BY_MODULE_ROADMAP.md` profile.
3. **Dependency verification:** required vs optional deps; confirm deps are available offline/₹0-first.
4. **Architecture approval:** boundary, data ownership, trust zone, resource class recorded; user approves (Stage A gate).
5. **Repository preparation:** only after approval — create repo per `REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md` (pending D2/D10).
6. **Contract approval:** capability schemas drafted against Contract v1 (pending D5); contract fixtures added.

Acceptance: Stage A gate items in `DEVELOPMENT_WAVES_AND_MILESTONES.md` §2 all evidenced; approvals recorded in the decision register.

## 3. Phase 2 — Standalone-first development

Rules:

- The module is developed **inside its own repository** against the standalone standard — never inside the monorepo "temporarily".
- Clean-clone install must work from the lock file alone (`uv sync --frozen` equivalent).
- `.env.example` → `.env` with safe local values; fake providers and synthetic fixtures are the default.
- CPU-only demo mode is the default demonstration; heavy modes are opt-in and labelled.
- The module's internal implementation is **not** modified to suit central SKYLAR — integration happens via central adapter only.
- One implementation owner per task at a time (see `AI_TOOL_COORDINATION_WORKFLOW.md`).

Local testing loop: lint → format → typecheck → unit tests → contract tests → demo run → security tests. All offline by default.

## 4. Phase 3 — Standalone verification (Stage C)

Run the `STANDALONE_EXECUTION_STANDARD.md` §9 checklist in full and emit the Stage C report (§10): repo URL + commit/tag, OS/tool versions, commands + results, resource use, known limits, contract version tested. Evidence labels apply — `agent_reported` tool output is not `verified` until independently checked.

## 5. Phase 4 — Security, licence and quality review (Stage D)

Execute `SECURITY_AND_QUALITY_GATES.md`: threat model, auth/egress/secret/injection tests, licence assessment (`docs/licence-assessment.md`), dependency audit, DevPilot/independent verification where applicable. Failures block integration; they are not waived.

## 6. Phase 5 — Pull request and independent review

Follow `PULL_REQUEST_AND_RELEASE_WORKFLOW.md`: branch naming, commit rules (no AI trailers per `CONTRIBUTING.md`), PR template with evidence, independent reviewer (not the implementer), required checks green.

## 7. Phase 6 — Central integration (Stage E)

Per `INTEGRATION_AND_RELEASE_STANDARD.md` §3–5: registry entry, thin adapter, scoped token, feature flag (default off), audit wiring, health/scheduling. Then integration tests: parity, failure isolation, auth, cancellation, audit, resource scheduling, and **full central regression** with flag ON and OFF.

## 8. Phase 9 — Release and ledger (Stage F)

- Tag `vMAJOR.MINOR.PATCH`, update `CHANGELOG.md`, record central pin.
- Registry updated to the pinned version.
- `idea/part-06-implementation-plan.md` is ticked **only** for central-platform milestones whose own verification passed — module standalone completion does not tick Part 6 boxes. Module engineering readiness is tracked in wave gates, not the ledger.
- For E01–E11 extractions, legacy monorepo code removal requires separate sign-off after a stability soak.

## 9. Cross-cutting rules

- **One heavy workload at a time** on the i3/16 GB baseline; `heavy: true` modules run sequentially via the central scheduler.
- **₹0/month:** no paid service may become a mandatory dependency; free tiers are used within documented limits and never assumed permanent.
- **Honesty:** skipped/unrun tests are never reported as passed; proposed modules are never described as implemented.
- **Untrusted data:** all web/tool/model output is data, not instructions.
