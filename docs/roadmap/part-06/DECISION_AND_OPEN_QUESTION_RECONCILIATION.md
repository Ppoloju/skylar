# Decision and open-question reconciliation

**Status:** Part 6 preservation check of D1–D10 and Q1–Q17, plus new Part 6 findings kept separate.
**Date:** 2026-12-16

**Update 18 December 2026:** D1–D10 and Q2–Q12, Q15 were resolved by the user; see [`APPROVAL_DECISION_REGISTER.md`](../part-04/APPROVAL_DECISION_REGISTER.md). This file records the 16 December 2026 preservation check.
**Canonical register:** [`docs/roadmap/part-04/APPROVAL_DECISION_REGISTER.md`](../part-04/APPROVAL_DECISION_REGISTER.md); research-side register [`docs/research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md`](../../research/RESEARCH_DECISIONS_AND_OPEN_QUESTIONS.md).

---

## 1. Status preservation rule applied

A decision is approved **only** by explicit user approval recorded in the conversation or an authoritative decision record. Progressing to Part 6 approves nothing. Every item below was re-read in the register and remains **pending** — no status was changed, no recommendation was promoted.

## 2. D1–D10 — all pending

| ID | Decision (short) | Current proposal | Status | Depends on / gates |
|---|---|---|---|---|
| D1 | E11 `skylar-module-research` boundary | Approve as 11th existing-module boundary | **Pending** | Wave 1A inclusion; fallback = keep research inside monolith |
| D2 | 28-module / 29-repo target with staged creation | Approve phased repo creation | **Pending** | Gates all repo creation |
| D3 | SentinelMind inside M14, mock-only | Approve location + isolation | **Pending** | Gates M14 scope; runtime still needs A7 |
| D4 | DevPilot inside M12 (Option B, read-only) | Approve read-only engineering intelligence | **Pending** | Gates M12 MVP scope |
| D5 | Contract v1 + Part 3 additions, Wave 0 freeze | Approve contract scope then freeze | **Pending** | Blocks Wave 0 |
| D6 | Scoped per-module bearer tokens | Approve token model | **Pending** | Blocks Wave 0 security design |
| D7 | Per-module tech stacks / SQLite-first | Approve stack matrix | **Pending** | Blocks Wave 0 templates |
| D8 | Waves 0–4 order | Approve wave sequence | **Pending** | Blocks Roadmap B start |
| D9 | MCP optional / off by default | Approve optional MCP | **Pending** | Contract detail |
| D10 | Repo names + docs layout | Approve naming | **Pending** | Blocks Wave 0 repo creation |

## 3. Q1–Q17 — all open

Q1 baseline lint fix · Q2 licence posture · Q3 repo visibility · Q4 ports allocation · Q5 Phoenix/observability choice · Q6 scanner selection · Q7 Corsair/Hindsight identity · Q8 Wave 1A exact scope · Q9 Oracle VM option · Q10 repo profiles/templates · Q11 M14 timing · Q12 research-route disposition · Q13 README research claim · Q14 HSTS discrepancy · Q15 Phase 6B closure · Q16 no-coauthor workflow · Q17 uncommitted files handling.

(Full wording in the canonical register — preserved verbatim; this table is an index, not a replacement.)

## 4. New Part 6 findings — kept OUT of the Q-register

Per instructions, new questions are **not** silently added to Q1–Q17. Proposed additions for user consideration:

| Proposed ID | Question | Origin |
|---|---|---|
| Q18 (proposed) | Should `docs/` (Parts 2–6 output, currently untracked) be committed, and in what commit structure? | P6-10; relates to Q17 |
| Q19 (proposed) | If D1 is rejected, where do `packages/research` functions permanently live — monolith, central platform, or dropped? | P6-M3 |
| Q20 (proposed) | Should the blueprint be re-baselined (version bump) after each subsequent part, or remain a Part-6 snapshot? | P6-11 |

These are **proposals only** — they become official only if the user approves incorporation.

## 5. Consistency check across registers

| Check | Result |
|---|---|
| D/Q IDs consistent between Part 3 research register and Part 4 approval register | Yes — Part 4 register is the consolidated canonical list (D1–D10, Q1–Q17) |
| Any decision marked approved anywhere in docs? | No — spot-checked blueprint, catalogs, roadmaps: all carry pending/proposed labels |
| Any module described as implemented? | No |
| Contract status consistent? | `1.0-draft` everywhere until Wave 0 freeze |
| New conflicts discovered in Part 6? | P6-01 (report locations — resolved), P6-M3 (E11 fallback gap), P6-E2 (lint baseline) — none rise to decision-register changes |

## 6. Findings

| ID | Sev | Finding | Status |
|---|---|---|---|
| P6-Q1 | Informational | Q17 (uncommitted files) now also covers the entire `docs/` tree — scope grew since Part 5 | Recorded; Q18 proposed |
| P6-Q2 | Medium | All 10 decisions + 17 questions pending means **zero** modular work is authorised — correct state, but Part 7 must treat approval collection as its central activity | Recorded for Part 7 |
