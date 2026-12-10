import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import type { AgentRun, AgentTask, MemoryEntry, PendingApproval } from "../api/types";
import { installFakeApi } from "../test/fakeApi";
import type { FakeApi } from "../test/fakeApi";
import { AgentBoard } from "./AgentBoard";

let api: FakeApi | null = null;

afterEach(() => {
  api?.restore();
  api = null;
});

const task: AgentTask = {
  id: "t1",
  title: "Write a note about the shopping",
  description: "",
  assigned_agent: "notes",
  created_by: "coordinator",
  parent_task: null,
  status: "done",
  result_summary: "Wrote notes/tuesday.md.",
  memory_refs: [],
  checked_out_by_run: "",
  locked_at: "",
  status_version: 2,
  created_at: "2026-12-09T10:00:00+00:00",
  updated_at: "2026-12-09T10:00:05+00:00",
};

const running: AgentRun = {
  id: "r1",
  agent: "research",
  task_id: "t1",
  status: "running",
  steps: 1,
  turns: 2,
  tokens_in: 90,
  tokens_out: 10,
  total_tokens: 100,
  cost_usd: 0.0012,
  ttft_ms: 40,
  tools: { open_url: 1 },
  memory_read: [],
  memory_written: [],
  errors: [],
  started_at: "2026-12-09T10:00:00+00:00",
  finished_at: "",
};

const proposal: MemoryEntry = {
  id: "m1",
  scope: "shared",
  text: "Prefers green tea",
  source: "research",
  status: "proposed",
  untrusted: false,
  supersedes_id: null,
  created_at: "",
  expires_at: "",
  score: null,
};

const approval: PendingApproval = {
  id: "a1",
  tool: "create_file",
  risk: "write",
  summary: '{"path":"notes/tuesday.md"}',
  status: "pending",
  requested_at: "2026-12-09T10:00:00+00:00",
  expires_at: "2099-12-09T10:05:00+00:00",
  decided_by: "",
};

describe("AgentBoard", () => {
  it("shows the task board and what a run cost", async () => {
    api = installFakeApi({ tasks: [task], runs: [running] });
    render(<AgentBoard />);

    expect(await screen.findByText("Write a note about the shopping")).toBeInTheDocument();
    expect(screen.getByText("notes")).toBeInTheDocument();
    expect(screen.getByText("$0.0012")).toBeInTheDocument();
    expect(screen.getByText("open_url ×1")).toBeInTheDocument();
    expect(screen.getByText(/0 of 2 runs at once/)).toBeInTheDocument();
  });

  it("stops one run through its own endpoint", async () => {
    api = installFakeApi({ runs: [running] });
    const user = userEvent.setup();
    render(<AgentBoard />);

    await user.click(await screen.findByRole("button", { name: "Stop" }));

    await waitFor(() => expect(api?.stopCalls).toEqual(["r1"]));
  });

  it("answers a tool call that waits for a person", async () => {
    api = installFakeApi({ approvals: [approval] });
    const user = userEvent.setup();
    render(<AgentBoard />);

    expect(await screen.findByText("create_file")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Approve" }));

    await waitFor(() => expect(api?.approvalCalls).toEqual(["approve:a1"]));
  });

  it("lets a shared memory proposal be approved", async () => {
    api = installFakeApi({ memories: [proposal] });
    const user = userEvent.setup();
    render(<AgentBoard />);

    expect(await screen.findByText("Prefers green tea")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Approve" }));

    await waitFor(() => expect(screen.queryByText("Prefers green tea")).not.toBeInTheDocument());
  });

  it("shows on the avatar that an agent is working", async () => {
    api = installFakeApi({ runs: [running] });
    render(<AgentBoard />);

    expect(await screen.findByRole("img", { name: "Agent state: Working" })).toBeInTheDocument();
  });

  it("shows on the avatar that a call waits for you", async () => {
    api = installFakeApi({ runs: [running], approvals: [approval] });
    render(<AgentBoard />);

    expect(
      await screen.findByRole("img", { name: "Agent state: Waiting for you" }),
    ).toBeInTheDocument();
  });
});
