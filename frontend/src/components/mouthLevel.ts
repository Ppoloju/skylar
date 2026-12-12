/**
 * Phase 6B: the loudness that opens the avatar's mouth while a reply plays.
 *
 * The analyser taps the same audio element that reaches the speakers, so the
 * mouth follows the voice you hear and nothing extra is fetched. Where Web
 * Audio is missing (jsdom, old browsers) this is a no-op and the mouth stays
 * closed but present.
 */

const SILENCE = 0;

export function trackMouthLevel(
  element: HTMLAudioElement,
  onLevel: (level: number) => void,
): () => void {
  const AudioContextClass = globalThis.AudioContext;
  if (typeof AudioContextClass === "undefined") return () => undefined;

  let context: AudioContext;
  try {
    context = new AudioContextClass();
  } catch {
    return () => undefined;
  }

  const source = context.createMediaElementSource(element);
  const analyser = context.createAnalyser();
  analyser.fftSize = 256;
  source.connect(analyser);
  analyser.connect(context.destination);

  const samples = new Uint8Array(analyser.fftSize);
  let frame = 0;
  let stopped = false;

  const tick = () => {
    if (stopped) return;
    analyser.getByteTimeDomainData(samples);
    let squares = 0;
    for (const sample of samples) {
      const offset = (sample - 128) / 128;
      squares += offset * offset;
    }
    // The root mean square is small for speech; the factor lifts it into 0..1.
    onLevel(Math.min(1, Math.sqrt(squares / samples.length) * 3));
    frame = requestAnimationFrame(tick);
  };
  frame = requestAnimationFrame(tick);

  return () => {
    stopped = true;
    cancelAnimationFrame(frame);
    onLevel(SILENCE);
    void context.close();
  };
}
