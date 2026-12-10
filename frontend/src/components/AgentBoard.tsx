import { useCallback, useEffect, useMemo, useState } from "react";

import { api } from "../api/client";
import type {
  AgentRun,
  AgentTask,
  ApprovalList,
  MemoryEntry,
  MemoryList,
  PendingApproval,
  RunLimits,
  RunList,
  TaskList,
} from "../api/types";
import { AgentAvatar } from "./AgentAvatar";
import type { AgentState } from "./AgentAvatar";

/** How often the board reads the board. A held write is answered within a poll. */
const POLL_MS = 2000;

const ACTIVE = new Set(["running", "waiting_approval"]);
const STOPPED = new Set(["stopped", "failed", "budget_stopped"]);

const STATE_LINES: Record<AgentState, string> = {
  idle: "No agent is working. Ask in Chat and the coordinator will route the work.",
  working: "An agent is working on a task right now.",
  waiting: "A tool call is waiting for your answer.",
  stopped: "The last run did not finish. Its reason is on the run row below.",
};

function money(cost: number): string {
  return cost > 0 ? `$${cost.toFixed(4)}` : "free";
}

function tools(toolCalls: Record<string, number>): string {
  const parts = Object.entries(toolCalls).map(([name, count]) => `${name} ×${count}`);
  return parts.length > 0 ? parts.join(", ") : "—";
}

function clock(iso: string): string {
  return iso ? iso.replace("T", " ").slice(11, 19) : "—";
}

function room(limits: RunLimits): string {
  const { limits: caps, used } = limits;
  return (
    `${used.running} of ${caps.max_concurrent} runs at once · ` +
    `${used.runs} of ${caps.max_runs_per_day} runs today · ` +
    `${used.tokens} of ${caps.max_tokens_per_day} tokens today`
  );
}

/**
 * Phase 10.11: the work the agents did, what it cost, and what is waiting.
 *
 * One poll fills every table, so the avatar, the limits and the rows come from a
 * single snapshot. Stop is per run and ends a held approval at once; a run that
 * already finished answers `stopped: false` and the next poll removes the button.
 */
