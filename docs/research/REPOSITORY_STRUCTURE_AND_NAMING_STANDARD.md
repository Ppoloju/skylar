# Repository structure and naming standard

Status: **proposed standard for Part 4 and later**. This document records the actual structure at the Part 3 baseline and proposes the future documentation and repository layout. It does not authorise moving, renaming or deleting any existing file.

## 1. Actual structure at the Part 3 baseline (existing)

```text
skylar/
├── README.md
├── CONTRIBUTING.md
├── LICENSE
├── Makefile
├── .github/                  CI and pre-commit support
├── backend/                  uv workspace: FastAPI API, packages, tests, scripts, data
│   ├── api/                  FastAPI app and migrations
│   ├── packages/             core, llm, tools, memory, voice, research, agents, presence
│   ├── tests/                Python tests and fixtures
│   └── scripts/              task runner, evaluation, backup, research scripts
├── frontend/                 React + TypeScript page
├── idea/                     authoritative specification and ADR/appendices
├── modules/
│   └── sentinelmind/         specification and manifest only; no runnable code
├── setup/                    measured machine and free-GPU notes
├── docs/
│   └── architecture/         Part 2 proposed architecture (14 files)
└── reference/                read-only, git-ignored, never imported
```

Part 3 adds `docs/research/` and `docs/archive/reports/part-03/`. No application directory or existing document is moved.

## 2. Proposed future documentation tree (not yet applied)

```text
skylar/
├── README.md
├── idea/
│   ├── part-06-implementation-plan.md      only implementation ledger
│   └── part-10-appendices-g-m.md           existing ADR log
├── docs/
│   ├── architecture/
│   │   ├── README.md
│   │   ├── SKYLAR_MASTER_ARCHITECTURE.md
│   │   ├── EXISTING_MODULE_CATALOG.md
│   │   ├── SPECIALISED_MODULE_CATALOG.md
│   │   ├── MODULE_REPOSITORY_PLAN.md
│   │   ├── MODULE_API_STANDARD.md
│   │   ├── MODULE_REGISTRY_ARCHITECTURE.md
│   │   ├── MODULE_DEPENDENCY_MATRIX.md
│   │   ├── MODULE_DATA_OWNERSHIP.md
│   │   ├── STANDALONE_EXECUTION_STANDARD.md
│   │   ├── FINAL_INTEGRATION_STRATEGY.md
│   │   ├── MODULE_SECURITY_STANDARD.md
│   │   ├── MODULE_HARDWARE_FEASIBILITY.md
│   │   ├── MODULE_VERSIONING_AND_RELEASE_POLICY.md
│   │   ├── repositories/
│   │   │   ├── skylar.md
│   │   │   ├── skylar-module-chat.md
│   │   │   ├── ... one file per exact repository name ...
│   │   │   └── skylar-module-recommendation-rl.md
│   │   ├── decisions/
│   │   │   └── README.md                 index of approved decisions only
│   │   └── diagrams/                     source Mermaid diagrams if split from docs
│   ├── research/
│   │   ├── README.md
│   │   ├── github-repository-intelligence/
│   │   ├── devpilot/
│   │   ├── ai-agents/
│   │   ├── memory-and-rag/
│   │   ├── llm-optimisation/
│   │   ├── cybersecurity/
│   │   ├── cloud-and-devops/
│   │   └── module-research/
│   └── reports/
│       ├── README.md
│       ├── part-01/
│       ├── part-02/
│       └── part-03/
└── existing application directories remain unchanged
```

Rules:

- Part 2 architecture files stay where they are. Do not copy them into a second set.
- `docs/architecture/repositories/<repo>.md` is the future canonical short profile for each repository. The filename must exactly match the GitHub repository name.
- `docs/research/` holds evidence and research. It is not an implementation status source.
- `docs/reports/` holds phase reports and checkpoints, not the implementation ledger.
- The ADR log stays in `idea/part-10-appendices-g-m.md` because that is the existing authoritative location. `decisions/README.md` may index approved ADRs later, but must not create a competing ADR log.
- Part 3 does not create the full future tree. It creates the research/report folders and files needed now.

