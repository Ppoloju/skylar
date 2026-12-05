import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import type { PendingApproval } from "../api/types";
import { installFakeApi } from "../test/fakeApi";
import type { FakeApi } from "../test/fakeApi";
import { ApprovalPanel } from "./ApprovalPanel";

let api: FakeApi | null = null;

afterEach(() => {
  api?.restore();
  api = null;
});

const pending: PendingApproval = {
  id: "a1",
  tool: "create_file",
  risk: "write",
  summary: '{"path":"notes.md","content":"hi"}',
  status: "pending",
  requested_at: "2026-12-05T10:00:00+00:00",
  expires_at: "2099-12-05T10:05:00+00:00",
  decided_by: "",
};

describe("ApprovalPanel", () => {
  it("shows a waiting tool call in plain language", async () => {
    api = installFakeApi({ approvals: [pending] });
    render(<ApprovalPanel />);

    expect(await screen.findByText("create_file")).toBeInTheDocument();
    expect(screen.getByText(/notes\.md/)).toBeInTheDocument();
    expect(screen.getByText(/expires/)).toBeInTheDocument();
  });

  it("approves through the endpoint and clears the row", async () => {
    api = installFakeApi({ approvals: [pending] });
    const user = userEvent.setup();
    render(<ApprovalPanel />);

    await screen.findByText("create_file");
    await user.click(screen.getByRole("button", { name: "Approve" }));

    await waitFor(() => expect(api?.approvalCalls).toEqual(["approve:a1"]));
    await waitFor(() => expect(screen.queryByText("create_file")).not.toBeInTheDocument());
  });

  it("denies through the endpoint and clears the row", async () => {
    api = installFakeApi({ approvals: [pending] });
    const user = userEvent.setup();
    render(<ApprovalPanel />);

    await screen.findByText("create_file");
    await user.click(screen.getByRole("button", { name: "Deny" }));

    await waitFor(() => expect(api?.approvalCalls).toEqual(["deny:a1"]));
    await waitFor(() => expect(screen.queryByText("create_file")).not.toBeInTheDocument());
  });

  it("says so when nothing is waiting", async () => {
    api = installFakeApi();
    render(<ApprovalPanel />);

    expect(await screen.findByText(/Nothing is waiting for approval/)).toBeInTheDocument();
  });
});
