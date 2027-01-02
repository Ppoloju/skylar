# SKYLAR modular ecosystem architecture (Part 2)

Status: **target architecture with partial implementation** (updated 2027-01-02). D1–D10 and Q1–Q17 were resolved on 17–18 December 2026, and contract v1.0.0 was frozen on 19 December 2026. Three independent module repositories now exist locally: `modules/skylar-module-software-engineering/` (M12), `modules/skylar-module-llm/` (E03) and `modules/skylar-module-research/` (E11). They are registered Git submodules in `.gitmodules`, pinned to commits in the central index as described in [`MODULE_REPOSITORY_PLAN.md`](MODULE_REPOSITORY_PLAN.md) §11. E11 is standalone with Stage C passed; it has no central adapter and is not enabled in `config/modules.yaml` yet. The remaining 25 module repositories are proposed. Core runtime behaviour stays in the central monolith, with central registry, module token, gateway scope-check, generic execute/status routes and adapter support; central chat uses E03 when its flag and the network switch are on. See the [complete audit](../reports/2026-12-26_SKYLAR_COMPLETE_REPOSITORY_AUDIT.md).

This folder holds the Part 2 design for splitting existing SKYLAR capabilities and adding 17 specialised modules. The existing specification in [`idea/`](../01-idea-and-vision/idea/README.md) remains authoritative. [`idea/part-06-implementation-plan.md`](../01-idea-and-vision/idea/part-06-implementation-plan.md) remains the only implementation ledger.

## Documents

| Document | Purpose |
|---|---|
| [SKYLAR_MASTER_ARCHITECTURE.md](SKYLAR_MASTER_ARCHITECTURE.md) | Overall ecosystem, boundaries, trust zones and development stages |
| [EXISTING_MODULE_CATALOG.md](EXISTING_MODULE_CATALOG.md) | E01–E11 extracted from the current repository |
| [SPECIALISED_MODULE_CATALOG.md](SPECIALISED_MODULE_CATALOG.md) | M01–M17 new specialised modules |
| [MODULE_REPOSITORY_PLAN.md](MODULE_REPOSITORY_PLAN.md) | Repository count, names, ownership and standard repository contents |
| [MODULE_API_STANDARD.md](MODULE_API_STANDARD.md) | Common HTTP contract, schemas, auth, errors and async tasks |
| [MODULE_REGISTRY_ARCHITECTURE.md](MODULE_REGISTRY_ARCHITECTURE.md) | Central registry, discovery, routing, health and scheduling |
| [MODULE_DEPENDENCY_MATRIX.md](MODULE_DEPENDENCY_MATRIX.md) | Dependencies, optional integrations and overlap ownership |
| [MODULE_DATA_OWNERSHIP.md](MODULE_DATA_OWNERSHIP.md) | Who owns each data class and how sharing works |
| [STANDALONE_EXECUTION_STANDARD.md](STANDALONE_EXECUTION_STANDARD.md) | How each module runs without the SKYLAR repository |
| [FINAL_INTEGRATION_STRATEGY.md](FINAL_INTEGRATION_STRATEGY.md) | Stage D/E integration and the central changes needed |
| [MODULE_SECURITY_STANDARD.md](MODULE_SECURITY_STANDARD.md) | Security boundaries, permissions, egress and audit rules |
| [MODULE_HARDWARE_FEASIBILITY.md](MODULE_HARDWARE_FEASIBILITY.md) | Resource classes for the documented laptop and for optional cloud use |
| [MODULE_VERSIONING_AND_RELEASE_POLICY.md](MODULE_VERSIONING_AND_RELEASE_POLICY.md) | Versioning, compatibility, releases and deprecation |
| [MODULE_TOKEN_DESIGN.md](MODULE_TOKEN_DESIGN.md) | Scoped per-module token shape, rotation, revocation and storage (Wave 0 design) |
| [WAVE_0_FOUNDATION.md](WAVE_0_FOUNDATION.md) | Wave 0 record: frozen contract v1 location, the 20 deliverables, evidence and what stays open |

## Part 5 engineering standards

Added by Part 5. The status line in each document records what is built and what remains proposed.

| Document | Purpose |
|---|---|
| [ENGINEERING_STANDARDS.md](ENGINEERING_STANDARDS.md) | Language, tooling, coding, config and dependency conventions |
| [REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md](REPOSITORY_AND_MODULE_STRUCTURE_STANDARD.md) | Normative module repository layout; mandatory vs conditional items |
| [API_AND_CONTRACT_ENGINEERING_STANDARD.md](API_AND_CONTRACT_ENGINEERING_STANDARD.md) | Contract engineering rules; contract v1.0.0 frozen 19 December 2026 |
| [SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md](SECURITY_AND_PRIVACY_ENGINEERING_STANDARD.md) | Implementation-level security/privacy rules extending MODULE_SECURITY_STANDARD |
| [INTEGRATION_AND_RELEASE_STANDARD.md](INTEGRATION_AND_RELEASE_STANDARD.md) | Stage E integration components, gates and release/rollback rules |

Part 5 workflow documents live in [`docs/roadmap/part-05/`](../roadmap/part-05/README.md); consolidation registers in [`DOCUMENTATION_CONSOLIDATION_PLAN.md`](../roadmap/part-05/DOCUMENTATION_CONSOLIDATION_PLAN.md).

Architecture decisions ADR-019 to ADR-026 are added to the existing ADR log in [`idea/part-10-appendices-g-m.md`](../01-idea-and-vision/idea/part-10-appendices-g-m.md), because that is the existing authoritative ADR location.

## Wave 0 artefacts outside this folder

- Frozen contract v1: [`contracts/modules/v1/`](../../contracts/modules/v1/CONTRACT.md) (schemas, fixtures, egress policy, shared test kit).
- Module repository and Stage C report templates: [`templates/`](../../templates/README.md).
- Registry configuration example: [`config/modules.yaml.example`](../../config/modules.yaml.example).

## Reading rule

Statements marked **existing** describe code present at the Part 1 audit baseline. Statements marked **proposed** describe target design that still needs implementation. Statements in [WAVE_0_FOUNDATION.md](WAVE_0_FOUNDATION.md), [MODULE_REGISTRY_ARCHITECTURE.md](MODULE_REGISTRY_ARCHITECTURE.md) and [MODULE_TOKEN_DESIGN.md](MODULE_TOKEN_DESIGN.md) record which parts are now built.
