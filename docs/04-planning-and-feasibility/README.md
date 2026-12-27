# Stage 4 — Planning and Feasibility

This stage owns roadmaps, waves, effort estimates, resource feasibility and readiness.

## Authoritative planning records

| Record | Location |
|---|---|
| Final planning package (Part 10) | [`roadmap/part-10/README.md`](../roadmap/part-10/README.md) |
| Final implementation roadmap | [`roadmap/part-10/FINAL_IMPLEMENTATION_ROADMAP.md`](../roadmap/part-10/FINAL_IMPLEMENTATION_ROADMAP.md) |
| Module-by-module roadmap (E01–E11, M01–M17) | [`roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md`](../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md) |
| Central platform roadmap | [`roadmap/part-04/CENTRAL_SKYLAR_PLATFORM_ROADMAP.md`](../roadmap/part-04/CENTRAL_SKYLAR_PLATFORM_ROADMAP.md) |
| Development waves and milestones | [`roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md`](../roadmap/part-04/DEVELOPMENT_WAVES_AND_MILESTONES.md) |
| Dependency and critical path | [`roadmap/part-04/DEPENDENCY_AND_CRITICAL_PATH.md`](../roadmap/part-04/DEPENDENCY_AND_CRITICAL_PATH.md) |
| Effort estimates and timeline | [`roadmap/part-04/EFFORT_ESTIMATES_AND_TIMELINE.md`](../roadmap/part-04/EFFORT_ESTIMATES_AND_TIMELINE.md) |
| Technology, licence and resource plan | [`roadmap/part-04/TECHNOLOGY_LICENCE_AND_RESOURCE_PLAN.md`](../roadmap/part-04/TECHNOLOGY_LICENCE_AND_RESOURCE_PLAN.md) |
| Approval and decision register | [`roadmap/part-04/APPROVAL_DECISION_REGISTER.md`](../roadmap/part-04/APPROVAL_DECISION_REGISTER.md) |
| Readiness matrices (Part 7) | [`roadmap/part-07/README.md`](../roadmap/part-07/README.md) |
| Resource feasibility research | [`research/MODULE_RESOURCE_FEASIBILITY.md`](../research/MODULE_RESOURCE_FEASIBILITY.md) |
| Hardware feasibility | [`architecture/MODULE_HARDWARE_FEASIBILITY.md`](../architecture/MODULE_HARDWARE_FEASIBILITY.md) |
| Risk register | [`research/RISK_REGISTER.md`](../research/RISK_REGISTER.md) |

## Waves (target order)

- **Wave 0:** contract v1, templates, registry and token design — foundation built (contract v1.0.0 frozen 19 Dec 2026).
- **Wave 1A:** M12 DevPilot MVP (built), E03 (built), E08 (not extracted), E11 if D1.
- **Wave 1B:** E06, M11, M02, M15, M12 increments.
- **Wave 2:** E04, E05, E01, E07, E02.
- **Wave 3:** M01, M09, M03, E09 helpers, E10 ports, M13, M14 base.
- **Wave 4:** M04, M06, M07, M08, M10, M17, M05, M16 and SentinelMind S1–S6.

## Central increments

- **C1:** registry/client/adapters, generic routing, scope checks, audit parity.
- **C2:** lifecycle manager, health poller, on-demand scheduler, resource mutex.
- **C3:** multi-module routing, registry API, cross-module export/delete.

## Feasibility constraints

- Hardware: Windows 11, i3-7100U, 16 GB RAM, Intel HD 620, no CUDA.
- Budget: ₹0/month mandatory infrastructure.
- Method: CPU-first, fake providers, synthetic fixtures, lightweight tests, one heavy workload at a time.
- Effort: Part 4 estimate about 16–26 months; Part 6 about 19–30 months at 2–3 focused hours/day. Both estimates are recorded; neither is silently chosen.

## Links

- **Upstream:** [Requirements and Scope](../03-requirements-and-scope/README.md)
- **Downstream:** [System Architecture](../05-system-architecture/README.md), [Roadmap and Future Evolution](../12-roadmap-and-evolution/README.md)
