# Engineering Effort Estimates and Realistic Schedule

**Status:** Planning estimates only (Part 4). **Zero calendar dates are promised.**  
**Working-Pace Baseline:** Solo developer working **2–3 focused hours/day, 5–6 days/week** (`~10–18 focused hours/week`, averaging `~5.5 focus-days/week` = `~286 focus-days/year`). One **focus-day** = one 2–3 hour focused session.

---

## 1. Evaluation of Part 3's 16–26 Month Estimate

Part 3 (`docs/research/MODULE_DEVELOPMENT_ROADMAP.md`) estimated **~16–26 months** for the 28-module ecosystem plus integration (with SentinelMind adding ~2–3 months if sequential). Let's verify the exact arithmetic:

- **Part 3 raw module sum (`E01–E11` + `M01–M17`):** `339–517 focus-days` (`62–94 weeks` at 5.5 sessions/week).
- **Part 3 central integration addition:** `+50–90 focus-days` (`+9–16 weeks`, partly overlapping).
- **Part 3 SentinelMind `S1–S6` addition:** `+40–70 focus-days` (`+7–13 weeks`).
- **Critical Audit Finding:** Part 3's 16–26 month headline **under-accounted** for three real workstreams:
  1. **Roadmap A Stabilisation (`A1–A9`):** Fixing `tasks.py check`, docs/HSTS/research reconciliation, Phase 12.5–12.8 + real-phone Gate 12, PostgreSQL CI check (`~12–22 focus-days`).
  2. **Cross-cutting Security Review, Documentation & Multi-Repo Maintenance Tax:** Maintaining CI, lockfiles, `pip-audit`, and Stage D security reviews across up to 29 repositories as the count grows (`~35–65 focus-days` over the lifecycle).
  3. **Hardware & Free-Tool Friction:** 2-core sequential test wait times (observed `~5 min` per full backend+frontend cycle), `llama3.2:1b` debugging, Windows quirks, and AI-tool verification re-runs.

**Revised Honest Part 4 Assessment:**  
- **Core Usable Ecosystem (Roadmap A + Wave 0 + Wave 1A/1B + Wave 2):** `~195–305 focus-days` -> **~8.5 to 14 months** realistic solo pace.
- **Full 28-Module Ecosystem + Central Integration (excluding SentinelMind `S1–S6`):** `~420–660 focus-days` -> **~18 to 28 months** realistic (conservative up to **34 months**).
- **Full Ecosystem + SentinelMind `S1–S6` Sequential:** `~460–730 focus-days` -> **~20 to 31 months** realistic (conservative up to **38 months**).
- **Conclusion:** Part 3's `16–26 months` corresponds closely to our **Best-Case to Realistic** range for modules + integration *without* SentinelMind or heavy solo maintenance drag; adding Roadmap A, security reviews, and SentinelMind pushes the realistic full-ecosystem span to **~20–31 months** (consistent with Part 8's 21.7 warning about studies, exams, and 25% buffer rule).

---

## 2. Effort Breakdown by Module (Focus-Days)

