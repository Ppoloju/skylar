import { useCallback, useEffect, useState } from "react";

import { api } from "../api/client";
import type { AuditEvent } from "../api/types";

export function ActivityView() {
  const [events, setEvents] = useState<AuditEvent[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const body = await api<{ events: AuditEvent[] }>("/api/audit?limit=100");
      setEvents(body.events);
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not load the activity log");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <section className="panel" aria-label="Activity">
      <div className="row space">
        <h2>Activity</h2>
        <button type="button" className="secondary" onClick={() => void load()} disabled={loading}>
          Refresh
        </button>
      </div>
      <p className="muted small">
        Every tool call is recorded here. Tool calls arrive with Phase 9, so this list is
        normally empty today.
      </p>
      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}
      {!loading && events.length === 0 && !error ? (
        <p className="muted">No activity recorded yet.</p>
      ) : null}
      {events.length > 0 ? (
        <table>
          <thead>
            <tr>
              <th>When</th>
              <th>Tool</th>
              <th>State</th>
              <th>Decided by</th>
              <th>Run</th>
            </tr>
          </thead>
          <tbody>
            {events.map((event) => (
              <tr key={event.id}>
                <td>{event.created_at.replace("T", " ").slice(0, 19)}</td>
                <td>{event.tool}</td>
                <td>
                  <span className={`pill ${event.state}`}>{event.state}</span>
                </td>
                <td>{event.decided_by || "—"}</td>
                <td className="mono">{event.run_id || "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
    </section>
  );
}
