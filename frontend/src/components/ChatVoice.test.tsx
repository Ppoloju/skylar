import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { installFakeApi } from "../test/fakeApi";
import type { FakeApi } from "../test/fakeApi";
import { ChatView } from "./ChatView";

class FakeAudio {
  static last: FakeAudio | null = null;
  onended: (() => void) | null = null;
  play = vi.fn(async () => undefined);
  pause = vi.fn();

  constructor(readonly src: string) {
    FakeAudio.last = this;
  }
}

let api: FakeApi | null = null;

beforeEach(() => {
  FakeAudio.last = null;
  vi.stubGlobal("Audio", FakeAudio);
  Object.defineProperty(URL, "createObjectURL", {
    configurable: true,
    value: vi.fn(() => "blob:speech"),
  });
  Object.defineProperty(URL, "revokeObjectURL", { configurable: true, value: vi.fn() });
});

afterEach(() => {
  api?.restore();
  api = null;
  vi.unstubAllGlobals();
});

describe("speaking a reply", () => {
  it("speaks the finished answer and can be interrupted", async () => {
    api = installFakeApi({ reply: "the answer is forty two" });
    const user = userEvent.setup();
    render(<ChatView onModelChanged={() => undefined} />);

    const toggle = screen.getByRole("button", { name: "Speak replies" });
    await waitFor(() => expect(toggle).not.toBeDisabled());
    await user.click(toggle);

    await user.type(screen.getByLabelText("Message"), "what is the answer");
    await user.click(screen.getByRole("button", { name: "Send" }));

    await waitFor(() => expect(api?.speakCalls).toHaveLength(1));
    expect(api?.speakCalls[0]).toEqual({ text: "the answer is forty two" });
    await waitFor(() => expect(FakeAudio.last?.play).toHaveBeenCalled());
    // The avatar says the same thing the audio is doing.
    expect(screen.getByText("Speaking")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Stop speaking" }));

    expect(FakeAudio.last?.pause).toHaveBeenCalled();
    expect(screen.queryByRole("button", { name: "Stop speaking" })).not.toBeInTheDocument();
  });

  it("starts speaking from the first finished sentence", async () => {
    api = installFakeApi({ reply: "First sentence here. Second sentence follows." });
    const user = userEvent.setup();
    render(<ChatView onModelChanged={() => undefined} />);

    const toggle = screen.getByRole("button", { name: "Speak replies" });
    await waitFor(() => expect(toggle).not.toBeDisabled());
    await user.click(toggle);
    await user.type(screen.getByLabelText("Message"), "tell me two things");
    await user.click(screen.getByRole("button", { name: "Send" }));

    await waitFor(() => expect(api?.speakCalls.length).toBeGreaterThanOrEqual(1));
    expect(api?.speakCalls[0]).toEqual({ text: "First sentence here." });
    await waitFor(() => expect(api?.speakCalls).toHaveLength(2));
    expect(api?.speakCalls[1]).toEqual({ text: "Second sentence follows." });
  });

  it("stays silent until the toggle is on", async () => {
    api = installFakeApi({ reply: "quiet by default" });
    const user = userEvent.setup();
    render(<ChatView onModelChanged={() => undefined} />);

    await waitFor(() =>
      expect(screen.getByRole("button", { name: "Speak replies" })).not.toBeDisabled(),
    );
    await user.type(screen.getByLabelText("Message"), "hello");
    await user.click(screen.getByRole("button", { name: "Send" }));
    await screen.findByText(/Saved · fake-1/);

    expect(api?.speakCalls).toHaveLength(0);
    expect(FakeAudio.last).toBeNull();
  });

  it("puts a held microphone's words into the composer", async () => {
    api = installFakeApi();
    class Recorder {
      state = "inactive";
      mimeType = "audio/webm";
      ondataavailable: ((event: { data: Blob }) => void) | null = null;
      onstop: (() => void) | null = null;
      start(): void {
        this.state = "recording";
      }
      stop(): void {
        this.state = "inactive";
        this.ondataavailable?.({ data: new Blob(["clip"], { type: "audio/webm" }) });
        this.onstop?.();
      }
    }
    vi.stubGlobal("MediaRecorder", Recorder);
    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: { getUserMedia: vi.fn(async () => ({ getTracks: () => [{ stop: vi.fn() }] })) },
    });
    render(<ChatView onModelChanged={() => undefined} />);

    const talk = screen.getByRole("button", { name: "Hold to talk" });
    await waitFor(() => expect(talk).not.toBeDisabled());
    fireEvent.pointerDown(talk);
    await screen.findByText("Microphone on");
    // The avatar shows the listening pose while the button is held.
    expect(screen.getByText("Listening")).toBeInTheDocument();
    fireEvent.pointerUp(talk);

    await waitFor(() => expect(screen.getByLabelText("Message")).toHaveValue("spoken question"));

    // Hardening task 19: a spoken send carries its origin, and typing loses it.
    const user = userEvent.setup();
    await user.click(screen.getByRole("button", { name: "Assist" }));
    await user.click(screen.getByRole("button", { name: "Send" }));
    await waitFor(() => expect(api?.agentOrigins).toEqual(["voice"]));
  });

  it("sends a typed edit as typed, even after a transcript", async () => {
    api = installFakeApi();
    class Recorder {
      state = "inactive";
      mimeType = "audio/webm";
      ondataavailable: ((event: { data: Blob }) => void) | null = null;
      onstop: (() => void) | null = null;
      start(): void {
        this.state = "recording";
      }
      stop(): void {
        this.state = "inactive";
        this.ondataavailable?.({ data: new Blob(["clip"], { type: "audio/webm" }) });
        this.onstop?.();
      }
    }
    vi.stubGlobal("MediaRecorder", Recorder);
    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: { getUserMedia: vi.fn(async () => ({ getTracks: () => [{ stop: vi.fn() }] })) },
    });
    const user = userEvent.setup();
    render(<ChatView onModelChanged={() => undefined} />);
    const talk = screen.getByRole("button", { name: "Hold to talk" });
    await waitFor(() => expect(talk).not.toBeDisabled());
    fireEvent.pointerDown(talk);
    await screen.findByText("Microphone on");
    fireEvent.pointerUp(talk);
    await waitFor(() => expect(screen.getByLabelText("Message")).toHaveValue("spoken question"));
    await user.type(screen.getByLabelText("Message"), " please");
    await user.click(screen.getByRole("button", { name: "Assist" }));
    await user.click(screen.getByRole("button", { name: "Send" }));
    await waitFor(() => expect(api?.agentOrigins).toEqual(["typed"]));
  });
});
