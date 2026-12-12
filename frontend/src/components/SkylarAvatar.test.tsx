import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { SkylarAvatar } from "./SkylarAvatar";

const POSES = [
  ["idle", "Idle", "Sky is idle"],
  ["listening", "Listening", "Sky is listening"],
  ["thinking", "Thinking", "Sky is thinking"],
  ["speaking", "Speaking", "Sky is speaking"],
  ["approval", "Needs approval", "Sky needs your approval"],
  ["sorry", "Sorry", "Sky shows an error"],
] as const;

describe("SkylarAvatar", () => {
  it.each(POSES)("draws the %s pose and says so in words", (pose, label, phrase) => {
    const { container } = render(<SkylarAvatar state={pose} />);

    expect(screen.getByRole("img", { name: phrase })).toBeInTheDocument();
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