## 3. Canonical repository names

Every document, profile, registry entry and folder must use one of these exact names. Do not create short aliases such as `chat-module` or `skylar-memory`.

| ID | Exact repository name | Proposed profile filename |
|---|---|---|
| Central | `skylar` | `docs/architecture/repositories/skylar.md` |
| E01 | `skylar-module-chat` | `docs/architecture/repositories/skylar-module-chat.md` |
| E02 | `skylar-module-agent-orchestration` | `docs/architecture/repositories/skylar-module-agent-orchestration.md` |
| E03 | `skylar-module-llm` | `docs/architecture/repositories/skylar-module-llm.md` |
| E04 | `skylar-module-memory` | `docs/architecture/repositories/skylar-module-memory.md` |
| E05 | `skylar-module-rag` | `docs/architecture/repositories/skylar-module-rag.md` |
| E06 | `skylar-module-voice` | `docs/architecture/repositories/skylar-module-voice.md` |
| E07 | `skylar-module-tools` | `docs/architecture/repositories/skylar-module-tools.md` |
| E08 | `skylar-module-evaluation` | `docs/architecture/repositories/skylar-module-evaluation.md` |
| E09 | `skylar-module-security` | `docs/architecture/repositories/skylar-module-security.md` |
| E10 | `skylar-module-data` | `docs/architecture/repositories/skylar-module-data.md` |
| E11 | `skylar-module-research` | `docs/architecture/repositories/skylar-module-research.md` |
| M01 | `skylar-module-llm-optimisation` | `docs/architecture/repositories/skylar-module-llm-optimisation.md` |
| M02 | `skylar-module-agent-evaluation` | `docs/architecture/repositories/skylar-module-agent-evaluation.md` |
| M03 | `skylar-module-adaptive-memory` | `docs/architecture/repositories/skylar-module-adaptive-memory.md` |
| M04 | `skylar-module-multimodal` | `docs/architecture/repositories/skylar-module-multimodal.md` |
| M05 | `skylar-module-federated-learning` | `docs/architecture/repositories/skylar-module-federated-learning.md` |
| M06 | `skylar-module-industrial-anomaly` | `docs/architecture/repositories/skylar-module-industrial-anomaly.md` |
| M07 | `skylar-module-multilingual-nlp` | `docs/architecture/repositories/skylar-module-multilingual-nlp.md` |
| M08 | `skylar-module-mlops` | `docs/architecture/repositories/skylar-module-mlops.md` |
| M09 | `skylar-module-explainable-ai` | `docs/architecture/repositories/skylar-module-explainable-ai.md` |
| M10 | `skylar-module-rl-decision` | `docs/architecture/repositories/skylar-module-rl-decision.md` |
| M11 | `skylar-module-llm-benchmarking` | `docs/architecture/repositories/skylar-module-llm-benchmarking.md` |
| M12 | `skylar-module-software-engineering` | `docs/architecture/repositories/skylar-module-software-engineering.md` |
| M13 | `skylar-module-cloud-devops` | `docs/architecture/repositories/skylar-module-cloud-devops.md` |
| M14 | `skylar-module-security-compliance` | `docs/architecture/repositories/skylar-module-security-compliance.md` |
| M15 | `skylar-module-agent-security` | `docs/architecture/repositories/skylar-module-agent-security.md` |
| M16 | `skylar-module-video-intelligence` | `docs/architecture/repositories/skylar-module-video-intelligence.md` |
| M17 | `skylar-module-recommendation-rl` | `docs/architecture/repositories/skylar-module-recommendation-rl.md` |

SentinelMind does **not** get `skylar-module-sentinelmind`. It lives at `sentinelmind/` inside the M14 repository profile.

## 4. Standard independent module repository template

This is the default for Python modules. Keep the same outer shape in every repository so a new developer can navigate quickly.

