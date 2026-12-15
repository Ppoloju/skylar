import { useCallback, useEffect, useState } from "react";

import { api } from "../api/client";
import type { SettingsSnapshot } from "../api/types";
import { ModelSelector } from "./ModelSelector";

interface Props {
  onModelChanged: () => void;
}

export function SettingsView({ onModelChanged }: Props) {
  const [snapshot, setSnapshot] = useState<SettingsSnapshot | null>(null);
  const [error, setError] = useState("");
  const [deleteText, setDeleteText] = useState("");
  const [deleteMessage, setDeleteMessage] = useState("");
  const [halted, setHalted] = useState(false);
  const [killMessage, setKillMessage] = useState("");

  const load = useCallback(async () => {
    try {
      setSnapshot(await api<SettingsSnapshot>("/api/settings"));
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not load the settings");
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  async function exportAll() {
    try {
      const body = await api<unknown>("/api/export");
      const blob = new Blob([JSON.stringify(body, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "skylar-all.json";
      link.click();
      URL.revokeObjectURL(url);
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not export data");
    }
  }

  async function setKillSwitch(on: boolean) {
    try {
      const res = on
        ? await api<{ halted: boolean; stopped: number }>("/api/kill-switch", { method: "POST" })
        : await api<{ halted: boolean }>("/api/kill-switch", { method: "DELETE" });
      setHalted(res.halted);
      setKillMessage(
        res.halted
          ? `Kill switch on. Stopped ${(res as { stopped?: number }).stopped ?? 0} run(s).`
          : "Kill switch off.",
      );
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not change the kill switch");
    }
  }

  async function deleteAllData() {
    try {
      const res = await api<{ deleted: Record<string, number>; total: number }>(
        "/api/data?confirm=delete-everything",
        { method: "DELETE" },
      );
      setDeleteMessage(`Deleted ${res.total} rows.`);
      setDeleteText("");
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not delete data");
      setDeleteMessage("");
    }
  }

  return (
    <section className="panel" aria-label="Settings">
      <h2>Settings</h2>
      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}
      {snapshot ? (
        <dl className="facts">
          <dt>Answering now</dt>
          <dd>
            {snapshot.model} <span className="muted">on {snapshot.provider}</span>
          </dd>
          <dt>Routing mode</dt>
          <dd>{snapshot.llm_mode}</dd>
          <dt>Environment default</dt>
          <dd>
            {snapshot.default.model} <span className="muted">on {snapshot.default.provider}</span>
          </dd>
        </dl>
      ) : null}

      <ModelSelector
        onChanged={(next) => {
          setSnapshot(next);
          onModelChanged();
        }}
      />

      <h3>Permissions</h3>
      <p className="muted small">
        Deny by default: reads run automatically, writes, external calls and destructive
        actions ask first, and an unlisted tool is refused. The policy editor arrives with
        Phase 9.
      </p>

      <h3>Voice</h3>
      <fieldset disabled>
        <label htmlFor="voice">Voice</label>
        <select id="voice" defaultValue="piper">
          <option value="piper">Piper (Phase 6)</option>
        </select>
        <p className="muted small">Speech in and out arrives with Phase 6.</p>
      </fieldset>

      <h3>Kill switch</h3>
      <p className="muted small">
        Stops every running agent and blocks new chat, agents and microphone work.
      </p>
      <div className="row">
        {halted ? (
          <button type="button" className="secondary" onClick={() => void setKillSwitch(false)}>
            Release kill switch
          </button>
        ) : (
          <button type="button" className="secondary" onClick={() => void setKillSwitch(true)}>
            Stop everything
          </button>
        )}
      </div>
      {killMessage ? <p className="muted small">{killMessage}</p> : null}

      <h3>Your data</h3>
      <p className="muted small">
        Export all stored data as one JSON file, or delete everything from this app.
      </p>
      <div className="row">
        <button type="button" className="secondary" onClick={() => void exportAll()}>
          Export all data (JSON)
        </button>
      </div>
      <p className="muted small">
        Delete everything removes all conversations, memories, documents, tasks, runs, and audit events.
        Type delete-everything to confirm.
      </p>
      <div className="row">
        <input
          aria-label="Type delete-everything to confirm"
          placeholder="delete-everything"
          value={deleteText}
          onChange={(event) => setDeleteText(event.target.value)}
        />
        <button
          type="button"
          className="secondary"
          disabled={deleteText !== "delete-everything"}
          onClick={() => void deleteAllData()}
        >
          Delete everything
        </button>
      </div>
      {deleteMessage ? <p className="muted small">{deleteMessage}</p> : null}
    </section>
  );
}
