import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import { installFakeApi } from "../test/fakeApi";
import type { FakeApi } from "../test/fakeApi";
import { SettingsView } from "./SettingsView";

let api: FakeApi | null = null;

afterEach(() => {
  api?.restore();
  api = null;
  vi.restoreAllMocks();
});

describe("SettingsView", () => {
  it("shows what would answer and the routing mode", async () => {
    api = installFakeApi();
    render(<SettingsView onModelChanged={vi.fn()} />);

    expect(await screen.findByText("local-only")).toBeInTheDocument();
    expect(screen.getAllByText("fake-1").length).toBeGreaterThan(0);
    expect(screen.getByRole("heading", { name: "Permissions" })).toBeInTheDocument();
    expect(screen.getByLabelText("Voice")).toBeDisabled();
  });

  it("engages and releases the kill switch", async () => {
    api = installFakeApi();
    render(<SettingsView onModelChanged={vi.fn()} />);
    await screen.findByText("local-only");

    await userEvent.click(screen.getByRole("button", { name: "Stop everything" }));
    expect(await screen.findByText(/Kill switch on\./)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Release kill switch" }));
    expect(await screen.findByText("Kill switch off.")).toBeInTheDocument();
  });

  it("exports all data and requires delete confirmation", async () => {
    api = installFakeApi();
    const createObjectURL = vi.fn(() => "blob:fake");
    const revokeObjectURL = vi.fn();
    const originalCreate = URL.createObjectURL;
    const originalRevoke = URL.revokeObjectURL;
    URL.createObjectURL = createObjectURL as typeof URL.createObjectURL;
    URL.revokeObjectURL = revokeObjectURL as typeof URL.revokeObjectURL;
    const clickSpy = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {});
    try {
      render(<SettingsView onModelChanged={vi.fn()} />);
      await screen.findByText("local-only");

      await userEvent.click(screen.getByRole("button", { name: "Export all data (JSON)" }));
      expect(createObjectURL).toHaveBeenCalled();

      const deleteBtn = screen.getByRole("button", { name: "Delete everything" });
      expect(deleteBtn).toBeDisabled();
      await userEvent.type(screen.getByLabelText("Type delete-everything to confirm"), "wrong");
      expect(deleteBtn).toBeDisabled();
      await userEvent.clear(screen.getByLabelText("Type delete-everything to confirm"));
      await userEvent.type(screen.getByLabelText("Type delete-everything to confirm"), "delete-everything");
      expect(deleteBtn).not.toBeDisabled();
      await userEvent.click(deleteBtn);
      expect(await screen.findByText(/Deleted \d+ rows\./)).toBeInTheDocument();
    } finally {
      URL.createObjectURL = originalCreate;
      URL.revokeObjectURL = originalRevoke;
      clickSpy.mockRestore();
    }
  });
});
