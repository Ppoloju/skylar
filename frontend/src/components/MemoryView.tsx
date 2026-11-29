import { useCallback, useEffect, useState } from "react";

import { api } from "../api/client";
import type { MemoryCreateRequest, MemoryEntry, MemoryList } from "../api/types";

const SCOPES = ["user", "shared"];
const STATUSES = ["all", "proposed", "active", "archived"] as const;

export function MemoryView() {
  const [memories, setMemories] = useState<MemoryEntry[]>([]);
  const [status, setStatus] = useState<string>("all");
  const [query, setQuery] = useState("");
  const [draft, setDraft] = useState("");
  const [scope, setScope] = useState("user");
  const [editing, setEditing] = useState<{ id: string; text: string } | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (status !== "all") params.set("status", status);
    if (query.trim()) params.set("q", query.trim());
    try {
      const suffix = params.size > 0 ? `?${params.toString()}` : "";
      const body = await api<MemoryList>(`/api/memories${suffix}`);
      setMemories(body.memories);
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not load memories");
    } finally {
      setLoading(false);
    }
  }, [status, query]);

  useEffect(() => {
    void load();
  }, [load]);

  async function act(run: () => Promise<unknown>) {
    try {
      await run();
      setError("");
      await load();
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "that did not work");
    }
  }

  async function save() {
    const text = draft.trim();
    if (!text) return;
    const body: MemoryCreateRequest = { text, scope };
    await act(async () => {
      await api("/api/memories", { method: "POST", body: JSON.stringify(body) });
      setDraft("");
    });
  }

  async function saveEdit() {
    if (!editing) return;
    const text = editing.text.trim();
    if (!text) return;
    const target = editing.id;
    await act(async () => {
      await api(`/api/memories/${target}`, {
        method: "PUT",
        body: JSON.stringify({ text }),
      });
      setEditing(null);
    });
  }

  async function review(id: string, decision: "approve" | "reject") {
    await act(async () => {
      await api(`/api/memories/${id}/${decision}`, { method: "POST" });
    });
  }

  async function remove(id: string) {
    await act(async () => {
      await api(`/api/memories/${id}`, { method: "DELETE" });
    });
  }

  async function download() {
    try {
      const body = await api<unknown>("/api/memories/export");
      const blob = new Blob([JSON.stringify(body, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "skylar-memories.json";
      link.click();
      URL.revokeObjectURL(url);
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not export memories");
    }
  }

  return (
    <section className="panel" aria-label="Memory">
      <div className="row space">
        <h2>Memory</h2>
        <button type="button" className="secondary" onClick={() => void download()}>
          Export JSON
        </button>
      </div>
      <p className="muted small">
        Facts chat is allowed to remember. A shared memory waits here until you accept it,
        and a deleted one never reaches a prompt again.
      </p>

      <form
        className="memory-add"
        onSubmit={(event) => {
          event.preventDefault();
          void save();
        }}
      >
        <input
          aria-label="New memory"
          placeholder="The user prefers green tea"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
        />
        <select aria-label="Scope" value={scope} onChange={(event) => setScope(event.target.value)}>
          {SCOPES.map((option) => (
            <option key={option} value={option}>
              {option}
            </option>
          ))}
        </select>
        <button type="submit" disabled={!draft.trim()}>
          Save
        </button>
      </form>

      <div className="row space memory-filters">
        <input
          aria-label="Search memories"
          placeholder="Search text"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
        <select
          aria-label="Status filter"
          value={status}
          onChange={(event) => setStatus(event.target.value)}
        >
          {STATUSES.map((option) => (
            <option key={option} value={option}>
              {option === "all" ? "All statuses" : option}
            </option>
          ))}
        </select>
      </div>

      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}
      {!loading && memories.length === 0 && !error ? (
        <p className="muted">No memories yet. Say “remember that …” in chat, or add one above.</p>
      ) : null}

      {memories.length > 0 ? (
        <table>
          <thead>
            <tr>
              <th>Memory</th>
              <th>Scope</th>
              <th>Status</th>
              <th>Source</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {memories.map((memory) => (
              <tr key={memory.id}>
                <td>
                  {editing?.id === memory.id ? (
                    <input
                      aria-label="Edit memory"
                      value={editing.text}
                      onChange={(event) =>
                        setEditing({ id: memory.id, text: event.target.value })
                      }
                    />
                  ) : (
                    memory.text
                  )}
                </td>
                <td className="mono">{memory.scope}</td>
                <td>
                  <span className={`pill ${memory.status}`}>{memory.status}</span>
                  {memory.untrusted ? <span className="pill">untrusted</span> : null}
                </td>
                <td className="mono">{memory.source}</td>
                <td>
                  <div className="row">
                    {editing?.id === memory.id ? (
                      <>
                        <button type="button" onClick={() => void saveEdit()}>
                          Save
                        </button>
                        <button
                          type="button"
                          className="secondary"
                          onClick={() => setEditing(null)}
                        >
                          Cancel
                        </button>
                      </>
                    ) : (
                      <button
                        type="button"
                        className="secondary"
                        onClick={() => setEditing({ id: memory.id, text: memory.text })}
                      >
                        Edit
                      </button>
                    )}
                    {memory.status === "proposed" ? (
                      <>
                        <button type="button" onClick={() => void review(memory.id, "approve")}>
                          Approve
                        </button>
                        <button
                          type="button"
                          className="secondary"
                          onClick={() => void review(memory.id, "reject")}
                        >
                          Reject
                        </button>
                      </>
                    ) : null}
                    <button type="button" className="danger" onClick={() => void remove(memory.id)}>
                      Delete
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
    </section>
  );
}
