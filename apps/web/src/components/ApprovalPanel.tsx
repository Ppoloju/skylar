import type { PendingApproval } from "../api/types";

interface Props {
  pending: PendingApproval[];
}

/**
 * Phase 5.3. The panel is deliberately empty until Phase 9 adds the approval
 * endpoints: there is nothing to approve yet, and a fake queue would be worse
 * than an honest empty state.
 */
export function ApprovalPanel({ pending }: Props) {
  return (
    <section className="approvals" aria-label="Approvals">
      <h2>Approvals</h2>
      {pending.length === 0 ? (
        <p className="muted small">
          Nothing is waiting for approval. Tool approvals arrive with Phase 9.
        </p>
      ) : (
        <ul>
          {pending.map((item) => (
            <li key={item.id}>
              <strong>{item.tool}</strong>
              <span>{item.summary}</span>
              <div className="row">
                <button type="button">Approve</button>
                <button type="button" className="secondary">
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
