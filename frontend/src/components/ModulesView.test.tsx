import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ModulesView } from "./ModulesView";

const originalFetch = globalThis.fetch;

afterEach(() => {
  globalThis.fetch = originalFetch;
});

describe("ModulesView", () => {
  it("shows module status and capabilities", async () => {
    globalThis.fetch = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      const body = url.endsWith("/m12/health")
        ? {
            enabled: true,
            health: { status: "ok", version: "0.1.0" },
            compatible: true,
            capabilities: ["repo.scan", "repo.report"],
          }
        : { enabled: false, status: "disabled" };
      return new Response(JSON.stringify(body), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    }) as typeof fetch;
    render(<ModulesView />);

    expect(await screen.findByText("M12 DevPilot")).toBeInTheDocument();
    expect(screen.getByText("ok")).toBeInTheDocument();
    expect(screen.getByText("repo.scan, repo.report")).toBeInTheDocument();
    expect(screen.getByText("disabled")).toBeInTheDocument();
  });
});
