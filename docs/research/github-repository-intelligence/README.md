# Open-source repository intelligence

Access date: **2026-12-16**. This folder records what SKYLAR can learn from the reference repositories in the Part 3 brief. Facts come from official GitHub repository pages, GitHub API metadata, official project documentation and selected papers. No repository was cloned, built or copied.

## Verification rules

- Use the exact official URL where it was verified.
- Mark an ambiguous project name as **needs identification** instead of inventing a URL.
- Treat stars, commit counts and last-push dates as **activity signals**, not measures of quality, security or maturity.
- Check the repository licence and any separate directory licences before reuse. "Open source" on the README is not proof.
- Do not assume a feature is present from the repository description alone. This review checked architecture pages, directories and documentation where available.
- A "study" verdict means read and re-implement ideas in SKYLAR code. It does not permit copying code.

## Ambiguous names and identity resolution

| Name in brief | Verified best match | Confidence | Note |
|---|---|---|---|
| Paperclip | `paperclipai/paperclip` — https://github.com/paperclipai/paperclip | High | Already used as a Phase 2 reference in SKYLAR notes. |
| OpenJarvis | `open-jarvis/OpenJarvis` — https://github.com/open-jarvis/OpenJarvis | High | Already used as a Phase 2 reference. |
| Future AGI | `future-agi/future-agi` — https://github.com/future-agi/future-agi | High | Evaluation/observability platform; enterprise directories have separate terms. |
| Zphisher | `htr-tech/zphisher` — https://github.com/htr-tech/zphisher | High | Offensive phishing toolkit. Reject code; use defensive awareness lessons only. |
| FalkorDB | `FalkorDB/FalkorDB` — https://github.com/FalkorDB/FalkorDB | High | Graph database module for Valkey/Redis. |
| Corsair | `corsairdev/corsair` — https://github.com/corsairdev/corsair | **Medium** | "Corsair" is not unique. This is the AI-agent integration-layer match. Alternatives include `grcorsair/corsair` (compliance) and hardware products. Confirm before use. |
| OLMES | `allenai/olmes` — https://github.com/allenai/olmes | High | Ai2 evaluation system built around lm-evaluation-harness. |
| Hindsight | `vectorize-io/hindsight` — https://github.com/vectorize-io/hindsight | High | Repository/org also appears as `hindsightai/hindsight`; use the redirecting official URL and verify the canonical owner. |
| Freefall | `walidboulanouar/freefall` — https://github.com/walidboulanouar/freefall | High (URL supplied) | Very new project; treat as a pattern source, not stable infrastructure. |

## Reference priorities

### Priority 1 — adapt ideas or use carefully

| Repository | Why it matters | SKYLAR module |
|---|---|---|
| `paperclipai/paperclip` | Task checkout, budgets, approvals, run heartbeat and governance patterns | E02 |
| `open-jarvis/OpenJarvis` | Local-first agent primitives, hardware-aware model choice and trace-based evaluation | E02, E03, E08 |
| `Graphify-Labs/graphify` | Deterministic AST-first graph with explicit extracted/inferred edge provenance | M12 (DevPilot), M03 |
| `dertin/code-system-graph` | Cross-repository linking with ambiguous/unknown links kept visible | M12 (DevPilot) |
| `walidboulanouar/freefall` | Safety gate and graduated autonomy with pause/stop controls | E02, E07 (design only) |
| `EleutherAI/lm-evaluation-harness` | Reproducible model evaluation protocol and version pinning | M11, E08 |
| `pytest-dev/pytest` | Existing test evidence substrate | E08, M12, M15 |
| `aquasecurity/trivy` | Single-binary SCA, container, IaC, secret and SBOM scan | M14, M13 |
| `gitleaks/gitleaks` | Secret scan already used by SKYLAR | E09, M14, M12 |
| `semgrep/semgrep` | Lightweight custom static rules for code security and DevPilot | M14, M12, E09 |
| `getzep/graphiti` | Bi-temporal graph with validity intervals and provenance (pattern) | M03 |
| `vectorize-io/hindsight` | Memory banks, retain/recall/reflect and write-time enrichment (pattern) | E04, M03 |
| `Arize-ai/phoenix` | Single-container, SQLite-backed trace UI (optional, licence review needed) | M02 |

