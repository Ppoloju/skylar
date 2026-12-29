# Decisions

This folder is the authoritative index for architecture decisions, approval decisions and open questions. Detailed records stay in their original locations.

## Where decisions live

| Type | Location |
|---|---|
| ADR log (ADR-001–ADR-018) | [`idea/part-09-appendices-a-f.md`](../01-idea-and-vision/idea/part-09-appendices-a-f.md) and [`idea/part-10-appendices-g-m.md`](../01-idea-and-vision/idea/part-10-appendices-g-m.md) |
| ADR-019–ADR-026 (modular ecosystem) | [`idea/part-10-appendices-g-m.md`](../01-idea-and-vision/idea/part-10-appendices-g-m.md) |
| ADR-027 | [`idea/part-10-appendices-g-m.md`](../01-idea-and-vision/idea/part-10-appendices-g-m.md) |
| ADR-028 | [`idea/part-10-appendices-g-m.md`](../01-idea-and-vision/idea/part-10-appendices-g-m.md) |
| Approval decisions D1–D10 and open questions Q1–Q17 | [`roadmap/part-04/APPROVAL_DECISION_REGISTER.md`](../roadmap/part-04/APPROVAL_DECISION_REGISTER.md) |
| Final decision and ADR reconciliation | [`roadmap/part-10/FINAL_DECISION_AND_ADR_RECONCILIATION.md`](../roadmap/part-10/FINAL_DECISION_AND_ADR_RECONCILIATION.md) |
| Decision and open question reconciliation | [`roadmap/part-06/DECISION_AND_OPEN_QUESTION_RECONCILIATION.md`](../roadmap/part-06/DECISION_AND_OPEN_QUESTION_RECONCILIATION.md) |
| Decision and approval blockers | [`roadmap/part-07/DECISION_AND_APPROVAL_BLOCKERS.md`](../roadmap/part-07/DECISION_AND_APPROVAL_BLOCKERS.md) |
| Source-of-truth and document authority | [`roadmap/part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md`](../roadmap/part-06/SOURCE_OF_TRUTH_AND_DOCUMENT_AUTHORITY.md) |

## Approval decisions (D1–D10)

Resolved by the user on 17–18 December 2026 (details in the approval register):

| ID | Subject | Resolution |
|---|---|---|
| D1 | E11 research boundary | Approved: E11 `skylar-module-research` |
| D2 | 28-module / 29-repository target | Approved as target with staged creation |
| D3 | SentinelMind inside M14 | Approved: stays inside M14, mock-only |
| D4 | DevPilot inside M12 | Approved: read-only subsystem inside M12 |
| D5 | Contract v1 and additions | Approved; contract v1.0.0 frozen 19 Dec 2026 |
| D6 | Scoped per-module bearer tokens | Approved |
| D7 | Per-module technology stacks, SQLite-first | Approved |
| D8 | Waves 0–4 order | Approved |
| D9 | MCP optional, off by default | Approved |
| D10 | Repository names and documentation layout | Approved |

## Key ADRs referenced in active work

| ADR | Subject |
|---|---|
| ADR-009 | Native Windows |
| ADR-012 | Frontend served from API origin |
| ADR-013 / ADR-014 | Piper GPL boundary (separate process) |
| ADR-015 / ADR-027 | pgvector deferred |
| ADR-028 | E03 owns LLM routing; central packages/llm is legacy fallback |
| ADR-017 | No containers |
| ADR-019–ADR-026 | Modular ecosystem decisions |

See the original ADR log for exact text and status. Historical records are not rewritten.

## Open items and conflicts

- The Part 10 snapshot (17 December 2026) recorded D1–D10 and Q1–Q17 as pending; the approval register records their resolution on 17–18 December 2026. The approval register is the later record.
- Proposed Q18–Q20 remain outside the official register.
- Unresolved traceability (per-idea research IDs, per-module requirement IDs) is marked in the relevant stage pages.

## Links

- [Project Knowledge Map](../PROJECT_KNOWLEDGE.md)
- [Requirements and Scope](../03-requirements-and-scope/README.md)
- [Roadmap and Future Evolution](../12-roadmap-and-evolution/README.md)
