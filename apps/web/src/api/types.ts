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

export interface Message {
  id: number;
  conversation_id: string;
  role: "user" | "assistant" | "system";
  content: string;
  model: string;
  stopped: boolean;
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
  error?: string;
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
  summary: string;
}
