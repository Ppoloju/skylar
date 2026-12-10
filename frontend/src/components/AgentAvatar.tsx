/** Phase 10.11: one small face that says what the agents are doing.
 *
 * The state comes from the board's own poll, not from a second request, so the
 * face and the tables beneath it cannot disagree: a hover or a screen reader
 * hears the same word the pills show.
 */

export type AgentState = "idle" | "working" | "waiting" | "stopped";

const LABELS: Record<AgentState, string> = {
  idle: "Idle",
  working: "Working",
  waiting: "Waiting for you",
  stopped: "Stopped",
};

export function AgentAvatar({ state }: { state: AgentState }) {
  return (
    <div
      className={`agent-avatar ${state}`}
      data-state={state}
      role="img"
      aria-label={`Agent state: ${LABELS[state]}`}
    >
      <span className="eye" aria-hidden="true" />
      <span className="eye" aria-hidden="true" />
      <span className="mouth" aria-hidden="true" />
    </div>
  );
}
