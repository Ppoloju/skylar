# Module development roadmap (research proposal)

Status: **proposed roadmap and estimates**, not implementation. Do not start Part 4 or create repositories until the user approves the decision register. Estimates assume one student working **2–3 focused hours per day, 5–6 days per week** (about 10–18 hours/week, roughly 5.5 sessions/week). One focus-day = one 2–3 hour session. All numbers are rough estimates, not commitments or ledger entries.

## 1. Architecture validation: why staged extraction

Part 2 proposed 28 module repositories plus central `skylar`. Research findings:

- 28 repositories are **not practical to extract or maintain at once** for one student. Each adds CI, lock file, test, security, licence, release and integration work.
- The 17 specialised modules are a portfolio of small independent projects, not all core runtime dependencies. Many only need standalone verification and optional integration.
- E09 and E10 are cross-cutting and high-risk; extracting them early would break the working platform. Keep central enforcement and vault ownership authoritative.
- E03, E06, E08 and E11 have clean package boundaries and can extract early.
- DevPilot/M12 static analysis is low-coupling and directly useful for tracking all other work.
- The target count stays 28 pending user approval. The roadmap reduces **near-term scope**, not the proposed count.

## 2. Dependency order

```mermaid
flowchart TB
  C[Contract v1 + repo template + CI + registry design]
  C --> M12[M12 DevPilot static]
  C --> E03[E03 LLM]
  C --> E06[E06 Voice]
  C --> E08[E08 Evaluation]
  C --> E11[E11 Research + E09 egress policy]
  C --> M11[M11 LLM benchmarking]
  C --> M02[M02 Agent evaluation]
  C --> M15[M15 Agent security]

  E03 --> E01[E01 Chat]
  E03 --> E04[E04 Memory]
  E03 --> E05[E05 RAG]
  E03 --> E02[E02 Agent orchestration]
  E07[E07 Tools] --> E02
  E09p[E09 audit/policy helpers] --> E07
  E04 --> E05
  E04 --> M03[M03 Adaptive memory]
  E05 --> M03
  E03 --> M01[M01 LLM optimisation]
  E08 --> M01
  M11 --> M01
  E05 --> M04[M04 Multimodal]
  E04 --> M09[M09 XAI]
  M12 --> M13[M13 Cloud DevOps]
  M14[M14 Security compliance base] --> M13
  M15 --> E07

  E09p --> E09[E09 full helper extraction, central enforcement stays]
  E03 --> E10[E10 storage ports, staged]
  E01 --> E10
  E04 --> E10
  E05 --> E10
  E02 --> E10
  E07 --> E10

  M03 --> M04
  M10[M10 RL decision] --> M17[M17 Recommendation RL]
  M09 --> M17
  M14 --> M14S[SentinelMind inside M14, mock-only]
  M08[M08 MLOps] -. optional tracking .-> M05[M05 Federated learning]
  M08 -. optional .-> M06[M06 Industrial anomaly]
  M08 -. optional .-> M10
  M08 -. optional .-> M16[M16 Video intelligence]
  M04 -. optional .-> M16
  E06 -. optional .-> M07[M07 Multilingual NLP]
  E03 -. optional .-> M07
  M03 -. optional .-> M07
```

Solid arrows are required or strongly ordered; dotted arrows are optional integrations. Central registry calls modules; modules never call the registry control plane.

## 3. Priority matrix

Scores: 5 = highest. "Reuse/learning/integration" is early value. "Risk" high score means delay or careful staging. This is a planning aid, not a numeric ranking formula.

