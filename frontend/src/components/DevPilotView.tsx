import { useState } from "react";

import { api } from "../api/client";

interface ScanResult {
  run_id?: string;
  repo?: string;
  finding_count?: number;
  [key: string]: unknown;
}

export function DevPilotView() {
  const [repo, setRepo] = useState("sample");
  const [label, setLabel] = useState("");
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const [baseRunId, setBaseRunId] = useState("");
  const [headRunId, setHeadRunId] = useState("");
  const [compareResult, setCompareResult] = useState<ScanResult | null>(null);
  const [compareError, setCompareError] = useState("");
  const [compareBusy, setCompareBusy] = useState(false);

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

  async function runCompare() {
    setCompareBusy(true);
    setCompareError("");
    try {
      const data = await api<ScanResult>("/api/modules/m12/compare", {
        method: "POST",
        body: JSON.stringify({ base_run_id: baseRunId, head_run_id: headRunId }),
      });
      setCompareResult(data);
    } catch (problem) {
      setCompareResult(null);
      setCompareError(problem instanceof Error ? problem.message : "Compare failed");
    } finally {
      setCompareBusy(false);
    }
  }

  return (
    <section className="panel">
      <h2>DevPilot</h2>
      <div className="row">
        <input value={repo} onChange={(e) => setRepo(e.target.value)} placeholder="repo" />
        <input value={label} onChange={(e) => setLabel(e.target.value)} placeholder="label" />
        <button type="button" onClick={runScan} disabled={busy}>
          {busy ? "Scanning..." : "Scan"}
        </button>
      </div>
      {error ? <p className="error">{error}</p> : null}
      {result ? <pre>{JSON.stringify(result, null, 2)}</pre> : null}

      <h3>Compare runs</h3>
      <div className="row">
        <input
          value={baseRunId}
          onChange={(e) => setBaseRunId(e.target.value)}
          placeholder="base run id"
        />
        <input
          value={headRunId}
          onChange={(e) => setHeadRunId(e.target.value)}
          placeholder="head run id"
        />
        <button type="button" onClick={runCompare} disabled={compareBusy}>
          {compareBusy ? "Comparing..." : "Compare"}
        </button>
      </div>
      {compareError ? <p className="error">{compareError}</p> : null}
      {compareResult ? <pre>{JSON.stringify(compareResult, null, 2)}</pre> : null}
    </section>
  );
}
