/**
 * Phase 6B.10: a test-only page that feeds real audio to `trackMouthLevel`.
 *
 * It builds a WAV in the browser, plays it through an `<audio>` element and
 * writes the level the analyser reports onto `#mouth`, so a Playwright test can
 * check the analyser path itself instead of a hand-made level.
 */
import { trackMouthLevel } from "../src/components/mouthLevel";

const root = document.querySelector<HTMLElement>("#mouth");
const toneButton = document.querySelector<HTMLButtonElement>("#tone");
const silenceButton = document.querySelector<HTMLButtonElement>("#silence");
if (!root || !toneButton || !silenceButton) throw new Error("the harness needs its elements");
const mouth = root;

/** A mono 16-bit PCM WAV at the given peak amplitude, as a data URL. */
function wav(amplitude: number, seconds = 1, rate = 44100): string {
  const count = Math.floor(rate * seconds);
  const buffer = new ArrayBuffer(44 + count * 2);
  const view = new DataView(buffer);
  const text = (offset: number, value: string) => {
    for (let index = 0; index < value.length; index += 1) {
      view.setUint8(offset + index, value.charCodeAt(index));
    }
  };
  text(0, "RIFF");
  view.setUint32(4, 36 + count * 2, true);
  text(8, "WAVEfmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true); // PCM
  view.setUint16(22, 1, true); // one channel
  view.setUint32(24, rate, true);
  view.setUint32(28, rate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  text(36, "data");
  view.setUint32(40, count * 2, true);
  for (let index = 0; index < count; index += 1) {
    const wave = Math.sin((index / rate) * 440 * 2 * Math.PI) * amplitude;
    view.setInt16(44 + index * 2, Math.round(wave * 32767), true);
  }
  let binary = "";
  for (const byte of new Uint8Array(buffer)) binary += String.fromCharCode(byte);
  return `data:audio/wav;base64,${btoa(binary)}`;
}

let playing: HTMLAudioElement | null = null;
let stopMouth: (() => void) | null = null;

async function run(amplitude: number, seconds = 1): Promise<void> {
  stopMouth?.();
  stopMouth = null;
  playing?.pause();
  mouth.dataset.level = "";
  mouth.dataset.peak = "";
  mouth.dataset.frames = "0";

  const element = new Audio(wav(amplitude, seconds));
  playing = element;
  let peak = 0;
  let frames = 0;
  const stop = trackMouthLevel(element, (level) => {
    frames += 1;
    peak = Math.max(peak, level);
    mouth.dataset.level = level.toFixed(4);
    mouth.dataset.peak = peak.toFixed(4);
    mouth.dataset.frames = String(frames);
  });
  stopMouth = stop;
  element.onended = () => {
    // Closing the analyser puts the level back to zero, so the mouth shuts.
    stop();
    if (stopMouth === stop) stopMouth = null;
    if (playing === element) playing = null;
  };
  await element.play();
}

toneButton.addEventListener("click", () => void run(0.5, 3));
silenceButton.addEventListener("click", () => void run(0));