| ID | Repository | Dependency order | Extraction difficulty | Hardware feasibility | Risk | Reuse/learning/integration | Wave |
|---|---|---:|---:|---:|---:|---:|---|
| E03 | `skylar-module-llm` | High (5) | Low–Med (2) | Good (4) | Med (3) | High (5) | 1 |
| E06 | `skylar-module-voice` | High (4) | Low (1) | Good (4) | Med (3) | Med (4) | 1 |
| E08 | `skylar-module-evaluation` | High (4) | Low (2) | Good (5) | Med (3) | High (5) | 1 |
| E11 | `skylar-module-research` | High (4) | Low–Med (2) | Good (5) | High (4) | High (5) | 1 |
| M12 | `skylar-module-software-engineering` | High (5) | Med (3) | Good (5) | Med (3) | High (5) | 1 |
| M11 | `skylar-module-llm-benchmarking` | Med (3) | Low–Med (2) | Good (5) | Med (2) | High (4) | 1 |
| M02 | `skylar-module-agent-evaluation` | Med (3) | Med (2) | Good (5) | Med (2) | High (4) | 1 |
| M15 | `skylar-module-agent-security` | Med (3) | Med (2) | Good (5) | Med–High (4) | High (4) | 1 |
| E01 | `skylar-module-chat` | Med (3) | Med (3) | Good (4) | Med–High (4) | High (5) | 2 |
| E02 | `skylar-module-agent-orchestration` | Med (3) | High (4) | Good (4) | High (4) | High (5) | 2 |
| E04 | `skylar-module-memory` | Med (3) | Med (3) | Good (5) | Med–High (4) | High (5) | 2 |
| E05 | `skylar-module-rag` | Med (3) | High (4) | Moderate (3) | High (4) | High (5) | 2 |
| E07 | `skylar-module-tools` | Med (3) | High (4) | Good (4) | Very high (5) | High (5) | 2 |
| M01 | `skylar-module-llm-optimisation` | Med (3) | Med–High (3) | Moderate (3) | Med (3) | High (4) | 3 |
| M03 | `skylar-module-adaptive-memory` | Low–Med (2) | High (4) | Moderate (3) | High (4) | High (4) | 3 |
| M09 | `skylar-module-explainable-ai` | Med (3) | Med (2) | Good (4) | Med (2) | Med–High (4) | 3 |
| E09 | `skylar-module-security` | Low (2) | Very high (5) | Good (5) | High (5) | High (4) | 3 (helpers only) |
| E10 | `skylar-module-data` | Low (2) | Very high (5) | Good (5) | Very high (5) | Med–High (4) | 3 (ports only) |
| M13 | `skylar-module-cloud-devops` | Med (3) | Med–High (3) | Good (5) | Med–High (4) | Med–High (4) | 3 |
| M14 | `skylar-module-security-compliance` | Med (3) | Med–High (3) | Good base / heavy SentinelMind (3) | High (4) | High (4) | 3 base; SentinelMind later |
| M04 | `skylar-module-multimodal` | Low–Med (2) | High (4) | Moderate (3) | Med–High (3) | Med (3) | 4 |
| M05 | `skylar-module-federated-learning` | Low (1) | High (4) | Toy only / cloud (2) | High (4) | Med (3) | 4 |
| M06 | `skylar-module-industrial-anomaly` | Low (1) | High (4) | Moderate (3) | Med–High (3) | Med (3) | 4 |
| M07 | `skylar-module-multilingual-nlp` | Low (2) | High (4) | Moderate (3) | High (4) | Med (3) | 4 |
| M08 | `skylar-module-mlops` | Low–Med (2) | Med–High (4) | Good tracking/cloud training (3) | Med–High (3) | Med (3) | 4 |
| M10 | `skylar-module-rl-decision` | Low (1) | High (4) | Toy easy (4) | High (4) | Med (3) | 4 |
| M16 | `skylar-module-video-intelligence` | Low (1) | High (5) | Poor local real-time (2) | High (4) | Med (3) | 4 |
| M17 | `skylar-module-recommendation-rl` | Low (2) | High (4) | Moderate (3) | High (4) | Med (3) | 4 |

## 4. Staged extraction and development waves

### Wave 0 — Foundation (planning/setup once approved; 2–3 weeks)

- Approve decision register (E11, count, DevPilot/M12, SentinelMind/M14, contract, stack, extraction order, MCP).
- Freeze common contract v1 schema and contract-test fixtures.
- Create repository template, CI template, `.env.example`, `.gitignore`, security/licence docs.
- Define central registry config schema and module token scopes.
- Define Stage C verification report template.
- ~~Fix the baseline lint/format failure in untracked backend scripts~~ — resolved 17 Dec 2026: the scripts are tracked, lint-clean and `tasks.py check` passes (Q1).

**Gate:** user approval recorded; contract fixture tests pass in the central repo; no repository creation before approval.

### Wave 1 — Low-coupling foundation and DevPilot (about 14–22 weeks)

Order suggestion (solo, one at a time):

1. M12 DevPilot MVP (static, read-only, offline sample repo) — also becomes the tracking tool for later work.
2. E03 LLM (existing package boundary; unblocks many consumers).
3. E11 Research (approval required; egress policy).
4. E08 Evaluation (fix lint/format; fake mode).
5. E06 Voice (fake engines; model/licence docs).
6. M11 LLM benchmarking (fake + optional E03).
7. M02 Agent evaluation (synthetic trace replay).
8. M15 Agent security (mock-only suite).

