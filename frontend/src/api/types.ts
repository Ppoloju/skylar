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