export function AgentBoard() {
  const [tasks, setTasks] = useState<AgentTask[]>([]);
  const [runs, setRuns] = useState<AgentRun[]>([]);
  const [limits, setLimits] = useState<RunLimits | null>(null);
  const [proposals, setProposals] = useState<MemoryEntry[]>([]);
  const [pending, setPending] = useState<PendingApproval[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    try {
      const [taskBody, runBody, limitBody, proposalBody, approvalBody] = await Promise.all([
        api<TaskList>("/api/tasks?limit=50"),
        api<RunList>("/api/runs?limit=50"),
        api<RunLimits>("/api/runs/limits"),
        api<MemoryList>("/api/memories?status=proposed"),
        api<ApprovalList>("/api/approvals"),
      ]);
      setTasks(taskBody.tasks);
      setRuns(runBody.runs);
      setLimits(limitBody);
      setProposals(proposalBody.memories);
      setPending(approvalBody.approvals);
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not load the agents");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
    const timer = window.setInterval(() => void load(), POLL_MS);
    return () => window.clearInterval(timer);
  }, [load]);

  const state = useMemo<AgentState>(() => {
    if (pending.length > 0) return "waiting";
    if (runs.some((run) => ACTIVE.has(run.status))) return "working";
    if (runs.length > 0 && STOPPED.has(runs[0].status)) return "stopped";
    return "idle";
  }, [pending, runs]);

  async function act(key: string, run: () => Promise<unknown>) {
    setBusy(key);
    try {
      await run();
      setError("");
      await load();
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "that did not work");
    } finally {
      setBusy("");
    }
  }

  async function stop(run: AgentRun) {
    await act(run.id, async () => {
      await api(`/api/runs/${encodeURIComponent(run.id)}/stop`, { method: "POST" });
    });
  }

  async function decide(approval: PendingApproval, approved: boolean) {
    await act(approval.id, async () => {
      await api(
        `/api/approvals/${encodeURIComponent(approval.id)}/${approved ? "approve" : "deny"}`,
        { method: "POST" },
      );
    });
  }

  async function review(memory: MemoryEntry, decision: "approve" | "reject") {
    await act(memory.id, async () => {
      await api(`/api/memories/${encodeURIComponent(memory.id)}/${decision}`, {
        method: "POST",
      });
    });
  }

  return (
    <section className="panel" aria-label="Agents">
      <div className="row space">
        <div className="row">
          <AgentAvatar state={state} />
          <div>
            <h2>Agents</h2>
            <p className="muted small">{STATE_LINES[state]}</p>
          </div>
        </div>
        <button type="button" className="secondary" onClick={() => void load()} disabled={loading}>
          Refresh
        </button>
      </div>

      {limits ? (
        <p className="muted small">{room(limits)}</p>
      ) : null}

      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}

      <h3>Waiting for you</h3>
      {pending.length === 0 && proposals.length === 0 ? (
        <p className="muted small">
          Nothing needs a decision. A write asks here before it runs; a shared memory waits
          here before another agent may use it.
        </p>
      ) : null}
      {pending.length > 0 ? (
        <ul className="agent-waiting">
          {pending.map((approval) => (
            <li key={approval.id}>
              <strong>{approval.tool}</strong> <span className="mono small">{approval.summary}</span>
              <span className="muted small">
                expires {new Date(approval.expires_at).toLocaleTimeString()}
              </span>
              <div className="row">
                <button
                  type="button"
                  disabled={busy === approval.id}
                  onClick={() => void decide(approval, true)}
                >
                  Approve
                </button>
                <button
                  type="button"
                  className="secondary"
                  disabled={busy === approval.id}
                  onClick={() => void decide(approval, false)}
                >
                  Deny
                </button>
              </div>
            </li>
          ))}
        </ul>
      ) : null}
      {proposals.length > 0 ? (
        <ul className="agent-waiting">
          {proposals.map((memory) => (
            <li key={memory.id}>
              <span className="mono small">{memory.scope}</span> {memory.text}
              <span className="muted small">{memory.source}</span>
              <div className="row">
                <button
                  type="button"
                  disabled={busy === memory.id}
                  onClick={() => void review(memory, "approve")}
                >
                  Approve
                </button>
                <button
                  type="button"
                  className="secondary"
                  disabled={busy === memory.id}
                  onClick={() => void review(memory, "reject")}
                >
                  Reject
                </button>
              </div>
            </li>
          ))}
        </ul>
      ) : null}

      <h3>Current runs</h3>
      {runs.length === 0 ? (
        <p className="muted small">No run yet. One request in Chat makes one task and one run.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Agent</th>
              <th>Status</th>
              <th>Steps</th>
              <th>Turns</th>
              <th>Tokens</th>
              <th>Cost</th>
              <th>Tools</th>
              <th>Started</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {runs.map((run) => (
              <tr key={run.id}>
                <td>{run.agent}</td>
                <td>
                  <span className={`pill ${run.status}`}>{run.status}</span>
                </td>
                <td>{run.steps}</td>
                <td>{run.turns}</td>
                <td>{run.total_tokens}</td>
                <td>{money(run.cost_usd)}</td>
                <td className="mono">{tools(run.tools)}</td>
                <td className="mono">{clock(run.started_at)}</td>
                <td>
                  {ACTIVE.has(run.status) ? (
                    <button
                      type="button"
                      className="danger"
                      disabled={busy === run.id}
                      onClick={() => void stop(run)}
                    >
                      Stop
                    </button>
                  ) : (
                    "—"
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      <h3>Task board</h3>
      {tasks.length === 0 ? (
        <p className="muted small">The board is empty.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Task</th>
              <th>Agent</th>
              <th>Status</th>
              <th>Asked by</th>
              <th>Run</th>
              <th>Result</th>
            </tr>
          </thead>
          <tbody>
            {tasks.map((task) => (
              <tr key={task.id}>
                <td>{task.title}</td>
                <td>{task.assigned_agent}</td>
                <td>
                  <span className={`pill ${task.status}`}>{task.status}</span>
                </td>
                <td>{task.created_by}</td>
                <td className="mono">{task.checked_out_by_run || "—"}</td>
                <td>{task.result_summary || "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
