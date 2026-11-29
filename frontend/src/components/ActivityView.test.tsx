import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import type { AuditEvent } from "../api/types";
import { installFakeApi } from "../test/fakeApi";
import type { FakeApi } from "../test/fakeApi";
import { ActivityView } from "./ActivityView";

let api: FakeApi | null = null;

afterEach(() => {
  api?.restore();
  api = null;
});

const event: AuditEvent = {
  id: "e1",
  run_id: "run-9",
  tool: "write_file",
  inputs_summary: "notes.md",
  state: "denied",
  decided_by: "policy",
  created_at: "2026-11-22T10:11:12+00:00",
};

describe("ActivityView", () => {
  it("shows the stored audit events", async () => {
    api = installFakeApi({ audit: [event] });
    render(<ActivityView />);

    expect(await screen.findByText("write_file")).toBeInTheDocument();
    expect(screen.getByText("denied")).toBeInTheDocument();
    expect(screen.getByText("policy")).toBeInTheDocument();
  });

  it("says so when nothing has happened yet", async () => {
    api = installFakeApi();
    render(<ActivityView />);

    expect(await screen.findByText("No activity recorded yet.")).toBeInTheDocument();
  });
});