| Module | Dev Effort (fd) | Integration / Review / Docs Overhead (fd) | Total Effort (fd) | Complexity | Wave |
|---|---:|---:|---:|---|---|
| **M12** Software Eng + DevPilot | 10–15 (MVP) / 25–40 (full) | 4–6 | 14–21 (MVP) / 29–46 (full) | High (MVP Med–High) | 1A (MVP) -> 1B/2 (1.1/1.2) |
| **E03** LLM + Embed Contract | 7–10 | 3–5 | 10–15 | Medium | 1A |
| **E08** Evaluation | 6–10 | 2–3 | 8–13 | Low–Medium | 1A |
| **E11** Research (if D1 approved) | 6–10 | 3–4 | 9–14 | Medium | 1A |
| **E06** Voice | 6–9 | 2–4 | 8–13 | Low–Medium | 1B |
| **M11** LLM Benchmarking | 7–11 | 2–3 | 9–14 | Medium | 1B |
| **M02** Agent Evaluation | 8–12 | 2–4 | 10–16 | Medium | 1B |
| **M15** Agent Security | 8–12 | 3–4 | 11–16 | Medium | 1B |
| **E04** Memory | 10–14 | 4–6 | 14–20 | Medium | 2 |
| **E05** RAG | 12–18 | 4–6 | 16–24 | Medium–High | 2 |
| **E01** Chat | 10–15 | 4–6 | 14–21 | Medium | 2 |
| **E07** Tools | 15–22 | 5–7 | 20–29 | Medium–High | 2 |
| **E02** Agent Orchestration | 15–22 | 5–8 | 20–30 | Medium–High | 2 |
| **M01** LLM Optimisation | 10–15 | 3–5 | 13–20 | Medium–High | 3 |
| **M09** Explainable AI | 8–12 | 2–3 | 10–15 | Medium | 3 |
| **M03** Adaptive Memory | 15–22 | 4–6 | 19–28 | High | 3 |
| **E09** Security (helpers only) | 18–28 | 6–9 | 24–37 | High | 3 |
| **E10** Data (storage ports only) | 18–28 | 6–9 | 24–37 | High | 3 |
| **M13** Cloud/DevOps | 10–15 | 3–4 | 13–19 | Medium–High | 3 |
| **M14** Sec Compliance (base) | 15–25 | 4–6 | 19–31 | Medium–High | 3 (base) |
| **M14/sentinelmind** (`S1–S6`) | 40–70 | 6–10 | 46–80 | High | 4 (post-Phase 12) |
| **M04** Multimodal | 12–18 | 3–4 | 15–22 | Medium–High | 4 |
| **M06** Industrial Anomaly | 12–18 | 3–4 | 15–22 | Medium–High | 4 |
| **M07** Multilingual NLP | 15–22 | 3–5 | 18–27 | High | 4 |
| **M08** MLOps | 12–18 | 3–4 | 15–22 | Medium–High | 4 |
| **M10** RL Decision | 12–18 | 3–4 | 15–22 | Medium–High | 4 |
| **M17** Recommendation RL | 12–18 | 3–5 | 17–23 | Medium–High | 4 |
| **M05** Federated Learning | 10–15 | 2–4 | 12–19 | High | 4 |
| **M16** Video Intelligence | 15–22 | 4–6 | 19–28 | High | 4 |

---

## 3. Per-Wave Effort, Central Work & Critical Path Summary

| Phase / Wave | Module Effort (fd) | Central Platform / Integration / Security Effort (fd) | Total Wave Effort (fd) | Solo Calendar Estimate (at 5.5 fd/wk) |
|---|---:|---:|---:|---|
| **Roadmap A** (`A1–A9`) | — | 12–22 | 12–22 | 2.5–4 weeks |
| **Wave 0** (Foundation & Contracts) | — | 10–15 | 10–15 | 2–3 weeks |
| **Wave 1A** (`M12 MVP`, `E03`, `E08`, `E11*`, `C1`) | 29–45 | 12–18 | 41–63 | 7.5–11.5 weeks |
| **Wave 1B** (`E06`, `M11`, `M02`, `M15`, `M12 1.1`, `C2` start) | 37–56 | 10–16 | 47–72 | 8.5–13 weeks |
| **Wave 2** (`E04`, `E05`, `E01`, `E07`, `E02`, `M12 1.2`, `C2`) | 69–104 | 20–30 | 89–134 | 16–24 weeks |
| **Wave 3** (`M01`, `M09`, `M03`, `E09p`, `E10p`, `M13`, `M14 base`, `C3`) | 94–145 | 22–34 | 116–179 | 21–32.5 weeks |
| **Wave 4** (`M04–M08`, `M10`, `M16`, `M17`) | 100–152 | 16–28 | 116–180 | 21–33 weeks |
| **SentinelMind `S1–S6`** (inside `M14`) | 40–70 | 6–10 | 46–80 | 8.5–14.5 weeks |

