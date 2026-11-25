import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import type { MemoryEntry } from "../api/types";
import { installFakeApi } from "../test/fakeApi";
import type { FakeApi } from "../test/fakeApi";
import { MemoryView } from "./MemoryView";

let api: FakeApi | null = null;

afterEach(() => {
  api?.restore();
  api = null;
});

function memory(overrides: Partial<MemoryEntry> = {}): MemoryEntry {
  return {
    id: "m1",
    scope: "user",
    text: "the user prefers green tea",
    source: "user",
    status: "active",
    untrusted: false,
    supersedes_id: null,
    created_at: "",
    expires_at: "",
    score: null,
    ...overrides,
  };
}

describe("MemoryView", () => {
  it("lists the stored memories", async () => {
    api = installFakeApi({ memories: [memory()] });
    render(<MemoryView />);

    expect(await screen.findByText("the user prefers green tea")).toBeInTheDocument();
    // The status filter also contains the word "active", so look at the pill.
    expect(screen.getByText("active", { selector: "span.pill" })).toBeInTheDocument();
  });

  it("saves a new memory", async () => {
    api = installFakeApi();
    render(<MemoryView />);

    await userEvent.type(screen.getByLabelText("New memory"), "the user lives in Berlin");
    await userEvent.click(screen.getByRole("button", { name: "Save" }));

    expect(await screen.findByText("the user lives in Berlin")).toBeInTheDocument();
  });

  it("lets a shared proposal be approved", async () => {
    api = installFakeApi({
      memories: [
        memory({ id: "p1", scope: "shared", text: "Project Orion ships in March", status: "proposed" }),
      ],
    });
    render(<MemoryView />);

    await screen.findByText("Project Orion ships in March");
    expect(screen.getByText("proposed", { selector: "span.pill" })).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Approve" }));

    await waitFor(() =>
      expect(screen.getByText("active", { selector: "span.pill" })).toBeInTheDocument(),
    );
  });

  it("deletes a memory", async () => {
    api = installFakeApi({ memories: [memory()] });
    render(<MemoryView />);

    await screen.findByText("the user prefers green tea");
    await userEvent.click(screen.getByRole("button", { name: "Delete" }));

    await waitFor(() =>
      expect(screen.queryByText("the user prefers green tea")).not.toBeInTheDocument(),
    );
  });
});
