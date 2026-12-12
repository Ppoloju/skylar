import { useCallback, useEffect, useRef, useState } from "react";

import { transcribe } from "../api/speech";
import type { VoiceStatus } from "../api/speech";

type Phase = "idle" | "recording" | "transcribing";

interface Props {
  status: VoiceStatus | null;
  onTranscript: (text: string) => void;
  /** Told while the microphone is open, so the avatar can show the listening pose. */
  onListeningChange?: (listening: boolean) => void;
  disabled?: boolean;
}

/**
 * Push-to-talk. The microphone opens on pointer-down and closes on release, so
 * there is no state in which it records without a button held down, and the
 * "Microphone on" indicator is shown exactly while it does.
 */
export function VoiceControls({
  status,
  onTranscript,
  onListeningChange,
  disabled = false,
}: Props) {
  const [phase, setPhase] = useState<Phase>("idle");
  const [error, setError] = useState("");
  const recorder = useRef<MediaRecorder | null>(null);
  const stream = useRef<MediaStream | null>(null);
  const chunks = useRef<Blob[]>([]);
  const held = useRef(false);

  const release = useCallback(() => {
    stream.current?.getTracks().forEach((track) => track.stop());
    stream.current = null;
    recorder.current = null;
  }, []);

  useEffect(
    () => () => {
      held.current = false;
      const recording = recorder.current;
      if (recording && recording.state === "recording") recording.stop();
      release();
    },
    [release],
  );

  useEffect(() => {
    onListeningChange?.(phase === "recording");
  }, [onListeningChange, phase]);

  const finish = useCallback(
    async (mimeType: string) => {
      release();
      setPhase("transcribing");
      const blob = new Blob(chunks.current, { type: mimeType || "audio/webm" });
      chunks.current = [];
      try {
        if (blob.size === 0) return;
        const heard = await transcribe(blob);
        if (heard.text.trim() === "") setError("I did not catch any speech. Hold the button and speak.");
        else onTranscript(heard.text.trim());
      } catch (problem) {
        setError(problem instanceof Error ? problem.message : "the recording could not be transcribed");
      } finally {
        setPhase("idle");
      }
    },
    [onTranscript, release],
  );

  const begin = useCallback(async () => {
    if (disabled || !status?.available || phase !== "idle") return;
    setError("");
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === "undefined") {
      setError("This browser cannot record audio; the microphone needs HTTPS or localhost.");
      return;
    }
    held.current = true;
    try {
      const media = await navigator.mediaDevices.getUserMedia({ audio: true });
      // The button may have been released while the permission prompt was open.
      if (!held.current) {
        media.getTracks().forEach((track) => track.stop());
        return;
      }
      stream.current = media;
      chunks.current = [];
      const recording = new MediaRecorder(media);
      recording.ondataavailable = (event) => {
        if (event.data.size > 0) chunks.current.push(event.data);
      };
      recording.onstop = () => void finish(recording.mimeType);
      recorder.current = recording;
      recording.start();
      setPhase("recording");
    } catch (problem) {
      held.current = false;
      setError(
        problem instanceof DOMException && problem.name === "NotAllowedError"
          ? "Microphone permission was refused."
          : "The microphone could not start.",
      );
    }
  }, [disabled, finish, phase, status]);

  const end = useCallback(() => {
    held.current = false;
    const recording = recorder.current;
    if (recording && recording.state === "recording") recording.stop();
  }, []);

  const listening = phase === "recording";
  const unavailable = status !== null && !status.available;

  return (
    <div className="voice-bar">
      <button
        type="button"
        className={listening ? "ptt listening" : "ptt"}
        aria-pressed={listening}
        aria-label="Hold to talk"
        title={status?.available ? `Hold to talk (${status.stt})` : status?.reason || undefined}
        disabled={disabled || !status?.available}
        onPointerDown={(event) => {
          event.preventDefault();
          void begin();
        }}
        onPointerUp={end}
        onPointerLeave={end}
        onPointerCancel={end}
        onKeyDown={(event) => {
          if ((event.key === " " || event.key === "Enter") && !event.repeat) {
            event.preventDefault();
            void begin();
          }
        }}
        onKeyUp={(event) => {
          if (event.key === " " || event.key === "Enter") end();
        }}
        onContextMenu={(event) => event.preventDefault()}
      >
        {listening ? "Listening…" : "Hold to talk"}
      </button>
      {listening ? (
        <span className="mic-live" role="status">
          Microphone on
        </span>
      ) : null}
      {phase === "transcribing" ? (
        <span className="muted small" role="status">
          Transcribing…
        </span>
      ) : null}
      {unavailable ? (
        <span className="muted small" title={status?.reason}>
          Voice is off
        </span>
      ) : null}
      {error ? (
        <span className="error small" role="alert">
          {error}
        </span>
      ) : null}
    </div>
  );
}
