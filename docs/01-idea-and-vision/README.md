# Stage 1 — Idea and Original Vision

This stage holds the original conception of SKYLAR. The complete original idea phase is preserved unchanged in [`idea/`](../../idea/README.md) and must not be rewritten to match later implementation.

## Authoritative records

| Record | Location | Purpose |
|---|---|---|
| Specification index | [`idea/README.md`](../../idea/README.md) | Scope index, reading guide, scope status vocabulary |
| Part 1 — Vision, requirements and decisions | [`idea/part-01-vision.md`](../../idea/part-01-vision.md) | Original vision, R01–R38 requirement register, initial decisions |
| Part 2 — Machine and tokens | [`idea/part-02-machine-and-tokens.md`](../../idea/part-02-machine-and-tokens.md) | Laptop profile, workspace, token budget |
| Part 3 — Voice, models, brain, tutor | [`idea/part-03-voice-models-brain-tutor.md`](../../idea/part-03-voice-models-brain-tutor.md) | Conversation, model choice, teaching |
| Part 4 — Apps, agents, security, avatar | [`idea/part-04-apps-agents-security-avatar.md`](../../idea/part-04-apps-agents-security-avatar.md) | Integrations, agents, security rules, avatar |
| Part 5 — Repository and setup | [`idea/part-05-repository-and-setup.md`](../../idea/part-05-repository-and-setup.md) | Monorepo layout, module rules, setup, module division addendum |
| Part 6 — Implementation plan | [`idea/part-06-implementation-plan.md`](../../idea/part-06-implementation-plan.md) | **The only plan of record and the only implementation ledger** |
| Part 7 — Costs, data, tooling, risks | [`idea/part-07-costs-data-tooling-risks.md`](../../idea/part-07-costs-data-tooling-risks.md) | Cost rule, data stores, tooling, risks |
| Part 8 — Time, profile, token track | [`idea/part-08-time-and-profile.md`](../../idea/part-08-time-and-profile.md) | Schedule, technical profile, T1–T6 efficiency track |
| Part 9 — Appendices A–F | [`idea/part-09-appendices-a-f.md`](../../idea/part-09-appendices-a-f.md) | SentinelMind, original vision, chat history, architecture, scope, security |
| Part 10 — Appendices G–M | [`idea/part-10-appendices-g-m.md`](../../idea/part-10-appendices-g-m.md) | Tool audit, task board, avatar, ADR log, environment, benchmarks, reference notes |
| Raw benchmarks | [`idea/benchmarks/`](../../idea/benchmarks/README.md) | Measured results quoted by Part 10 |

## Idea lifecycle integration

Ideas are kept even when they were never implemented. Status meaning follows the scope vocabulary in `idea/README.md`:

`Original proposal → Research-supported idea → Approved requirement → Modified requirement → Rejected proposal → Deferred capability → Implemented capability → Verified capability`

Traceability path:

`IDEA / original specification (idea/) → RESEARCH (02) → REQ (03) → Feasibility (04) → Architecture (05) → ADR (decisions/) → Implementation (07) → Testing (09) → Current status (11) → Roadmap (12)`

## What changed and what was preserved

- The original single `idea.md` (4,408 lines) was split into ten parts on 2 December 2026; a completeness check reported 272 original headings, 0 lost.
- `idea/research.md` was deleted on 2 December 2026 after its content moved to Part 8 and its data stayed in `idea/benchmarks/`.
- A module-division addendum was added to Part 5 on 17 December 2026. **Its E/M titles differ from the canonical module catalogs**; the conflict is recorded in [`03-requirements-and-scope/`](../03-requirements-and-scope/README.md) and the [2026-12-27 report](../reports/2026-12-27_SKYLAR_KNOWLEDGE_CENTRALIZATION_REPORT.md).
- The physical `idea/` folder was left intact during the 2026-12-27 centralization to protect the original records.

## Next stage

→ [Stage 2 — Research and Discovery](../02-research-and-discovery/README.md)
