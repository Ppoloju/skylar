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

export function DevPilotView() {
  const [status, setStatus] = useState<ModuleStatus | null>(null);
  const [repo, setRepo] = useState("sample");
  const [label, setLabel] = useState("");
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api<ModuleStatus>("/api/modules/m12/health")
      .then(setStatus)
      .catch(() => setStatus({ enabled: false, status: "unavailable" }));
  }, []);

  async function runScan() {
    setBusy(true);
    setError("");
    try {
      const payload: { repo: string; label?: string } = { repo };
      if (label.trim()) payload.label = label.trim();
      const data = await api<ScanResult>("/api/modules/m12/scan", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setResult(data);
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
        <button type="button" onClick={runScan} disabled={busy}>
          {busy ? "Scanning..." : "Scan"}
        </button>
      </div>
      {error ? <p className="error">{error}</p> : null}
      {result ? <pre>{JSON.stringify(result, null, 2)}</pre> : null}
    </section>
  );
}