```text
skylar-module-<name>/
├── README.md                 identity, quick start, standalone evidence
├── LICENSE
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── VERSION
├── pyproject.toml
├── uv.lock
├── .env.example              variable names and safe defaults only
├── .gitignore                ignores .env, data, models, outputs, caches
├── config/
│   └── example.yaml          optional non-secret defaults
├── docs/
│   ├── architecture.md
│   ├── api.md
│   ├── configuration.md
│   ├── standalone-demo.md
│   ├── testing.md
│   ├── hardware.md
│   └── licence-assessment.md
├── src/
│   └── module_package/
│       ├── api/              FastAPI routes and request/response models
│       ├── core/             configuration, logging, errors, auth
│       ├── services/         business logic
│       ├── models/           domain models and local persistence
│       ├── adapters/         external tools, model or storage adapters
│       ├── contracts/        pinned contract schemas and validators
│       └── main.py           ASGI entry point
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── contract/
│   └── fixtures/             small synthetic/public data only
├── examples/
│   └── request.*             sample capability call
├── scripts/
│   ├── demo.*                standalone CPU demo
│   └── download_models.*     optional, never automatic on import
└── .github/
    └── workflows/
        └── ci.yml            lint, type check, tests, secret scan, dependency audit
```

Folder rules:

- Do not add a folder with no clear job. Small modules may collapse `services/` or `adapters/` if the code stays simpler.
- `contracts/` pins the common module contract major/minor tested by that repository.
- `tests/fixtures/` contains only small, public or synthetic data. No real chats, documents, credentials, model weights or datasets.
- `config/` does not hold secrets.
- `docs/standalone-demo.md` must show exact commands and expected output.
- `examples/` holds request/response examples, not production credentials.

### Java / Spring Boot variation

Only SentinelMind needs a Java side. It lives inside the M14 repository:

```text
skylar-module-security-compliance/
├── src/                      Python M14 service
├── sentinelmind/
│   ├── README.md
│   ├── module.yaml
│   ├── ai/                   Python research package, own pyproject/lock if separate
│   ├── platform/             Spring Boot application
│   │   ├── pom.xml or build.gradle
│   │   ├── src/main/java/...
│   │   ├── src/main/resources/application.yml
│   │   └── src/test/java/...
│   ├── docs/
│   └── data/                 git-ignored; public/synthetic data only
└── tests/
```

The Java service and Python AI service are separate heavy processes with their own ports and mock-only rules. They are not forced into the Python directory layout. M14's Python service and SentinelMind must still expose the common contract for integrated capabilities.

## 5. Repository README identity block

Every module README starts with the same short block:

```markdown
# skylar-module-<exact-name>

An independent project in the SKYLAR ecosystem.

- Status: experimental | verified | integrated | deprecated
- Contract: version 1.x
- This module runs without the central SKYLAR repository, database and secrets.
- This repository is the canonical source for the module code.
- Integration adapters live in the central `skylar` repository.
```

## 6. Documentation and naming rules

1. One repository has one clear purpose. Do not add "misc" modules.
2. Use exact repository names in headings, file names, registry IDs and links.
3. Use Mermaid for diagrams so they review cleanly in Git.
4. Use predictable document names. Avoid duplicate README files with conflicting instructions.
5. Keep code, tests, configuration, runtime data and documentation separate.
6. Never commit `.env`, databases, backups, audio/video clips, model weights, large datasets or generated reports with private data.
7. Version the common contract. Do not edit a module's copied contract silently.
8. Every repository must be understandable from its README and docs by a new developer.
9. Every module must have a CPU demo that does not need a GPU or central SKYLAR.
10. Do not create alternative names or abbreviations in profiles or registry entries.

## 7. Current versus proposed change control

- Part 3 creates the research package and report only.
- No existing backend, frontend, `idea/` or Part 2 architecture file is moved or renamed.
- Creating the future `docs/architecture/repositories/` profile set, splitting repositories, or moving source code requires later approval.
- Once approved, each move must be a small commit with a working route or a standalone module check; the old implementation stays until the new module passes verification.
