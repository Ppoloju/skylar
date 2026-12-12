/**
 * Phase 6B: Sky, the status avatar.
 *
 * Sky is a status display, not a claim of feelings: every pose names what the
 * app is doing, and the word next to it says the same thing in plain text.
 * The art is drawn here in code so the page works now; a Figma export replaces
 * this one file's shapes and keeps the `state` and `mouthLevel` contract.
 */

export type SkylarState =
  | "idle"
  | "listening"
  | "thinking"
  | "speaking"
  | "approval"
  | "sorry";

const LABELS: Record<SkylarState, string> = {
  idle: "Idle",
  listening: "Listening",
  thinking: "Thinking",
  speaking: "Speaking",
  approval: "Needs approval",
  sorry: "Sorry",
};

// A pose is a status, so the spoken form is a sentence and never a claim of feeling.
const PHRASES: Record<SkylarState, string> = {
  idle: "Sky is idle",
  listening: "Sky is listening",
  thinking: "Sky is thinking",
  speaking: "Sky is speaking",
  approval: "Sky needs your approval",
  sorry: "Sky shows an error",
};

interface Props {
  state: SkylarState;
  /** Speech loudness, 0 to 1. Only the speaking pose uses it. */
  mouthLevel?: number;
}

export function SkylarAvatar({ state, mouthLevel = 0 }: Props) {
  const level = Math.max(0, Math.min(1, mouthLevel));
  return (
    <div className="skylar-avatar" data-pose={state}>
      <svg
        className={`sky ${state}`}
        viewBox="0 0 64 64"
        role="img"
        aria-label={PHRASES[state]}
      >
        <g className="float">
          <ellipse className="halo" cx="32" cy="10" rx="10" ry="2.6" />
          {state === "listening" || state === "approval" ? (
            <circle className="pulse" cx="32" cy="32" r="26" />
          ) : null}
          <g className="body">
            <circle cx="21" cy="30" r="11" />
            <circle cx="32" cy="25" r="13" />
            <circle cx="43" cy="30" r="11" />
            <rect x="14" y="28" width="36" height="16" rx="8" />
          </g>
          <ellipse className="highlight" cx="26" cy="19" rx="4.5" ry="2.6" />
          <g className="eyes">
            <g className="eye eye-l">
              <ellipse cx="25" cy="31" rx="2.6" ry="3.5" />
              <circle className="glint" cx="24" cy="29.8" r="0.9" />
            </g>
            <g className="eye eye-r">
              <ellipse cx="39" cy="31" rx="2.6" ry="3.5" />
              <circle className="glint" cx="38" cy="29.8" r="0.9" />
            </g>
          </g>
          <g className="brows">
            <rect className="brow brow-l" x="21.5" y="24.5" width="7" height="1.6" rx="0.8" />
            <rect className="brow brow-r" x="35.5" y="24.5" width="7" height="1.6" rx="0.8" />
          </g>
          <g className="cheeks">
            <circle className="cheek" cx="18.5" cy="36.5" r="2.4" />
            <circle className="cheek" cx="45.5" cy="36.5" r="2.4" />
          </g>
          {state === "speaking" ? (
            <ellipse
              className="mouth-open"
              cx="32"
              cy="38.5"
              rx="2.5"
              ry={0.9 + level * 3.4}
            />
          ) : null}
          {state === "listening" || state === "approval" ? (
            <ellipse className="mouth-open" cx="32" cy="38.5" rx="2" ry="1.4" />
          ) : null}
          {state === "sorry" ? <path className="mouth-line" d="M29 39q3 -2.2 6 0" /> : null}
          {state === "idle" ? <path className="mouth-line" d="M29 38q3 2.2 6 0" /> : null}
          {state === "thinking" ? (
            <path className="mouth-line" d="M30 38.6q2 -0.9 4 0.6" />
          ) : null}
        </g>
      </svg>
      <span className="avatar-label">{LABELS[state]}</span>
    </div>
  );
}
