import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { getToken } from "../api/client";
import { TokenGate } from "./TokenGate";

describe("TokenGate", () => {
  it("keeps the token for this browser session and continues", async () => {
    const user = userEvent.setup();
    const onReady = vi.fn();
    render(<TokenGate onReady={onReady} />);

    await user.type(screen.getByLabelText("Access token"), "  secret-token  ");
    await user.click(screen.getByRole("button", { name: "Open SKYLAR" }));

    expect(getToken()).toBe("secret-token");
    expect(onReady).toHaveBeenCalled();
  });

  it("asks for a token instead of continuing blank", async () => {
    const user = userEvent.setup();
    const onReady = vi.fn();
    render(<TokenGate onReady={onReady} />);

    await user.click(screen.getByRole("button", { name: "Open SKYLAR" }));

    expect(screen.getByText("Enter the token first.")).toBeInTheDocument();
    expect(onReady).not.toHaveBeenCalled();
  });
});
