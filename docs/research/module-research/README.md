# Module research profiles

Status: **research profiles for all 28 proposed modules** (E01–E11 existing boundaries, M01–M17 new specialised modules). None of the independent repositories exists yet.

## Files

- [EXISTING_MODULE_RESEARCH.md](EXISTING_MODULE_RESEARCH.md) — E01–E11.
- [SPECIALISED_MODULE_RESEARCH.md](SPECIALISED_MODULE_RESEARCH.md) — M01–M17.

Related cross-cutting documents:
- [../MODULE_TECHNOLOGY_DECISION_MATRIX.md](../MODULE_TECHNOLOGY_DECISION_MATRIX.md)
- [../MODULE_RESOURCE_FEASIBILITY.md](../MODULE_RESOURCE_FEASIBILITY.md)
- [../MODULE_DEVELOPMENT_ROADMAP.md](../MODULE_DEVELOPMENT_ROADMAP.md)
- [../RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md](../RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md)
- [../REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md](../REPOSITORY_STRUCTURE_AND_NAMING_STANDARD.md)

## How to read a profile

Every module profile uses the same 21 fields:

1. Module ID and exact repository name.
2. Existing or proposed status.
3. Purpose and scope.
4. Features.
5. Internal components.
6. Recommended architecture.
7. Recommended technology stack.
8. Suitable open-source references.
9. Reusable tools and libraries.
10. Dependencies.
11. Data ownership.
12. API contract requirements.
13. Security boundaries.
14. Testing strategy.
15. CPU-only demonstration strategy.
16. Optional GPU/cloud strategy.
17. Estimated development complexity.
18. Estimated development time.
19. Major risks.
20. Acceptance criteria.
21. Integration readiness criteria.

## Common defaults

- Default stack: Python 3.12 + FastAPI + Pydantic + `uv`.
- Common contract: versioned HTTP, `GET /health`, `GET /capabilities`, `POST /v1/execute`, `GET /v1/status/{task_id}`, cancel, with Part 3 additions for streaming, idempotency, untrusted content and contract tests.
- Default binding: `127.0.0.1`, module-specific token when integrated, default-deny egress.
- Every module has a CPU-only offline demo with synthetic/tiny public fixtures.
- No module imports SKYLAR central packages or another module. No direct central vault/DB access.
- Heavy/optional modes are explicit and not used in the default test path.
- DevPilot lives inside M12 `skylar-module-software-engineering`; SentinelMind lives inside M14 `skylar-module-security-compliance`.
- Development-time estimates are rough. One "focus-day" means one 2–3 hour session. Estimates are not ledger entries and not commitments.

## Readiness labels used in Part 3

| Label | Meaning |
|---|---|
| Research ready | Profile, scope, dependencies and risks are documented |
| Technology proposed | Stack is recommended but needs user approval before implementation |
| Contract mapped | Required capabilities and boundary are listed; final schemas need approval |
| Hardware feasible | Has a CPU demo path on the documented laptop |
| Outstanding question | Needs a decision or experiment before/during implementation |

All 28 modules are research-ready at profile level. No module is implemented, verified or integrated.