- **Critical-Path Duration:** Driven sequentially by `Roadmap A (A1/A9)` -> `Wave 0` -> `E03` -> `E04/E05` & `E07` -> `E02` -> `E09p/E10p` -> `Central Stage E`, which spans **~160–245 focus-days (~7.5–11.5 months)** even before Wave 4 modules.
- **Expected Parallelism:** A solo developer can realistically run **at most 1 central task + 1–2 delegated bounded module tasks** concurrently across AI tools (to avoid review bottlenecks and 2-core laptop contention). Assuming a conservative **1.15×–1.25× effective solo+AI throughput gain** (offset by AI review/re-verification time), critical-path calendar drag drops by ~15–20%, but total review load remains the bottleneck.

---

## 4. Three Planning Scenarios (5–6 Sessions/Week)

| Scenario | Assumptions | Milestone 1 (Usable First Slice: RA+W0+W1A) | Milestone 3 (Stable Multi-Module Core: W2 Complete) | All 28 Modules (w/o SentinelMind) | All 28 + SentinelMind |
|---|---|---|---|---|---|
| **Best-Case** | Approvals immediate, 18 h/wk steady, ~1.25× AI delegation speedup, zero major Windows/migration surprises. | ~3 months | ~7.5 months | ~14–16 months | ~16–18 months |
| **Realistic** | 12–15 h/wk average (exams/life), ~1.1× net AI gain after mandatory verification/rework, normal debugging. | **~4.5–5.5 months** | **~10–13 months** | **~19–25 months** | **~22–30 months** |
| **Conservative** | 10 h/wk average, 25% Part 8 buffer applied, tool quota limits, `E09`/`E10`/Windows edge-case rework. | ~6.5–7.5 months | ~15–18 months | ~28–34 months | ~32–39 months |

---

## 5. Ecosystem Milestones & Measurable Exit Criteria

| Milestone | Scope Included | Target (Realistic) | Measurable Exit Criteria |
|---|---|---|---|
| **MS1: Stabilised Monolith & Frozen Foundation** | Roadmap A (`A1–A5`, `A9`) + Wave 0 | ~1.5 months | `tasks.py check` exits `0`; docs/HSTS/research claims reconciled; Contract v1 JSON schemas & contract test kit pass; 0 repos prematurely created. |
| **MS2: First Usable Slice (DevPilot + `E03`)** | Wave 1A (`M12 MVP`, `E03`, `E08`, `E11*`, `C1`) | ~4.5–5.5 months | `M12` DevPilot MVP audits `skylar` offline; `E03` + 1 module pass Stage C–E behind feature flags; central `skylar` streams chat via `E03` adapter with full regression pass. |
| **MS3: Verified Core & Hardened Mobile** | `A7` (Phase 12) + `A8` (Postgres) + Wave 1B + Wave 2 | ~10–13 months | Gate 12 passes on real phone; Postgres migrations verified in CI; `E01–E08`, `E11*`, `M02`, `M11`, `M15` pass Stage C–E; zero cross-module DB joins; failure isolation verified. |
| **MS4: Optimised Intelligence & Security Base** | Wave 3 (`M01`, `M03`, `M09`, `E09p`, `E10p`, `M13`, `M14 base`) | ~15–19 months | `M01` achieves ≥30–40% token cut within margin; `M03` beats baseline on temporal/multi-hop fixture; `E09`/`E10` regression suite 100% green; `M14` base passes synthetic SBOM/ASVS checks. |
| **MS5: Full Proposed Portfolio + SentinelMind** | Wave 4 (`M04–M08`, `M10`, `M16`, `M17`) + SentinelMind `S1–S6` | ~22–30 months | Every created repo passes Stage C CPU demo & licence review; heavy modules obey single-slot scheduler; SentinelMind remains mock-only in `M14`. |
| **MS6: Long-Term Maintenance Mode** | Ongoing pin updates, dependency audits, corpus refresh | Ongoing | Monthly `pip-audit`/`npm audit`/`gitleaks`, DevPilot regression scans, quarterly pin/contract compatibility checks. |
