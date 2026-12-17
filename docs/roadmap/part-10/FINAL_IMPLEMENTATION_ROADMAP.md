# Final implementation roadmap

**Status:** Part 10 reconciliation. No implementation is authorised.

## 1. Roadmap A — existing SKYLAR stabilisation

Roadmap A tasks remain open:

- A1: `tasks.py check` baseline.
- A2: HSTS documentation/code mismatch and unused `ANTHROPIC_API_KEY`.
- A3: research route documentation/implementation mismatch.
- A4: documentation drift.
- A5: missing no-coauthor workflow and rule-sync script.
- A6: Phase 6B closure decision.
- A7: Phase 12 closure.
- A8: PostgreSQL verification.
- A9: clean security and E2E re-verification.

A1 and A9 gate module extraction. A2 and A7 gate remote exposure and E09 work. A8 gates database-related Wave 2 work. A7 gates SentinelMind runtime.

## 2. Roadmap B — modular ecosystem

Waves remain proposed:

- Wave 0: contract, templates, registry and token design.
- Wave 1A: M12 DevPilot MVP, E03, E08, E11 if D1, central adapter proof C1.
- Wave 1B: E06, M11, M02, M15, M12 increments.
- Wave 2: E04, E05, E01, E07, E02 after A8.
- Wave 3: M01, M09, M03, E09 helpers, E10 ports, M13, M14 base.
- Wave 4: M04, M06, M07, M08, M10, M17, M05, M16 and SentinelMind S1–S6.

## 3. Effort reconciliation

Part 4 estimated approximately 16–26 months at 2–3 focused hours per day, 5–6 days per week. Part 6 carried approximately 19–30 months.

Part 10 records both estimates and does not silently select one. The difference reflects broader inclusion of stabilisation, governance, Wave 0, central increments, DevPilot, SentinelMind and verification work.

## 4. Resource assumptions

- Windows 11.
- Intel Core i3-7100U.
- 16 GB RAM.
- Intel HD 620.
- No CUDA.
- ₹0/month mandatory infrastructure budget.

Use CPU-first development, fake providers, synthetic fixtures, lightweight tests and one heavy workload at a time. Do not require paid infrastructure, cloud GPUs, Docker, Kubernetes or large local models.

## 5. Roadmap conclusion

The roadmap is coherent as a planning target. It is blocked by pending decisions, A1/A9, Wave 0 absence and missing evidence.
