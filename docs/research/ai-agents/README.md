# AI agent architecture and orchestration (Branch D)

Access date: **2026-12-16**. Status: research complete. This document validates E02 `skylar-module-agent-orchestration` and its boundary with the central module registry. It does not change code.

## 1. Ownership boundary (must stay explicit)

SKYLAR has **two different orchestrators**. Do not merge them.

| Concern | E02 agent orchestration | Central SKYLAR registry/scheduler |
|---|---|---|
| Unit of work | Agent run, task, turn, handoff, delegation | Module capability call and process lifecycle |
| Control flow | Agent loop, planning, task decomposition, sub-agent lifecycle | Which module handles a request, request routing, timeout and retry policy |
| Scheduling | Step/token/time budgets, agent task board, checkout locks | Module on-demand start/stop, heavy-workload slot, queue limits, circuit breaker |
| Permissions | Requests tool calls through E07 gate; cannot self-approve | Authenticates user, checks capability policy, issues scoped module token |
| State | Agent run state, checkpoints, conversation/task state | Module registry, health state, async task mapping, audit metadata |
| Model use | Requests a model tier/policy from E03 | Does not choose model internals |
| Observability | Emits agent/tool spans and run metrics | Emits module invocation/health/audit events |
| Failure handling | Step retry, loop caps, failure classification, escalation | Module unavailable/timeout/busy/circuit-breaker handling |

E02 is called by the platform. E02 never controls module processes. A module never calls the registry control plane.

```mermaid
flowchart LR
  UI[Central UI] --> GW[Central gateway: auth, policy, audit]
  GW --> REG[Central registry & scheduler]
  REG --> E02[E02 Agent orchestration]
  REG --> E03[E03 LLM]
  REG --> E04[E04 Memory]
  REG --> E05[E05 RAG]
  REG --> E07[E07 Tools]
  E02 -->|agent calls capability| REG
  E02 -->|tool request| E07
  E07 -->|approval/audit| GW
  REG --> E09[E09 Security helpers]
  REG --> E10[E10 Data adapters]
```

The diagram shows the logical rule: E02 requests capabilities through the platform contract. Direct E02→E07 calls are allowed only as an explicitly registered route; E07's permission and approval enforcement is never bypassed.

## 2. Research findings

### Single agent first; multi-agent only for a reason

Recent practice and vendor research show that multi-agent systems often buy performance by spending far more tokens. Anthropic reported a large gain on a breadth-first research evaluation, but token usage alone explained most of the performance variance, and multi-agent runs cost several times more than a single agent. Later guidance recommends multi-agent only for context isolation, parallelism or specialisation. Azure and Anthropic design guidance both recommend simpler workflows and a single agent with good tools before autonomous multi-agent designs.

**Implication for SKYLAR:** keep the single-agent loop as the default. Multi-agent delegation stays bounded by E02's existing delegation depth, task board and budgets. Do not build a multi-agent platform first.

Sources:
- Anthropic, multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Anthropic, when to use multi-agent systems: https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them
- Anthropic, building effective agents: https://www.anthropic.com/engineering/building-effective-agents
- Azure AI agent design patterns: https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns

### Deterministic spine with bounded autonomy

CrewAI separates role-based autonomous **Crews** from deterministic **Flows** with typed state and resumable state. LangGraph separates the execution core from checkpointer/store packages. The common pattern is a deterministic orchestration spine with autonomy allowed only inside a step. SKYLAR's existing coordinator (rule-first, model-second) already fits this pattern.

**Implication:** keep rule-first routing in E02. Add explicit checkpoints and resumable state only where the task survives a crash.

### Checkpoints and recovery are at-least-once

LangGraph supports checkpoint modes from fast exit to synchronous persistence. Time-travel replay can re-execute nodes and re-fire model/API calls. Retries are at-least-once, not exactly-once. OpenAI Agents SDK sessions and other durable runtimes have the same warning: completed side effects must be protected by idempotency.

