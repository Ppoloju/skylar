import type { paths } from "./schema";

// The request bodies come from the generated OpenAPI types, so a schema change
// breaks the build instead of the page. Responses are plain `dict`s on the
// server today, so their shapes are written here and checked by the tests.

export type ChatRequest = NonNullable<
  paths["/api/chat"]["post"]["requestBody"]
>["content"]["application/json"];

export type SettingsUpdate = NonNullable<
  paths["/api/settings"]["put"]["requestBody"]
>["content"]["application/json"];

export interface MemoryUsed {
  id: string;
  scope: string;
  text: string;
}

export interface Citation {
  document_id: string;
  document: string;
  page: number | null;
  text: string;
  /** A web source carries its link; a document source has none. */
  url?: string | null;
}

export type ResearchRequest = NonNullable<
  paths["/api/research"]["post"]["requestBody"]
>["content"]["application/json"];

export interface ResearchSource {
  number: number;
  title: string;
  url: string;
  engine: string;
  cited: boolean;
}

export interface ResearchResponse {
  question: string;
  answer: string;
  queries: string[];
  sources: ResearchSource[];
  claims: { text: string; sources: number[]; supported: boolean }[];
  unsupported_claims: string[];
  model: string;
  cached: boolean;
  markdown: string;
  message_id: number;
}

export interface Message {
  id: number;
  conversation_id: string;
  role: "user" | "assistant" | "system";
  content: string;
  model: string;
  stopped: boolean;
  memories_used?: MemoryUsed[];
  citations?: Citation[];
  created_at: string;
}

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ModelChoice {
  id: string;
  provider: string;
  local: boolean;
  selected: boolean;
}

export interface ModelsResponse {
  models: ModelChoice[];
}

export interface SettingsSnapshot {
  model: string;
  provider: string;
  llm_mode: string;
  default: { provider: string; model: string };
}

export type ModuleTokenAction = NonNullable<
  paths["/api/modules/tokens/rotate"]["post"]["requestBody"]
>["content"]["application/json"];

export interface ModuleToken {
  id: string;
  module_id: string;
  label: string;
  status: string;
  fingerprint: string;
  created_at: string;
  revoked_at: string;
}

export interface ModuleTokenList {
  module_tokens: ModuleToken[];
  count: number;
}

export interface ModuleTokenActionResponse {
  module_token: ModuleToken;
}

export interface ModuleTokenAuditResponse {
  events: AuditEvent[];
}

export interface AuditEvent {
  id: string;
  run_id: string;
  tool: string;
  inputs_summary: string;
  state: string;
  decided_by: string;
  created_at: string;
}

export interface Health {
  status: string;
  provider: string;
  model: string;
}

export interface ChatEvent {
  run_id?: string;
  delta?: string;
  done?: boolean;
  stopped?: boolean;
  message_id?: number;
  model?: string;
  memories?: MemoryUsed[];
  citations?: Citation[];
  error?: string;
}

export interface KnowledgeDocument {
  id: string;
  name: string;
  kind: string;
  size: number;
  pages: number;
  chunks: number;
  created_at: string;
}

export interface DocumentList {
  documents: KnowledgeDocument[];
  count: number;
}

export interface MemoryEntry {
  id: string;
  scope: string;
  text: string;
  source: string;
  status: "proposed" | "active" | "archived";
  untrusted: boolean;
  supersedes_id: string | null;
  created_at: string;
  expires_at: string;
  score: number | null;
}

export interface MemoryList {
  memories: MemoryEntry[];
  count: number;
}

export type MemoryCreateRequest = NonNullable<
  paths["/api/memories"]["post"]["requestBody"]
>["content"]["application/json"];

export interface PendingApproval {
  id: string;
  tool: string;
  risk: string;
  summary: string;
  status: string;
  requested_at: string;
  expires_at: string;
  decided_by: string;
}

export interface ApprovalList {
  approvals: PendingApproval[];
}

export type AgentRequest = NonNullable<
  paths["/api/agent"]["post"]["requestBody"]
>["content"]["application/json"];

export interface AgentEvent {
  run_id?: string;
  agent?: AgentTurn;
  stopped?: boolean;
  done?: boolean;
  model?: string;
  error?: string;
}

/** Phase 10.11: one piece of work on the task board. */
export interface AgentTask {
  id: string;
  title: string;
  description: string;
  assigned_agent: string;
  created_by: string;
  parent_task: string | null;
  status: "open" | "checked_out" | "done" | "failed" | "stopped";
  result_summary: string;
  memory_refs: string[];
  checked_out_by_run: string;
  locked_at: string;
  status_version: number;
  created_at: string;
  updated_at: string;
}

export interface TaskList {
  tasks: AgentTask[];
  count: number;
}

/** One agent run as the runs table stores it: what it spent and how it ended. */
export interface AgentRun {
  id: string;
  agent: string;
  task_id: string;
  status: string;
  steps: number;
  turns: number;
  tokens_in: number;
  tokens_out: number;
  total_tokens: number;
  cost_usd: number;
  ttft_ms: number;
  tools: Record<string, number>;
  memory_read: string[];
  memory_written: string[];
  errors: string[];
  started_at: string;
  finished_at: string;
}

export interface RunList {
  runs: AgentRun[];
  count: number;
}

/** The machine's and today's room for runs, as `/api/runs/limits` counts it. */
export interface RunLimits {
  limits: { max_concurrent: number; max_tokens_per_day: number; max_runs_per_day: number };
  used: { day: string; runs: number; tokens: number; running: number };
  full: boolean;
}

/** One agent turn: what the loop did, and where it ended. */
export interface AgentTurn {
  answer: string;
  status: string;
  steps: {
    text: string;
    tool: string;
    ok: boolean | null;
    output: string;
    error: string;
    approval: string;
  }[];
  approval: PendingApproval | null;
}
