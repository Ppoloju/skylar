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
    </section>
  );
}