### Priority 2 — study only

`repowise-dev/repowise` (AGPL-3.0), `unhield/limoxel` (small, early), `glato/emerge` (lower recent activity), `chain-ai/langgraph` (durable state/checkpoint pattern), `crewAIInc/crewAI` (deterministic Flows inside autonomy), `openai/openai-agents-python` (handoffs, agents-as-tools, guardrails), `strands-agents/sdk-python` (now redirected to `harness-sdk`), `HKUDS/LightRAG` (graph pattern only), `topoteretes/cognee`, `deepset-ai/haystack`, `mem0ai/mem0`, `FalkorDB/FalkorDB` (optional adapter only, licence review), `comet-ml/opik` (evaluator design, not full deployment), `langfuse/langfuse` (trace data model, not laptop self-host), `future-agi/future-agi`, `allenai/olmes`, `corsairdev/corsair`, `OSSF/scorecard`, `dependency-check/DependencyCheck`, `renovatebot/renovate`, `SonarSource/sonarqube`, `github/codeql`, `juice-shop/juice-shop` (isolated lab target), `OWASP/ASVS`.

### Reject as a dependency or code source

| Repository | Reason |
|---|---|
| `htr-tech/zphisher` | Offensive phishing toolkit; GPL-3.0; conflicts with SKYLAR defensive rules. Defensive awareness lessons only. |
| `microsoft/autogen` | Archived and no longer maintained at the access date; licence metadata needs legal review. Read migration guidance only. |
| `AgentOps-AI/agentops` | SDK release stalled; self-host app uses a non-OSI Elastic Licence and needs external Supabase/ClickHouse. |
| `Helicone/helicone` | Ownership changed during 2026 and no tagged release for over a year at access date; multi-service stack is too heavy. |
| `ComposioHQ/composio` | Hosted service dependency; self-host/BYOC is enterprise-only. Wrap behind an adapter if ever needed. |

## Licence cautions

- **AGPL-3.0**: `repowise-dev/repowise`, `renovatebot/renovate`. Network-use source-disclosure duties may affect distribution. Study or use as a separately invoked optional tool after review; do not copy into SKYLAR source.
- **SSPLv1 or AGPLv3**: `FalkorDB/FalkorDB`. Do not make it a default dependency without licence approval.
- **Elastic License 2.0 / source-available**: Phoenix platform and AgentOps app. Free self-use may be allowed, but re-hosting or offering as a service has restrictions.
- **Split licence**: Future AGI has Apache-2.0 core plus enterprise directories; Langfuse is MIT outside `ee/` and enterprise inside; Graphify ships both Apache-2.0 and MIT files. Read the exact files and NOTICE before copying.
- **SonarQube**: repository is LGPL-3.0, but bundled analyzers use a commercial licence; Community Build is limited.
- **CodeQL**: queries are MIT, but the CLI/engine has separate terms; private code analysis needs GitHub Code Security.
- **Juice Shop**: intentionally vulnerable. Use only in an isolated lab, never as a dependency or production service.
- **OWASP ASVS/AISVS and risk lists**: CC BY-SA 4.0. Attribution and share-alike apply to adapted text.

## Main limitations

- Activity and release data were captured on one day. Major projects release often.
- No independent code audit or build was performed.
- Some hardware figures are vendor documentation, not measured on the SKYLAR laptop.
- A small or new repository can contain useful ideas, but it cannot be treated as stable infrastructure without testing and maintenance evidence.
- "No public specification of SKYLAR" limitation from the research assistant does not apply here: Part 2 architecture documents were used to map findings to E01–E11 and M01–M17.