**Gate:** each repository passes its own clean-clone Stage C checklist and contract tests; central adapters tested for at least E03 and one other; no source removed from central yet.

### Wave 2 — Data and agent core (about 11–17 weeks)

1. E04 Memory (split from documents; scope/review/hybrid recall).
2. E05 RAG (document/citation ownership; parser limits).
3. E01 Chat (after E03; stream/stop parity).
4. E07 Tools (approval/audit ports; path/command safety).
5. E02 Agent orchestration (after E03/E07; fake runtime; idempotent checkpoint).

**Gate:** data migration/parity tests pass; central app still runs SQLite; old routes remain behind flags until adapters verify; security tests for E07 pass.

### Wave 3 — Specialised on core and cross-cutting helpers (about 17–26 weeks)

1. M01 LLM optimisation (uses E03/E08/M11).
2. M09 Explainable AI.
3. M03 Adaptive memory (after E04/E05; SQLite graph first).
4. E09 non-enforcement helpers only (central gateway enforcement stays).
5. E10 storage ports/adapters only (central vault stays).
6. M13 Cloud/DevOps static analysis.
7. M14 Security compliance base (mock-only SentinelMind guard).
8. SentinelMind S1–S6 research subproject inside M14 later/on demand (separate 40–70 focus-days; not required for M14 base).

**Gate:** E09/E10 central regression/security tests pass; no central control weakened; M03 shows measured retrieval gain on target queries; M14 base safe scan demo passes; SentinelMind starts only on demand and uses public/synthetic data.

### Wave 4 — Domain and heavy research modules (about 18–28 weeks)

Order suggestion: M09/M10/M08 dependencies first as needed, then:

- M04 Multimodal (after E05/M03 optional)
- M06 Industrial anomaly
- M07 Multilingual NLP
- M08 MLOps
- M10 RL decision
- M17 Recommendation RL (after M10/M09 optional)
- M05 Federated learning
- M16 Video intelligence (last; heavy/GPU constraints)

These modules can be standalone research prototypes; not all need central SKYLAR UI integration. Integrate only those with a clear user workflow.

**Gate:** each standalone CPU demo and contract test passes; all heavy modes on demand; no GPU requirement in CI; licence assessments recorded.

## 5. Time estimates

### Per-wave effort (rough, focus-days / weeks at 5–6 sessions/week)

| Wave | Scope | Focus-days (rough) | Calendar weeks (rough) |
|---|---|---:|---:|
| 0 | Contract, template, CI, registry design | 10–15 | 2–3 |
| 1 | 8 low-coupling modules incl. DevPilot MVP | 73–114 | 14–22 |
| 2 | 5 data/agent core modules | 62–91 | 11–17 |
| 3 | 7 specialised/cross-cutting items + M14 base | 94–145 | 17–26 |
| 4 | 8 domain/heavy modules | 100–152 | 18–28 |
| — | **All 28 modules, summed sequential** | **339–517** | **62–96** |
| — | Central integration adapters, UI, registry/scheduler, verification | +50–90 | +9–16 (partly overlaps) |
| — | SentinelMind S1–S6 if done sequentially | +40–70 | +8–13 |

**Honest overall estimate:** about **16–26 months** for all 28 modules plus central integration at 5–6 sessions/week, and SentinelMind can add roughly 2–3 months if sequential. A useful first milestone (Wave 0 + Wave 1, with central adapter for E03 and DevPilot running) is roughly **4–6 months**. These are estimates with wide error bars; research, debugging, Windows issues, free-tier limits and rework can increase them.

### If time is limited

Prioritise in this order:
1. M12 DevPilot MVP + contract/template (tracking and quality foundation).
2. E03 + E11 + E08 (+ E06 if time) standalone and central adapters.
3. E04/E05/E07/E02 core extraction only with tests and feature flags.
4. Specialised modules as standalone research demos; integrate only when a real workflow needs them.

Do not attempt all 28 repositories in one semester.

## 6. Acceptance gates for every wave

- No module marked done in `idea/part-06-implementation-plan.md` until its own verification passes. Part 3 changes no boxes.
- Each module has a clean-clone standalone run, own lock file, own tests, CPU demo, contract tests and security/licence checks.
- Central existing functionality passes regression tests after every adapter switch.
- Rollback pin/feature flag exists for each integrated module.
- No repository is created or source moved without explicit approval.