**Implication for E02:**
- Define a `RunStore`/checkpoint interface with an in-memory/SQLite implementation for standalone tests. PostgreSQL support comes later through an adapter.
- Persist before/after side-effecting tool calls.
- Use an idempotency key for tool calls and external actions. On replay, reuse the recorded result instead of repeating the side effect.
- An approval interrupt must resume only after the approval record is checked again.
- A checkpoint timeout or process crash must leave a clear `failed` or `interrupted` run state, never a stuck "running" task.

Sources:
- LangGraph checkpointers: https://docs.langchain.com/oss/python/langgraph/checkpointers
- LangGraph time travel: https://docs.langchain.com/oss/python/langgraph/use-time-travel
- LangGraph fault tolerance: https://docs.langchain.com/oss/python/langgraph/fault-tolerance
- LangGraph interrupts: https://docs.langchain.com/oss/python/langgraph/interrupts

### Handoffs versus agents-as-tools

OpenAI Agents SDK defines two different patterns:
- **Agents-as-tools:** a manager agent keeps control and owns the final answer.
- **Handoffs:** a triage agent transfers the conversation; the specialist becomes active and answers directly.

For SKYLAR, agents-as-tools is the safer default because E02 keeps control, shared guardrails and budget enforcement. Handoffs can be added only for a specific workflow where transfer is needed.

Source: https://openai.github.io/openai-agents-python/multi_agent

### Approvals and tool permissions must sit outside the model

MCP and OWASP guidance agree that tool use is model-controlled and needs host/user control. A `user_confirmed` flag inside the model's context is not sufficient. Approval must be checked and consumed atomically by the execution layer for this actor, this exact call, this argument set, still valid and unused. Unknown tools fail closed. Tool annotations are untrusted.

**Implication:** E02 may propose a tool call, but E07 must own approval and enforcement. The existing SKYLAR rules stay: risk levels, single-use approval bound to arguments, expiry, workspace confinement, command allow-list and audit.

Sources:
- MCP tools: https://modelcontextprotocol.io/docs/concepts/tools
- MCP security best practices: https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices
- OWASP AI Agent Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html
- OWASP MCP Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html

### Observability schema

OpenTelemetry GenAI semantic conventions define spans and token metrics for agent runs, model calls and tool calls. Useful rules:
- Use spans such as agent invoke, model inference and tool execution.
- Token usage counters: input/output, with cached tokens tracked separately as subsets.
- Do not treat per-operation token histograms as additive cost totals.
- Record the formula used for TTFT, TPOT and latency because tool names differ.

**Implication:** E02 and M02 should share a trace schema based on OTel-compatible spans. E02 owns agent-level trace emission; M02 analyses stored traces; the central registry emits module-call spans with the same trace ID. M02 does not re-implement agent orchestration.

Sources:
- OTel GenAI spans: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md
- OTel GenAI token metrics: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-token-metrics.md
- OTel GenAI agent spans: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md

### Failure handling

A 2025 benchmark of autonomous agents reported task-completion rates around 50%, with planning, execution and response-generation failures. Automated failure attribution was weak: the best method identified the responsible agent about half the time and the decisive step only about 14% of the time. Do not build the incident process on LLM-generated root cause.

**Implication:** record deterministic run logs (step, tool, argument hash, result status, retry count, token usage, error code). Use failure categories from the run record. M02 may summarise failures, but evidence comes from logs.

Sources:
- Exploring autonomous agents: https://arxiv.org/html/2508.13143v1
- Who & When (failure attribution): https://proceedings.mlr.press/v267/zhang25cq.html

### Framework decision

