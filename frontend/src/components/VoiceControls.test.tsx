import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import type { VoiceStatus } from "../api/speech";
import { VoiceControls } from "./VoiceControls";

const AVAILABLE: VoiceStatus = {
  available: true,
  stt: "fake-stt",
  tts: "fake-tts",
  voice: "en_US-ljspeech-medium",
  speed: 1,
  reason: "",
};

class FakeRecorder {
  static instances: FakeRecorder[] = [];
  state = "inactive";
  mimeType = "audio/webm";
  ondataavailable: ((event: { data: Blob }) => void) | null = null;
  onstop: (() => void) | null = null;

  constructor(readonly stream: unknown) {
    FakeRecorder.instances.push(this);
  }

  start(): void {
    this.state = "recording";
  }

  stop(): void {
    this.state = "inactive";
    this.ondataavailable?.({ data: new Blob(["recorded"], { type: "audio/webm" }) });
    this.onstop?.();
  }
}

const getUserMedia = vi.fn(async () => ({
  getTracks: () => [{ stop: vi.fn() }],
}));
const fetchMock = vi.fn(
  async () =>
    new Response(JSON.stringify({ text: "what is the time", language: "en", duration_s: 1.1, ms: 9 }), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    }),
);

beforeEach(() => {
  FakeRecorder.instances = [];
  getUserMedia.mockClear();
  fetchMock.mockClear();
  vi.stubGlobal("MediaRecorder", FakeRecorder);
  vi.stubGlobal("fetch", fetchMock);
  Object.defineProperty(navigator, "mediaDevices", {
    configurable: true,
    value: { getUserMedia },
  });
});

afterEach(() => {
  vi.unstubAllGlobals();
});

function renderControls(status: VoiceStatus = AVAILABLE) {
  const onTranscript = vi.fn();
  render(<VoiceControls status={status} onTranscript={onTranscript} />);
  return { onTranscript, button: screen.getByRole("button", { name: "Hold to talk" }) };
}

describe("VoiceControls", () => {
  it("keeps the microphone closed until the button is held", () => {
    const { button } = renderControls();

    expect(getUserMedia).not.toHaveBeenCalled();
    expect(screen.queryByText("Microphone on")).not.toBeInTheDocument();
    expect(button).toHaveAttribute("aria-pressed", "false");
  });

  it("records while held, shows the indicator, and sends the clip", async () => {
    const { onTranscript, button } = renderControls();

    fireEvent.pointerDown(button);

    await screen.findByText("Microphone on");
    expect(getUserMedia).toHaveBeenCalledTimes(1);
    expect(button).toHaveAttribute("aria-pressed", "true");
    expect(FakeRecorder.instances[0]?.state).toBe("recording");

    fireEvent.pointerUp(button);

    await waitFor(() => expect(onTranscript).toHaveBeenCalledWith("what is the time"));
    expect(screen.queryByText("Microphone on")).not.toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/voice/transcribe",
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("stops recording when the pointer leaves the button", async () => {
    const { onTranscript, button } = renderControls();

    fireEvent.pointerDown(button);
    await screen.findByText("Microphone on");
    fireEvent.pointerLeave(button);

    await waitFor(() => expect(onTranscript).toHaveBeenCalled());
    expect(FakeRecorder.instances[0]?.state).toBe("inactive");
  });

  it("says why voice is off instead of offering a dead microphone", () => {
    const { button } = renderControls({
      ...AVAILABLE,
      available: false,
      reason: "piper voice model not found",
    });

    expect(button).toBeDisabled();
    expect(screen.getByText("Voice is off")).toBeInTheDocument();
  });

  it("reports a refused microphone instead of pretending to record", async () => {
    getUserMedia.mockRejectedValueOnce(new DOMException("denied", "NotAllowedError"));
    const { button } = renderControls();

    fireEvent.pointerDown(button);

    expect(await screen.findByText("Microphone permission was refused.")).toBeInTheDocument();
    expect(screen.queryByText("Microphone on")).not.toBeInTheDocument();
  });
});
