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
  capabilities?: string[];
}

interface ScanRun {
  run_id: string;
  repo: string;
  label?: string | null;
  finding_count: number;
  created_at: string;
}

interface ReportResult {
  run_id: string;
  format: string;
  report: unknown;
  generated_at?: string;
}

function errorMessage(problem: unknown, fallback: string): string {
  return problem instanceof Error ? problem.message : fallback;
}

function ReportBody({ report }: { report: ReportResult }) {
  if (typeof report.report !== "string") {
    return <pre>{JSON.stringify(report.report, null, 2)}</pre>;
  }
  return (
    <div>
      {report.report.split("\n").map((line, index) => {
        if (!line.trim()) return null;
        if (line.startsWith("# ")) return <h4 key={index}>{line.slice(2)}</h4>;
        if (line.startsWith("## ")) return <h5 key={index}>{line.slice(3)}</h5>;
        if (line.startsWith("- ")) return <p key={index}>- {line.slice(2)}</p>;
        return <p key={index}>{line}</p>;
      })}
    </div>
  );
}

function CompareSummary({ compare }: { compare: Record<string, unknown> }) {
  const counts = (compare.counts ?? {}) as Record<string, number>;
  const newByRule = (compare.new_by_rule ?? {}) as Record<string, number>;
  const resolvedByRule = (compare.resolved_by_rule ?? {}) as Record<string, number>;
  return (
    <div>
      <p>
        New: {counts.new ?? 0} Resolved: {counts.resolved ?? 0} Persistent:{" "}
        {counts.persistent ?? 0}
      </p>
      <table>
        <thead>
          <tr>
            <th>Rule</th>
            <th>New</th>
            <th>Resolved</th>
          </tr>
        </thead>
        <tbody>
          {[...new Set([...Object.keys(newByRule), ...Object.keys(resolvedByRule)])].map((rule) => (
            <tr key={rule}>
              <td>{rule}</td>
              <td>{newByRule[rule] ?? 0}</td>
              <td>{resolvedByRule[rule] ?? 0}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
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

  const [reportRunId, setReportRunId] = useState("");
  const [reportFormat, setReportFormat] = useState<"json" | "markdown">("json");
  const [report, setReport] = useState<ReportResult | null>(null);
  const [reportError, setReportError] = useState("");

  const [baseRunId, setBaseRunId] = useState("");
  const [headRunId, setHeadRunId] = useState("");
  const [compare, setCompare] = useState<Record<string, unknown> | null>(null);
  const [compareError, setCompareError] = useState("");

  function loadRuns() {
    api<{ runs: ScanRun[] }>("/api/modules/m12/runs")
      .then((data) => {
        setRuns(data.runs);
        if (data.runs.length > 0) {
          setReportRunId((current) => current || data.runs[0].run_id);
          setBaseRunId((current) => current || data.runs[data.runs.length - 1].run_id);
          setHeadRunId((current) => current || data.runs[0].run_id);
        }
      })
      .catch(() => setRuns([]));
  }

  useEffect(() => {
    api<ModuleStatus>("/api/modules/m12/health")
      .then(setStatus)
      .catch(() => setStatus({ enabled: false, status: "unavailable" }));
    loadRuns();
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
      loadRuns();
    } catch (problem) {
      setResult(null);
      setError(errorMessage(problem, "Scan failed"));
    } finally {
      setBusy(false);
    }
  }

  async function openReport() {
    setReportError("");
    try {
      const data = await api<ReportResult>("/api/modules/m12/report", {
        method: "POST",
        body: JSON.stringify({ run_id: reportRunId, format: reportFormat }),
      });
      setReport(data);
    } catch (problem) {
      setReport(null);
      setReportError(errorMessage(problem, "Report failed"));
    }
  }

  async function runCompare() {
    setCompareError("");
    try {
      const data = await api<Record<string, unknown>>("/api/modules/m12/compare", {
        method: "POST",
        body: JSON.stringify({ base_run_id: baseRunId, head_run_id: headRunId }),
      });
      setCompare(data);
    } catch (problem) {
      setCompare(null);
      setCompareError(errorMessage(problem, "Compare failed"));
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

          <h3>Report</h3>
          <div className="row">
            <select
              aria-label="report run"
              value={reportRunId}
              onChange={(e) => setReportRunId(e.target.value)}
            >
              {runs.map((run) => (
                <option key={run.run_id} value={run.run_id}>
                  {run.repo} - {run.run_id}
                </option>
              ))}
            </select>
            <select
              aria-label="report format"
              value={reportFormat}
              onChange={(e) => setReportFormat(e.target.value as "json" | "markdown")}
            >
              <option value="json">json</option>
              <option value="markdown">markdown</option>
            </select>
            <button type="button" onClick={openReport} disabled={!reportRunId}>
              Open report
            </button>
          </div>
          {reportError ? <p className="error">{reportError}</p> : null}
          {report ? <ReportBody report={report} /> : null}

          <h3>Compare runs</h3>
          <div className="row">
            <select
              aria-label="base run"
              value={baseRunId}
              onChange={(e) => setBaseRunId(e.target.value)}
            >
              {runs.map((run) => (
                <option key={run.run_id} value={run.run_id}>
                  base: {run.repo} - {run.run_id}
                </option>
              ))}
            </select>
            <select
              aria-label="head run"
              value={headRunId}
              onChange={(e) => setHeadRunId(e.target.value)}
            >
              {runs.map((run) => (
                <option key={run.run_id} value={run.run_id}>
                  head: {run.repo} - {run.run_id}
                </option>
              ))}
            </select>
            <button type="button" onClick={runCompare} disabled={!baseRunId || !headRunId}>
              Compare
            </button>
          </div>
          {compareError ? <p className="error">{compareError}</p> : null}
          {compare ? <CompareSummary compare={compare} /> : null}
        </div>
      ) : null}
    </section>
  );
}
