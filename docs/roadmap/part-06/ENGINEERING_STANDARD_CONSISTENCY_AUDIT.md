# Engineering standard consistency audit

**Status:** Part 6 audit of Part 5 standards + workflow docs against Parts 2–4 and the existing monolith conventions.
**Date:** 2026-12-16
**Sources:** `docs/architecture/` (5 Part-5 standards + 14 Part-2 docs), `docs/roadmap/part-05/` (11 docs), AGENTS.md, existing `backend/` conventions.

---

## 1. Standards inventory and consistency

| Standard | Scope | Consistent with monolith? | Conflicts found |
|---|---|---|---|
| `ENGINEERING_STANDARDS.md` | Python 3.12/FastAPI/Pydantic/uv/SQLite-first conventions | Yes — matches `backend/` uv workspace reality | None; stack choices pending D7 but defaults match existing code |
| `REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md` | Repo layout, module repo template, docs placement | Yes — extends existing layout rules | None |
| `API_AND_CONTRACT_ENGINEERING_STANDARD.md` | Contract v1 draft, error envelope, versioning | Yes — consistent with `MODULE_API_STANDARD.md` | None — both mark contract as draft pending D5/D6 |
| `SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md` | Secrets, egress, confinement, approvals, audit, untrusted text | Yes — codifies existing monolith controls (headers, limits, approvals, AES-GCM backup, tokens) for modules | None |
| `INTEGRATION_AND_RELEASE_STANDARD.md` | Feature flags, pin/rollback, release gates, registry update | Yes — matches Part 4 C1–C3 plan | None |

## 2. Workflow consistency (Part 5 set)

| Doc | Check | Result |
|---|---|---|
| `DEVELOPMENT_WORKFLOW.md` | Branch/commit/PR rules vs AGENTS.md | Consistent — plain commits, no AI trailers, small commits, user-asked-only |
| `MODULE_DEVELOPMENT_LIFECYCLE.md` | 19 stages vs Part 4 Stage A–F | One workflow (see roadmap reconciliation §3) |
| `TESTING_AND_VERIFICATION_STRATEGY.md` | 10 layers, offline-by-default, honest reporting | Consistent with `tasks.py check` reality; evidence labels match DevPilot levels |
| `PULL_REQUEST_AND_RELEASE_WORKFLOW.md` | PR/release gates | Consistent with integration/release standard |
| `AI_TOOL_COORDINATION_WORKFLOW.md` | Six-tool task packets | Consistent with Part 4 allocation doc; no auto-communication assumed |
| `SECURITY_AND_QUALITY_GATES.md` | 21 controls | Consistent with security standards; maps to OWASP ASVS/AISVS/LLM-Agentic references |
| `DOCUMENTATION_GOVERNANCE.md` | Canonical locations | Applied by this part (report folders standardised) |
| `PART_04_SCOPE_RECONCILIATION.md` | Part 4 scope check | Confirms Part 4 stayed in planning scope |
| `DOCUMENTATION_CONSOLIDATION_PLAN.md` | Doc audit (220 links, 0 broken at Part 5 time) | Historical claim — Part 6 re-verified after moves (see validation) |

## 3. Cross-cutting checks

| Check | Result |
|---|---|
| Testing requirements consistent? | Yes — single strategy doc governs; module acceptance criteria reference it; no divergent coverage targets |
| Security rules conflicting? | No — central-authority model uniform; module-scoped tokens pending D6 everywhere |
| Repository templates differing? | One template standard; Wave 0 produces it; no competing template found |
| Release processes differing? | One release standard + PR workflow; module semver + contract versioning consistent |
| Evidence standards differing? | Five evidence labels used identically in DevPilot research, testing strategy, and now this part's reports |
| AI tool ownership unclear? | One implementation owner per task packet; consistent across Part 4 allocation and Part 5 workflow |

## 4. Findings

| ID | Sev | Finding | Status |
|---|---|---|---|
| P6-E1 | Informational | All five Part-5 standards are labelled proposed and depend on pending D5/D6/D7 — correctly not treated as approved | Recorded |
| P6-E2 | Low | `tasks.py check` currently fails on untracked eval scripts — the standards assume a green baseline that Roadmap A1 must restore first | Recorded; gates module extraction |
| P6-E3 | Informational | Part 5's "220 links, 0 broken" was true at its audit time; Part 6 moves required link updates — re-validation performed (see final report §27) | Resolved by this part's link pass |

No engineering-standard contradictions found.
