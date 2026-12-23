import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import type { AuditEvent, ModuleToken } from "../api/types";
import { ModulesView } from "./ModulesView";

const originalFetch = globalThis.fetch;

afterEach(() => {
  globalThis.fetch = originalFetch;
});

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function token(overrides: Partial<ModuleToken> = {}): ModuleToken {
  return {
    id: "t1",
    module_id: "m12",
    label: "2026-12",
    status: "active",
    fingerprint: "abcdef012345",
    created_at: "2026-12-23T10:00:00+00:00",
    revoked_at: "",
    ...overrides,
  };
}

describe("ModulesView", () => {
  it("shows module status and capabilities", async () => {
    globalThis.fetch = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith("/api/modules/tokens")) return json({ module_tokens: [], count: 0 });
      if (url.includes("/api/modules/tokens/audit")) return json({ events: [] });
      const body = url.endsWith("/m12/health")
        ? {
            enabled: true,
            health: { status: "ok", version: "0.1.0" },
            compatible: true,
            capabilities: ["repo.scan", "repo.report"],
          }
        : { enabled: false, status: "disabled" };
      return json(body);
    }) as typeof fetch;
    render(<ModulesView />);

    expect(await screen.findByRole("cell", { name: "M12 DevPilot" })).toBeInTheDocument();
    expect(screen.getByText("ok")).toBeInTheDocument();
    expect(screen.getByText("repo.scan, repo.report")).toBeInTheDocument();
    expect(screen.getByText("disabled")).toBeInTheDocument();
  });

  it("rotates and revokes a module token and shows its audit trail", async () => {
    const tokens = [token({ status: "retiring" })];
    const audit: AuditEvent[] = [
      {
        id: "e1",
        run_id: "",
        tool: "module.token.rotate",
        inputs_summary: "m12:2026-12",
        state: "ok",
        decided_by: "central",
        created_at: "2026-12-23T10:00:00+00:00",
      },
    ];
    const requests: { url: string; body: unknown }[] = [];

    globalThis.fetch = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      const method = init?.method ?? "GET";
      if (url.includes("/api/modules/m12/health")) {
        return json({ enabled: true, health: { status: "ok", version: "0.1.0" } });
      }
      if (url.includes("/api/modules/llm/health")) {
        return json({ enabled: false, status: "disabled" });
      }
      if (url.endsWith("/api/modules/tokens") && method === "GET") {
        return json({ module_tokens: tokens, count: tokens.length });
      }
      if (url.includes("/api/modules/tokens/audit") && method === "GET") {
        return json({ events: audit });
      }
      if (url.endsWith("/api/modules/tokens/rotate") && method === "POST") {
        const body = JSON.parse(String(init?.body ?? "{}")) as {
          module_id: string;
          label: string;
        };
        requests.push({ url, body });
        const created = token({
          id: "t2",
          module_id: body.module_id,
          label: body.label,
          status: "active",
          fingerprint: "1234567890ab",
          created_at: "2026-12-23T11:00:00+00:00",
        });
        tokens[0] = { ...tokens[0], status: "retiring" };
        tokens.unshift(created);
        audit.unshift({
          id: "e2",
          run_id: "",
          tool: "module.token.rotate",
          inputs_summary: `${body.module_id}:${body.label}`,
          state: "ok",
          decided_by: "central",
          created_at: "2026-12-23T11:00:00+00:00",
        });
        return json({ module_token: created });
      }
      if (url.endsWith("/api/modules/tokens/revoke") && method === "POST") {
        const body = JSON.parse(String(init?.body ?? "{}")) as {
          module_id: string;
          label: string;
        };
        requests.push({ url, body });
        const index = tokens.findIndex(
          (row) => row.module_id === body.module_id && row.label === body.label,
        );
        if (index < 0) return json({ error: { code: "not_found" } }, 404);
        tokens[index] = {
          ...tokens[index],
          status: "revoked",
          revoked_at: "2026-12-23T12:00:00+00:00",
        };
        audit.unshift({
          id: "e3",
          run_id: "",
          tool: "module.token.revoke",
          inputs_summary: `${body.module_id}:${body.label}`,
          state: "ok",
          decided_by: "central",
          created_at: "2026-12-23T12:00:00+00:00",
        });
        return json({ module_token: tokens[index] });
      }
      return json({ error: { code: "not_found" } }, 404);
    }) as typeof fetch;

    const user = userEvent.setup();
    render(<ModulesView />);

    expect(await screen.findByText("2026-12")).toBeInTheDocument();
    expect(screen.getByText("module.token.rotate")).toBeInTheDocument();
    expect(screen.getByText("retiring", { selector: "span.pill" })).toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("Token module"), "llm");
    await user.type(screen.getByLabelText("Token label"), "  llm-2027-01 ");
    await user.click(screen.getByRole("button", { name: "Rotate token" }));

    expect(await screen.findByText("llm-2027-01")).toBeInTheDocument();
    expect(requests[0]).toEqual({
      url: "/api/modules/tokens/rotate",
      body: { module_id: "llm", label: "llm-2027-01" },
    });
    expect(screen.getByRole("status").textContent).toContain("Rotated llm:llm-2027-01");

    await user.click(screen.getByRole("button", { name: "Revoke llm llm-2027-01" }));

    await waitFor(() =>
      expect(
        screen.getByRole("button", { name: "Revoke llm llm-2027-01" }),
      ).toBeDisabled(),
    );
    expect(requests[1]).toEqual({
      url: "/api/modules/tokens/revoke",
      body: { module_id: "llm", label: "llm-2027-01" },
    });
    expect(screen.getByText("module.token.revoke", { selector: "td" })).toBeInTheDocument();
    expect(screen.getByText("revoked", { selector: "span.pill" })).toBeInTheDocument();
  });
});
