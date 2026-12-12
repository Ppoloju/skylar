import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { SkylarAvatar } from "./SkylarAvatar";

const POSES = [
  ["idle", "Idle"],
  ["listening", "Listening"],
  ["thinking", "Thinking"],
  ["speaking", "Speaking"],
] as const;

describe("SkylarAvatar", () => {
  it.each(POSES)("draws the %s pose and says so in words", (pose, label) => {
    const { container } = render(<SkylarAvatar state={pose} />);

    expect(
      screen.getByRole("img", { name: `Sky is ${label.toLowerCase()}` }),
    ).toBeInTheDocument();
    expect(screen.getByText(label)).toBeInTheDocument();
    expect(container.querySelector(".skylar-avatar")).toHaveAttribute("data-pose", pose);
  });

  it("opens the mouth with the speech loudness", () => {
    const quiet = render(<SkylarAvatar state="speaking" mouthLevel={0} />);
    const quietRy = Number(quiet.container.querySelector(".mouth-open")?.getAttribute("ry"));
    quiet.unmount();

    const loud = render(<SkylarAvatar state="speaking" mouthLevel={1} />);
    const loudRy = Number(loud.container.querySelector(".mouth-open")?.getAttribute("ry"));

    expect(loudRy).toBeGreaterThan(quietRy);
  });
});
