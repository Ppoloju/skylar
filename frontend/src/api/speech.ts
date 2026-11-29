import { headers } from "./client";

/**
 * Voice comes back as audio bytes, not JSON, so it does not go through `api()`.
 * Every failure still ends up as one readable message for the page.
 */

export interface VoiceStatus {
  available: boolean;
  stt: string;
  tts: string;
  voice: string;
  speed: number;
  reason: string;
}

export interface Transcript {
  text: string;
  language: string;
  duration_s: number;
  ms: number;
}

async function failure(response: Response): Promise<Error> {
  let message = `HTTP ${response.status}`;
  try {
    const body = (await response.json()) as { error?: { message?: string } };
    if (body.error?.message) message = body.error.message;
  } catch {
    // Not the JSON error shape; keep the status line.
  }
  return new Error(message);
}

/** Which engines the server can offer, so the microphone is never a dead button. */
export async function loadVoiceStatus(): Promise<VoiceStatus> {
  const response = await fetch("/api/voice", { headers: headers() });
  if (!response.ok) throw await failure(response);
  return (await response.json()) as VoiceStatus;
}

/** Send one held-button recording. The body is the blob the browser made. */
export async function transcribe(recording: Blob): Promise<Transcript> {
  const response = await fetch("/api/voice/transcribe", {
    method: "POST",
    headers: headers({ "Content-Type": recording.type || "application/octet-stream" }),
    body: recording,
  });
  if (!response.ok) throw await failure(response);
  return (await response.json()) as Transcript;
}

/** Ask for the spoken form of one reply, as a playable WAV blob. */
export async function speak(text: string, speed?: number): Promise<Blob> {
  const response = await fetch("/api/voice/speak", {
    method: "POST",
    headers: headers({ "Content-Type": "application/json" }),
    body: JSON.stringify(speed === undefined ? { text } : { text, speed }),
  });
  if (!response.ok) throw await failure(response);
  return response.blob();
}
