import { useCallback, useEffect, useState } from "react";

import { api } from "../api/client";
import type { ApprovalList, PendingApproval } from "../api/types";

/**
 * Phase 5.3, wired in Phase 9.4: every tool call waiting for a person, with the
 * time it has left before the server records it as denied.
 *
 * A run holds its own request open while a call waits, so the panel polls rather
 * than needing a second stream. An approval that expires simply stops being
 * listed, and the run that asked for it finishes as denied.
 */
interface Props {
  /** Told how many calls wait, so the avatar can show the approval pose. */
  onPendingChange?: (count: number) => void;
}

export function ApprovalPanel({ onPendingChange }: Props) {
  const [pending, setPending] = useState<PendingApproval[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");

  const load = useCallback(async () => {
    try {
      const body = await api<ApprovalList>("/api/approvals");
      setPending(body.approvals);
      onPendingChange?.(body.approvals.length);
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not load approvals");
    }
  }, [onPendingChange]);

  useEffect(() => {
    void load();
    const timer = window.setInterval(() => void load(), 2000);
    return () => window.clearInterval(timer);
  }, [load]);

  async function decide(id: string, approved: boolean) {
    setBusy(id);
    try {
      await api(`/api/approvals/${encodeURIComponent(id)}/${approved ? "approve" : "deny"}`, {
        method: "POST",
      });
      await load();
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not record the decision");
    } finally {
      setBusy("");
    }
  }

  return (
    <section className="approvals" aria-label="Approvals">
      <h2>Approvals</h2>
      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}
      {pending.length === 0 ? (
        <p className="muted small">
          Nothing is waiting for approval. A tool call that changes something asks here first.
        </p>
      ) : (
        <ul>
          {pending.map((item) => (
            <li key={item.id}>
              <strong>{item.tool}</strong>
              <span className="mono small">{item.summary}</span>
              <span className="muted small">
                expires {new Date(item.expires_at).toLocaleTimeString()}
              </span>
              <div className="row">
                <button
                  type="button"
                  disabled={busy === item.id}
                  onClick={() => void decide(item.id, true)}
                >
                  Approve
                </button>
                <button
                  type="button"
                  className="secondary"
                  disabled={busy === item.id}
                  onClick={() => void decide(item.id, false)}
                >
                  Deny
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
