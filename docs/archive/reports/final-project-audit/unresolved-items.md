# G — Unresolved items

Preserved open items. None closed by this audit; none invented resolutions.

## Decisions and questions

- **D1–D10** — all pending user approval (E11 boundary, 28-repo target, SentinelMind-in-M14, DevPilot-in-M12, contract freeze, scoped tokens, tech stacks, wave order, MCP, naming).
- **Q1–Q17** — all open in `docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md`. Factual updates noted in blueprint v1.2: Q17's files are now committed; A1's lint premise resolved.
- **Proposed Q18–Q20** — remain outside the official register pending user approval.
- **ADR-019–ADR-026** — present in `idea/part-10-appendices-g-m.md`; conflicts preserved unresolved.

## Technical gaps

- API contract remains `1.0-draft`; Wave 0 not established.
- A5 (`no-coauthor.yml`, `sync_agent_rules.py`) absent — manual commit controls only.
- HSTS documented but absent; `ANTHROPIC_API_KEY` unused; research route/UI vs README mismatch; `idea/README.md` + `part-05` §15.7 stale status text; ledger table rows 5/11 inconsistency — all Roadmap A owned.
- PostgreSQL parity unverified; live provider/voice/phone checks unverified; GitHub private-submodule auth/CI unverified.
- Google Jules availability ends 2026-12-31 (per part-08 matrix) — tool-set continuity risk to raise with the user before Part 8/9 reliance deepens.

## Governance

- Implementation remains blocked: no blanket authorisation; first slice (E03 fake-provider extraction) is proposed-only with blockers.
- Reference catalogue is research-only; no adoption approved; licence/maintenance rechecks required before any reuse.
- SentinelMind mock-only until Phase 12 + M14 base; DevPilot read-only.

## Update — 17 December 2026

Resolved after this audit: Q1, Q13, Q14, Q16 and Q17 in the register; A5 implemented (`no-coauthor.yml`, `scripts/sync_agent_rules.py` + generated rule files, `.githooks/commit-msg`, `install_hooks.ps1`, CI drift check); HSTS now emitted only when TLS is configured; `ANTHROPIC_API_KEY` documented as reserved; `idea/README.md`, `idea/part-05` §15.7 and ledger rows 5/11 corrected. Still open: D1–D10, Q2–Q12, Q15, Q18–Q20, ADR-019–026 conflicts, draft contract, Wave 0, PostgreSQL/live-check verifications, Jules EOL.
