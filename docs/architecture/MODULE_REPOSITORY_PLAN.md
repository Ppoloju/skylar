# Module repository plan

Status: **partly created** (updated 2027-01-02). D2 and D10 were resolved on 18 December 2026. Three repositories exist: `Ppoloju/skylar-module-llm` (E03), `Ppoloju/skylar-module-software-engineering` (M12) and `Ppoloju/skylar-module-research` (E11). Their local clones are `modules/skylar-module-llm/`, `modules/skylar-module-software-engineering/` and `modules/skylar-module-research/`. They match the naming convention and are registered as Git submodules in the central `.gitmodules`, pinned in the central index. E11 is a standalone module with Stage C passed; it has no central adapter and is not enabled in `config/modules.yaml` yet. The other 25 module repositories remain proposed. Do not create them automatically.

## 1. Repository count

| Item | Count |
|---|---:|
| Existing module repositories (E01–E11) | 11 |
| New specialised module repositories (M01–M17) | 17 |
| **Module repositories** | **28** |
| Central SKYLAR repository (`skylar`) | 1 |
| **Total repositories** | **29** |

Why 11 existing modules: the audit found web research (`backend/packages/research`) as a real existing capability that E01–E10 did not cover. It is proposed as E11 instead of being forced into E05 document RAG. If the user rejects E11, the count returns to 27 module repositories plus the central repository (28 total), and research stays in the central repository until another owner is agreed.

SentinelMind is a subproject inside the M14 repository (`sentinelmind/`). It does not add a repository. A separate `skylar-module-sentinelmind` repository can be proposed later only if the user approves that boundary.

## 2. Naming convention

- Central repository: `skylar`.
- Module repositories: `skylar-module-<short-name>`.
- Lowercase ASCII letters, digits and hyphens only.
- Topics: `skylar` first, then the module name topic, then the module tag (for example `e03`, `m12`, `e11`), plus `skylar-module` and other existing topics. GitHub shows topics in alphabetical order.
- Default visibility: private until the owner chooses to publish.

## 3. Full proposed repository list

### Existing modules

| ID | Repository | Purpose |
|---|---|---|
| E01 | `skylar-module-chat` | Chat, conversations, context and history |
| E02 | `skylar-module-agent-orchestration` | Agent loop, registry, task board, coordinator |
| E03 | `skylar-module-llm` | Local/cloud model providers, routing and model catalogue |
| E04 | `skylar-module-memory` | Long-term memory, scopes, recall and review |
| E05 | `skylar-module-rag` | Document ingestion, chunking, retrieval and citations |
| E06 | `skylar-module-voice` | Speech-to-text, text-to-speech and audio interfaces |
| E07 | `skylar-module-tools` | Tool registry, permission gate and approvals |
| E08 | `skylar-module-evaluation` | Existing evaluation scripts and benchmark runner |
| E09 | `skylar-module-security` | Platform security policy, audit, privacy and backup helpers |
| E10 | `skylar-module-data` | Managed persistence, migrations and export/import |
| E11 | `skylar-module-research` | Web search, fetch, research pipeline and verification |

### New specialised modules

| ID | Repository | Purpose |
|---|---|---|
| M01 | `skylar-module-llm-optimisation` | Hardware-aware optimisation and token economy |
| M02 | `skylar-module-agent-evaluation` | Agent evaluation, traces and reliability |
| M03 | `skylar-module-adaptive-memory` | Adaptive memory and GraphRAG |
| M04 | `skylar-module-multimodal` | Multimodal understanding and cross-modal retrieval |
| M05 | `skylar-module-federated-learning` | Privacy-preserving federated learning research |
| M06 | `skylar-module-industrial-anomaly` | Industrial anomaly and defect intelligence |
| M07 | `skylar-module-multilingual-nlp` | Multilingual and Indian language NLP |
| M08 | `skylar-module-mlops` | Automated ML and MLOps lifecycle |
| M09 | `skylar-module-explainable-ai` | Explainability, fairness and uncertainty |
| M10 | `skylar-module-rl-decision` | Reinforcement learning decision intelligence |
| M11 | `skylar-module-llm-benchmarking` | LLM benchmarking and prompt evaluation |
| M12 | `skylar-module-software-engineering` | Software engineering intelligence |
| M13 | `skylar-module-cloud-devops` | Cloud and DevOps intelligence |
| M14 | `skylar-module-security-compliance` | Vulnerability assessment, compliance and SentinelMind |
| M15 | `skylar-module-agent-security` | Agent security testing and protection |
| M16 | `skylar-module-video-intelligence` | Multi-environment video and event intelligence |
| M17 | `skylar-module-recommendation-rl` | LLM-augmented RL for product recommendation |

### Central repository

| Repository | Scope |
|---|---|
| `skylar` | FastAPI gateway, React UI, registry, orchestration, policy and audit enforcement, adapters, specification |

## 4. Required repository identity statement

Every module README starts with a block like this:

