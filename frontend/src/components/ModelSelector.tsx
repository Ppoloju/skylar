import { useCallback, useEffect, useState } from "react";

import { api } from "../api/client";
import type { ModelChoice, ModelsResponse, SettingsSnapshot } from "../api/types";

interface Props {
  onChanged: (snapshot: SettingsSnapshot) => void;
}

/**
 * The selector offers only models that can answer right now. A cloud model
 * disappears when the budget is spent, so the page cannot select one by accident.
 */
export function ModelSelector({ onChanged }: Props) {
  const [models, setModels] = useState<ModelChoice[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      const body = await api<ModelsResponse>("/api/models");
      setModels(body.models);
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not load the models");
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const current = models.find((model) => model.selected);

  async function choose(choice: string) {
    const model = models.find((row) => `${row.provider}:${row.id}` === choice);
    if (model === undefined || busy) return;
    setBusy(true);
    try {
      const snapshot = await api<SettingsSnapshot>("/api/settings", {
        method: "PUT",
        body: JSON.stringify({ provider: model.provider, model: model.id }),
      });
      onChanged(snapshot);
      await load();
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not switch the model");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="model-selector">
      <label htmlFor="model">Model</label>
      <select
        id="model"
        value={current ? `${current.provider}:${current.id}` : ""}
        onChange={(event) => void choose(event.target.value)}
        disabled={busy || models.length === 0}
      >
        {current === undefined ? <option value="">No model available</option> : null}
        {models.map((model) => (
          <option key={`${model.provider}:${model.id}`} value={`${model.provider}:${model.id}`}>
            {model.id} {model.local ? "" : "(cloud)"}
          </option>
        ))}
      </select>
      {error ? <span className="error small">{error}</span> : null}
    </div>
  );
}
