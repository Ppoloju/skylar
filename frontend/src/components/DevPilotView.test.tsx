import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { DevPilotView } from "./DevPilotView";

const runs = [
  {
    run_id: "run-aaa",
    repo: "app",
    label: null,
    finding_count: 2,
    created_at: "2026-12-21T10:00:00Z",
  },
  {
    run_id: "run-bbb",
    repo: "app",
    label: null,
    finding_count: 1,
    created_at: "2026-12-21T09:00:00Z",
  },
];

interface Call {
  url: string;
  method: string;
  body: Record<string, unknown> | null;
}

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

function install(): Call[] {
  originalFetch = globalThis.fetch;
  const calls: Call[] = [];
  globalThis.fetch = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    const method = init?.method ?? "GET";
    const body = init?.body ? (JSON.parse(String(init.body)) as Record<string, unknown>) : null;
    calls.push({ url, method, body });
    if (url === "/api/modules/m12/health") {
      return json({
        enabled: true,
        health: { status: "ok", version: "0.1.0" },
        compatible: true,
        capabilities: ["repo.scan", "repo.report", "repo.compare"],
      });
    }
    if (url === "/api/modules/m12/runs") return json({ runs });
    if (url === "/api/modules/m12/scan/stream") {
      return sse([
        { type: "started", request_id: "req-1", task_id: "tsk-1" },
        { type: "delta", task_id: "tsk-1", delta: "walking repository" },
        {
          type: "done",
          task_id: "tsk-1",
          output: { run_id: "run-new", repo: body?.repo ?? "sample", finding_count: 3 },
        },
      ]);
    }
    if (url === "/api/modules/m12/report") {
      return json({
        run_id: body?.run_id,
        format: body?.format,
        report:
          body?.format === "markdown"
            ? "# Saved report"
            : body?.format === "sarif"
              ? { version: "2.1.0" }
              : {
                  ok: true,
                  baseline: {
                    suppressed_count: 1,
                    suppressed_findings: [
                      {
                        finding_id: "fnd-1",
                        rule_id: "security.secret_redacted",
                        severity: "medium",
                        file_path: "leak.py",
                        line: 1,
                      },
                    ],
                  },
                },
      });
    }
    if (url === "/api/modules/m12/compare") {
      return json({
        base_run_id: body?.base_run_id,
        head_run_id: body?.head_run_id,
        counts: { new: 1, resolved: 0, persistent: 2 },
        new_by_rule: { "security.dynamic_exec": 1 },
        resolved_by_rule: {},
      });
    }
    return json({ error: { code: "not_found", message: "not found" } }, 404);
  }) as typeof fetch;
  return calls;
}

afterEach(() => {
  if (originalFetch) globalThis.fetch = originalFetch;
  originalFetch = null;
});