```markdown
# skylar-module-example

An independent project in the SKYLAR ecosystem.

- This module was designed to become an integrated SKYLAR module.
- It follows the SKYLAR module contract, version 1.x.
- It runs without the central SKYLAR repository, its database and its secrets.
- Its tests, documentation, dependencies and releases are maintained here.
- Integration code lives in the central `skylar` repository as an adapter and registry entry.
- Module source code is canonical here; SKYLAR does not copy it.
```

## 5. Required contents of each module repository

```text
skylar-module-<name>/
  README.md                  identity, standalone quick start, contract summary
  LICENSE                    module licence or licence assessment
  SECURITY.md                reporting and security boundary
  CHANGELOG.md               human-readable release history
  VERSION                    semantic version
  docs/
    architecture.md          boundaries, data flow, dependencies
    installation.md          clean install steps
    configuration.md         every environment variable and default
    api.md                   endpoints/capabilities and examples
    standalone-demo.md       commands and expected result
    testing.md               tests and how to run them
    licence-assessment.md    dependency licence review
  src/ or package code       module implementation
  tests/                     unit, contract and security tests
  .env.example               names and safe defaults only; no secrets
  pyproject.toml + uv.lock   or the chosen stack's dependency files
  .github/workflows/ci.yml   lint, type check, tests, contract tests
  examples/config.example.*  example configuration
  scripts/demo.*             standalone demonstration
```

For hardware-heavy modules, add `docs/hardware.md`, CPU demo mode instructions and model/dataset download steps kept outside Git.

## 6. Independence requirements

Each repository must show all of these from a clean clone:

1. Clone the repo.
2. Install dependencies from its own lock file.
3. Copy `.env.example` to `.env` and set safe local values.
4. Start with its documented command.
5. Call `/health`, `/capabilities` and one capability.
6. Run its full test suite without the central SKYLAR repo or network unless the test is marked live.
7. Write logs/status to its own local data directory.
8. Stop with one documented command without affecting other modules.

No module imports from `skylar`, `skylar_api`, or another module's repository. Cross-module calls use the HTTP contract.

## 7. Ownership and maintenance

- The module repository is the canonical source of its code.
- The central platform keeps only adapters, registry entries and configuration.
- Each module has its own maintainer notes, issue labels and release tags.
- A module release is accepted into SKYLAR only after Stage C verification.
- The central platform pins a tested module version and compatible contract major.

## 8. Licence policy

- Default for new SKYLAR-authored code: MIT, unless a module needs a different licence because of its dependencies.
- Keep third-party notices with any copied code.
- Do not add a module dependency with a licence that conflicts with the intended distribution.
- The existing voice boundary stays as ADR-013/014: Piper is invoked as a separate process; any distribution that bundles it must meet GPL-3.0-or-later duties.
- Record the assessment in `docs/licence-assessment.md` before release.

## 9. CI baseline

Every repository CI runs:
- Format and lint.
- Type check where the language supports it.
- Unit tests with no network and no private data.
- Contract tests against the common API standard.
- Security checks: secret scan, dependency audit, and a check that `.env`, data and model files are ignored.

Optional jobs: live-provider tests, GPU tests, integration tests against another module. Optional jobs are labelled and never required for the default offline pass.

## 10. No automatic creation

Part 2 does not run `gh repo create`, does not push code, and does not split the monorepo. Repository creation starts only after user approval and only for the approved count and names.

## 11. Submodule registration

**Status: registered in `.gitmodules`.** The project owner asked to solve the checkout issue, so all three existing module repositories are now Git submodules. No module folder moved, and module repository contents are not copied into the central repository. `git clone --recurse-submodules` includes all three modules; the central app still runs without them.

The registered `.gitmodules` content is:

```ini
[submodule "modules/skylar-module-llm"]
	path = modules/skylar-module-llm
	url = https://github.com/Ppoloju/skylar-module-llm.git
[submodule "modules/skylar-module-software-engineering"]
	path = modules/skylar-module-software-engineering
	url = https://github.com/Ppoloju/skylar-module-software-engineering.git
[submodule "modules/skylar-module-research"]
	path = modules/skylar-module-research
	url = https://github.com/Ppoloju/skylar-module-research.git
```

Pinned commits recorded in the central index at registration:

| Module | Path | Remote URL | Pinned commit |
|---|---|---|---|
| E03 | `modules/skylar-module-llm` | `https://github.com/Ppoloju/skylar-module-llm.git` | `2f3b9893e3a50f54103d05362fd3dba799907f53` |
| M12 | `modules/skylar-module-software-engineering` | `https://github.com/Ppoloju/skylar-module-software-engineering.git` | `cdfe22593099c39842c77c672f6d381dbaabdd06` |
| E11 | `modules/skylar-module-research` | `https://github.com/Ppoloju/skylar-module-research.git` | `ce71744d63259d0061ffcbc074610c5979747955` (Stage C tested `c0c5aae`; docs commit after) |

Keep later updates as reviewed pinned-commit changes. Branch or URL changes require explicit approval.