| Framework | Snapshot finding | SKYLAR decision |
|---|---|---|
| Microsoft AutoGen | Archived; no bug/security fixes; licence metadata mismatch | **Reject dependency** |
| CrewAI | Fast releases; Crews + deterministic Flows | **Study pattern**, do not adopt now |
| LangGraph | Durable checkpoint/store separation; interrupts; replay re-executes | **Study/adapt pattern**, small own implementation |
| Strands Agents | Repo renamed/expanded to `harness-sdk`; OTel/MCP support | **Study** |
| OpenAI Agents SDK | Handoffs, agents-as-tools, guardrails, sessions, tracing on by default | **Study patterns**; disable default tracing if ever used |
| Paperclip | Task checkout, heartbeat, budgets, governance; large young codebase | **Adapt patterns**, do not vendor |
| Composio | Hosted integration layer; self-host enterprise-only | **Adapter boundary only if needed** |

SKYLAR already has its own Python loop and coordinator. Replacing it with a large framework would add dependencies and change behaviour. Borrow patterns and test them inside E02.

## 3. Capabilities that belong in E02 versus other modules

| Capability | Owner | Notes |
|---|---|---|
| Agent registry, definitions, skills | E02 | Existing `AGENTS.md`/`SKILL.md` and registry |
| Agent loop, turn limits, tool selection | E02 | Single-agent default |
| Task board, checkout lock, delegation depth | E02 | Existing coordinator rules |
| Coordinator routing | E02 | Rule-first, model-second |
| Run/task/checkpoint records | E02 | SQLite standalone; adapter later |
| Planning/decomposition | E02 | Bounded, optional; not a new planner service |
| Tool permission gate and approvals | E07 | E02 must call it, never bypass |
| Audit sink and platform policy | E09 + central gateway | E02 sends audit events |
| Model provider/runtime routing | E03 | E02 requests a model policy/tier |
| Memory and document retrieval | E04/E05 | E02 reads through contracts |
| Agent trace analysis, reliability metrics | M02 | Consumes E02/E08 output |
| Public model/prompt benchmarks | M11 | Not an agent runtime feature |
| Module process scheduling and heavy-workload slots | Central registry | E02 does not start/stop modules |
| Platform auth and user master token | Central gateway | Never passed to E02 or any module |

## 4. Recommended E02 changes (future, not Part 3)

1. Add explicit store ports and contract tests for runs/tasks/checkpoints.
2. Make side-effecting calls idempotent using a stored key and result.
3. Add approval revalidation on resume.
4. Emit compatible trace IDs and run metrics.
5. Keep rule-first routing and hard step/token/time budgets.
6. Keep a "single agent unless proven otherwise" default.
7. Expose agent orchestration through the common HTTP contract after extraction.
8. Do not add a large agent framework without a measured need.

## 5. MCP position

MCP stays **optional**. It is useful when a module or tool server benefits from standard discovery, but it does not replace the SKYLAR module contract. If any module supports MCP later:
- it is off by default;
- tools require explicit host consent;
- inputs are validated and outputs sanitised;
- no token passthrough;
- the same E07 permission gate and audit rules apply;
- no module gains broad network or filesystem access through MCP.

## 6. Acceptance criteria for E02 research-to-implementation

- Standalone E02 runs with fake model and fake tools; SQLite/in-memory stores.
- Agent loop, registry validation, coordinator routing, task locks and delegation depth tests pass.
- Budget stops and cancellation tests pass.
- Tool calls cannot execute without E07 gate; unknown tools fail closed.
- Approval denial/expiry/replay/argument mismatch tests pass.
- Checkpoint resume does not repeat an already completed side effect.
- Trace schema includes step, model/tool, tokens, latency, error and IDs.
- No module process lifecycle code exists inside E02.
- No central vault, database or master token access exists.

## 7. Limitations

- Agent research results are often vendor-reported or small benchmarks; do not treat them as universal.
- Framework activity changes quickly; re-check before any dependency decision.
- Multi-agent benefits on breadth-first research tasks do not automatically apply to a personal assistant.
- No agent framework was installed or benchmarked for this report.
