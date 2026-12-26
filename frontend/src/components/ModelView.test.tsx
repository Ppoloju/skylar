import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ModelView } from "./ModelView";

let originalFetch: typeof fetch | null = null;

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function sse(events: unknown[]): Response {
  const body = events.map((event) => `data: ${JSON.stringify(event)}\n\n`).join("");
  return new Response(body, {
    status: 200,
    headers: { "Content-Type": "text/event-stream" },
  });
}

afterEach(() => {
  if (originalFetch) globalThis.fetch = originalFetch;
  originalFetch = null;
});

describe("ModelView", () => {
  it("streams a reply and shows provider, model and warnings", async () => {
    originalFetch = globalThis.fetch;
    const calls: Array<{ url: string; body: Record<string, unknown> | null }> = [];
    globalThis.fetch = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      const body = init?.body ? (JSON.parse(String(init.body)) as Record<string, unknown>) : null;
      calls.push({ url, body });
      if (url === "/api/modules/llm/health") {
        return json({
          enabled: true,
          health: { status: "ok", version: "0.1.0" },
          compatible: true,
          capabilities: ["llm.complete", "llm.catalog"],
        });
      }
      if (url === "/api/modules/llm/complete/stream") {
        return sse([
          { type: "started", request_id: "req-1", task_id: "tsk-1" },
          { type: "delta", task_id: "tsk-1", delta: "Hel" },
          { type: "delta", task_id: "tsk-1", delta: "lo" },
          {
            type: "done",
            task_id: "tsk-1",
            output: {
              text: "Hello",
              provider: "fake",
              model: "fake-1",
              warnings: ["reply looks like it repeats the system prompt"],
            },
          },
        ]);
      }
      return json({ error: { code: "not_found", message: "not found" } }, 404);
    }) as typeof fetch;

    render(<ModelView />);
    expect(await screen.findByText("Module: ok")).toBeInTheDocument();
    fireEvent.change(screen.getByPlaceholderText("prompt"), { target: { value: "Hi there" } });
    fireEvent.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByText("Hello")).toBeInTheDocument();
    expect(await screen.findByText("Provider: fake Model: fake-1")).toBeInTheDocument();
    expect(
      screen.getByText("reply looks like it repeats the system prompt"),
    ).toBeInTheDocument();
    const streamCall = calls.find((call) => call.url === "/api/modules/llm/complete/stream");
    expect(streamCall?.body).toEqual({ prompt: "Hi there" });
  });

  it("stops the stream with Stop", async () => {
    originalFetch = globalThis.fetch;
    let aborted = false;
    globalThis.fetch = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url === "/api/modules/llm/health") {
        return json({ enabled: true, compatible: true, capabilities: ["llm.complete"] });
      }
      if (url === "/api/modules/llm/complete/stream") {
        let controller: ReadableStreamDefaultController<Uint8Array> | null = null;
        const stream = new ReadableStream<Uint8Array>({
          start(streamController) {
            controller = streamController;
            streamController.enqueue(
              new TextEncoder().encode('data: {"type":"started","task_id":"tsk-1"}\n\n'),
            );
          },
        });
        init?.signal?.addEventListener("abort", () => {
          aborted = true;
          controller?.error(new DOMException("The operation was aborted.", "AbortError"));
        });
        return new Response(stream, {
          status: 200,
          headers: { "Content-Type": "text/event-stream" },
        });
      }
      return json({ error: { code: "not_found", message: "not found" } }, 404);
    }) as typeof fetch;

    render(<ModelView />);
    expect(await screen.findByText("Module: ok")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Send" }));
    fireEvent.click(await screen.findByRole("button", { name: "Stop" }));

    expect(await screen.findByText("Stopped")).toBeInTheDocument();
    expect(aborted).toBe(true);
  });
});
