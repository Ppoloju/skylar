import { ApiError, headers } from "./client";
import type { AgentEvent, AgentRequest, ChatEvent, ChatRequest } from "./types";

/**
 * Split a server-sent event buffer into complete events and the unfinished tail.
 * The server sends `data: {...}\n\n`; a chunk boundary can land anywhere.
 */
export function takeEvents<T = ChatEvent>(buffer: string): { events: T[]; rest: string } {
  const events: T[] = [];
  const parts = buffer.split("\n\n");
  const rest = parts.pop() ?? "";
  for (const part of parts) {
    for (const line of part.split("\n")) {
      const trimmed = line.trim();
      if (!trimmed.startsWith("data:")) continue;
      try {
        events.push(JSON.parse(trimmed.slice(5).trim()) as T);
      } catch {
        // A malformed event is skipped rather than killing the whole answer.
      }
    }
  }
  return { events, rest };
}

export interface StreamHandlers {
  onEvent: (event: ChatEvent) => void;
}

export interface AgentHandlers {
  onEvent: (event: AgentEvent) => void;
}

export interface ScanStreamEvent {
  type: "started" | "delta" | "done" | "stopped" | "error";
  request_id?: string;
  task_id?: string | null;
  delta?: string;
  output?: Record<string, unknown>;
  reason?: string;
  error?: { code?: string; message?: string; request_id?: string };
}

export interface ScanStreamHandlers {
  onEvent: (event: ScanStreamEvent) => void;
}

export interface LlmStreamEvent {
  type: "started" | "delta" | "done" | "error";
  request_id?: string;
  task_id?: string | null;
  delta?: string;
  output?: {
    text?: string;
    model?: string;
    provider?: string;
    warnings?: string[];
    [key: string]: unknown;
  };
  error?: { code?: string; message?: string; request_id?: string };
}

export interface LlmStreamHandlers {
  onEvent: (event: LlmStreamEvent) => void;
}

/** POST to a streaming route and hand every complete event to `onEvent`. */
async function readStream<T>(
  path: string,
  body: unknown,
  onEvent: (event: T) => void,
  signal?: AbortSignal,
  extraHeaders: Record<string, string> = {},
): Promise<void> {
  const response = await fetch(path, {
    method: "POST",
    headers: headers({ "Content-Type": "application/json", ...extraHeaders }),
    body: JSON.stringify(body),
    signal,
  });
  if (response.status === 401) {
    throw new ApiError(401, "unauthorized", "invalid or missing token");
  }
  if (!response.ok) {
    const retry = Number(response.headers.get("Retry-After") ?? "");
    throw new ApiError(
      response.status,
      "http_error",
      `HTTP ${response.status}`,
      Number.isFinite(retry) ? retry : null,
    );
  }
  if (response.body === null) throw new ApiError(500, "no_body", "the reply had no body");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const split = takeEvents<T>(buffer);
    buffer = split.rest;
    for (const event of split.events) onEvent(event);
  }
  buffer += decoder.decode();
  for (const event of takeEvents<T>(buffer).events) onEvent(event);
}

/**
 * POST the message and read the answer as it streams. Aborting the signal stops
 * reading; the server also notices the closed connection and saves the partial
 * answer, exactly as the Phase 4 contract says.
 */
export async function streamChat(
  body: ChatRequest,
  handlers: StreamHandlers,
  signal?: AbortSignal,
): Promise<void> {
  await readStream<ChatEvent>("/api/chat", body, handlers.onEvent, signal);
}

/**
 * Run one agent turn. The first event carries the `run_id`, so Stop can end a
 * turn that is waiting for an approval instead of leaving it to expire.
 */
export async function streamAgent(
  body: AgentRequest,
  handlers: AgentHandlers,
  signal?: AbortSignal,
): Promise<void> {
  await readStream<AgentEvent>("/api/agent", body, handlers.onEvent, signal);
}

/** Watch one M12 scan. Aborting the signal stops the stream and the scan. */
export async function streamScan(
  body: {
    repo: string;
    label?: string;
    changed_only?: boolean;
    base_commit?: string;
    head_commit?: string;
  },
  handlers: ScanStreamHandlers,
  signal?: AbortSignal,
  idempotencyKey?: string,
): Promise<void> {
  const extra: Record<string, string> = {};
  if (idempotencyKey) extra["Idempotency-Key"] = idempotencyKey;
  await readStream<ScanStreamEvent>("/api/modules/m12/scan/stream", body, handlers.onEvent, signal, extra);
}

/** Stream one reply from the E03 LLM module through central. */
export async function streamLlmComplete(
  body: { prompt: string; model?: string },
  handlers: LlmStreamHandlers,
  signal?: AbortSignal,
): Promise<void> {
  await readStream<LlmStreamEvent>("/api/modules/llm/complete/stream", body, handlers.onEvent, signal);
}