describe("DevPilotView", () => {
  it("scans with the changed-only checkbox", async () => {
    const calls = install();
    render(<DevPilotView />);

    expect(await screen.findByText(/app - 2 finding/)).toBeInTheDocument();
    fireEvent.change(screen.getByPlaceholderText("repo"), { target: { value: "other" } });
    fireEvent.change(screen.getByPlaceholderText("label"), { target: { value: "mine" } });
    fireEvent.click(screen.getByLabelText("changed only"));
    fireEvent.click(screen.getByRole("button", { name: "Scan" }));

    expect(await screen.findByText(/"finding_count": 3/)).toBeInTheDocument();
    const scanCall = calls.find((call) => call.url === "/api/modules/m12/scan/stream");
    expect(scanCall?.body).toEqual({
      repo: "other",
      label: "mine",
      changed_only: true,
    });
  });

  it("opens a saved report in Markdown", async () => {
    const calls = install();
    render(<DevPilotView />);

    expect(await screen.findByText(/app - 2 finding/)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("report format"), { target: { value: "markdown" } });
    fireEvent.click(screen.getByRole("button", { name: "Open report" }));

    expect(await screen.findByText("Saved report")).toBeInTheDocument();
    const reportCall = calls.find((call) => call.url === "/api/modules/m12/report");
    expect(reportCall?.body).toMatchObject({ run_id: "run-aaa", format: "markdown" });
  });

  it("stops a running scan stream with Stop", async () => {
    const calls: Call[] = [];
    originalFetch = globalThis.fetch;
    let aborted = false;
    globalThis.fetch = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      const method = init?.method ?? "GET";
      calls.push({ url, method, body: null });
      if (url === "/api/modules/m12/health") {
        return json({ enabled: true, compatible: true, capabilities: ["repo.scan"] });
      }
      if (url === "/api/modules/m12/runs") return json({ runs });
      if (url === "/api/modules/m12/scan/stream") {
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
    render(<DevPilotView />);

    expect(await screen.findByText(/app - 2 finding/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Scan" }));
    fireEvent.click(await screen.findByRole("button", { name: "Stop" }));

    expect(await screen.findByText("Scan cancelled")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Stop" })).not.toBeInTheDocument();
    expect(aborted).toBe(true);
  });

  it("hides report and compare controls the module does not offer", async () => {
    install();
    globalThis.fetch = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url === "/api/modules/m12/health") {
        return json({
          enabled: true,
          health: { status: "ok", version: "0.1.0" },
          compatible: true,
          capabilities: ["repo.scan"],
        });
      }
      if (url === "/api/modules/m12/runs") return json({ runs });
      return json({ error: { code: "not_found", message: "not found" } }, 404);
    }) as typeof fetch;
    render(<DevPilotView />);

    expect(await screen.findByText(/app - 2 finding/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Open report" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Compare" })).not.toBeInTheDocument();
  });

  it("sends a commit range and shows baseline findings", async () => {
    const calls = install();
    render(<DevPilotView />);

    expect(await screen.findByText(/app - 2 finding/)).toBeInTheDocument();
    fireEvent.change(screen.getByPlaceholderText("base commit"), { target: { value: "HEAD~1" } });
    fireEvent.change(screen.getByPlaceholderText("head commit"), { target: { value: "HEAD" } });
    fireEvent.click(screen.getByRole("button", { name: "Scan" }));
    expect(await screen.findByText(/"finding_count": 3/)).toBeInTheDocument();
    const scanCall = calls.find((call) => call.url === "/api/modules/m12/scan/stream");
    expect(scanCall?.body).toMatchObject({ base_commit: "HEAD~1", head_commit: "HEAD" });

    fireEvent.click(screen.getByRole("button", { name: "Open report" }));
    expect(await screen.findByText("Baseline review")).toBeInTheDocument();
    expect(screen.getByText("Suppressed by baseline: 1")).toBeInTheDocument();
    expect(screen.getByText("security.secret_redacted")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("report format"), { target: { value: "sarif" } });
    fireEvent.click(screen.getByRole("button", { name: "Open report" }));
    expect(await screen.findByText(/"2.1.0"/)).toBeInTheDocument();
    const reportCalls = calls.filter((call) => call.url === "/api/modules/m12/report");
    expect(reportCalls.at(-1)?.body).toMatchObject({ format: "sarif" });
  });

  it("compares two saved scans", async () => {
    const calls = install();
    render(<DevPilotView />);

    expect(await screen.findByText(/app - 2 finding/)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("base run"), { target: { value: "run-bbb" } });
    fireEvent.change(screen.getByLabelText("head run"), { target: { value: "run-aaa" } });
    fireEvent.click(screen.getByRole("button", { name: "Compare" }));

    expect(await screen.findByText(/New: 1/)).toBeInTheDocument();
    expect(screen.getByText("security.dynamic_exec")).toBeInTheDocument();
    const compareCall = calls.find((call) => call.url === "/api/modules/m12/compare");
    expect(compareCall?.body).toEqual({ base_run_id: "run-bbb", head_run_id: "run-aaa" });
  });
});
