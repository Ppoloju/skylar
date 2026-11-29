import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { installFakeApi } from "../test/fakeApi";
import type { FakeApi } from "../test/fakeApi";
import { SettingsView } from "./SettingsView";

let api: FakeApi | null = null;

afterEach(() => {
  api?.restore();
  api = null;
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
});
