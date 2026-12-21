import { useEffect, useState } from "react";

import { api } from "../api/client";

interface ScanResult {
  run_id?: string;
  repo?: string;
  finding_count?: number;
  [key: string]: unknown;
}

interface ModuleStatus {
  enabled?: boolean;
  status?: string;
  compatible?: boolean;
  detail?: string;
}

interface ScanRun {
  run_id: string;
  repo: string;
  label?: string | null;
  finding_count: number;
  created_at: string;
}

export function DevPilotView() {
  const [status, setStatus] = useState<ModuleStatus | null>(null);
  const [runs, setRuns] = useState<ScanRun[]>([]);
  const [repo, setRepo] = useState("sample");
  const [label, setLabel] = useState("");
  const [changedOnly, setChangedOnly] = useState(false);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api<ModuleStatus>("/api/modules/m12/health")
      .then(setStatus)
      .catch(() => setStatus({ enabled: false, status: "unavailable" }));
    api<{ runs: ScanRun[] }>("/api/modules/m12/runs")
      .then((data) => setRuns(data.runs))
      .catch(() => setRuns([]));
  }, []);

  async function runScan() {
    setBusy(true);
    setError("");
    try {
      const payload: { repo: string; label?: string; changed_only?: boolean } = { repo };
      if (label.trim()) payload.label = label.trim();
      if (changedOnly) payload.changed_only = true;
      const data = await api<ScanResult>("/api/modules/m12/scan", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setResult(data);
      api<{ runs: ScanRun[] }>("/api/modules/m12/runs")
        .then((history) => setRuns(history.runs))
        .catch(() => undefined);
    } catch (problem) {
      setResult(null);
      setError(problem instanceof Error ? problem.message : "Scan failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel">
      <h2>DevPilot</h2>
      {status ? (
        <p className="status">
          Module: {status.enabled ? status.status || "ok" : "disabled"}
          {status.compatible === false ? " (version mismatch)" : ""}
          {status.detail ? ` - ${status.detail}` : ""}
        </p>
      ) : null}
      <div className="row">
        <input value={repo} onChange={(e) => setRepo(e.target.value)} placeholder="repo" />
        <input value={label} onChange={(e) => setLabel(e.target.value)} placeholder="label" />
        <label>
          <input
            type="checkbox"
            checked={changedOnly}
            onChange={(e) => setChangedOnly(e.target.checked)}
          />
          changed only
        </label>
        <button type="button" onClick={runScan} disabled={busy}>
          {busy ? "Scanning..." : "Scan"}
        </button>
      </div>
      {error ? <p className="error">{error}</p> : null}
      {result ? <pre>{JSON.stringify(result, null, 2)}</pre> : null}
      {runs.length > 0 ? (
        <div>
          <h3>Recent scans</h3>
          <ul>
            {runs.map((run) => (
              <li key={run.run_id}>
                {run.repo} - {run.finding_count} finding(s) - {run.created_at}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </section>
  );
}
