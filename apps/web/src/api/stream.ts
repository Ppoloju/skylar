import { ApiError, headers } from "./client";
import type { ChatEvent, ChatRequest } from "./types";

/**
 * Split a server-sent event buffer into complete events and the unfinished tail.
 * The server sends `data: {...}\n\n`; a chunk boundary can land anywhere.
 */
export function takeEvents(buffer: string): { events: ChatEvent[]; rest: string } {
  const events: ChatEvent[] = [];
  const parts = buffer.split("\n\n");
  const rest = parts.pop() ?? "";
  for (const part of parts) {
    for (const line of part.split("\n")) {
      const trimmed = line.trim();
      if (!trimmed.startsWith("data:")) continue;
      try {
        events.push(JSON.parse(trimmed.slice(5).trim()) as ChatEvent);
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
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: headers({ "Content-Type": "application/json" }),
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
    const split = takeEvents(buffer);
    buffer = split.rest;
    for (const event of split.events) handlers.onEvent(event);
  }
  buffer += decoder.decode();
  for (const event of takeEvents(buffer).events) handlers.onEvent(event);
}
