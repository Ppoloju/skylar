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

interface BaselineSuppressed {
  finding_id?: string;
  rule_id?: string;
  severity?: string;
  file_path?: string | null;
  line?: number | null;
  evidence?: string;
}

function baselineFromReport(report: ReportResult): {
  suppressed_count?: number;
  suppressed_findings?: BaselineSuppressed[];
} | null {
  if (typeof report.report !== "object" || report.report === null) return null;
  const baseline = (report.report as Record<string, unknown>).baseline;
  return typeof baseline === "object" && baseline !== null
    ? (baseline as { suppressed_count?: number; suppressed_findings?: BaselineSuppressed[] })
    : null;
}

function BaselineReview({ report }: { report: ReportResult }) {
  const baseline = baselineFromReport(report);
  if (!baseline || !baseline.suppressed_count) return null;
  return (
    <div>
      <h4>Baseline review</h4>
      <p>Suppressed by baseline: {baseline.suppressed_count}</p>
      <table>
        <thead>
          <tr>
            <th>Rule</th>
            <th>Severity</th>
            <th>Location</th>
          </tr>
        </thead>
        <tbody>
          {(baseline.suppressed_findings ?? []).map((item, index) => (
            <tr key={item.finding_id ?? `${item.rule_id}-${index}`}>
              <td>{item.rule_id}</td>
              <td>{item.severity}</td>
              <td>
                {item.file_path ?? ""}
                {item.line ? `:${item.line}` : ""}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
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
  const [baseCommit, setBaseCommit] = useState("");
  const [headCommit, setHeadCommit] = useState("");
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [taskId, setTaskId] = useState("");
  const [progress, setProgress] = useState<{ percent?: number; message?: string } | null>(null);

  const [reportRunId, setReportRunId] = useState("");
  const [reportFormat, setReportFormat] = useState<"json" | "markdown" | "sarif">("json");
  const [report, setReport] = useState<ReportResult | null>(null);
  const [reportError, setReportError] = useState("");

  const [baseRunId, setBaseRunId] = useState("");
  const [headRunId, setHeadRunId] = useState("");
  const [compare, setCompare] = useState<Record<string, unknown> | null>(null);
  const [compareError, setCompareError] = useState("");
  const capabilities = status?.capabilities ?? [];
  const canReport = !capabilities.length || capabilities.includes("repo.report");
  const canCompare = !capabilities.length || capabilities.includes("repo.compare");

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
    setResult(null);
    let currentTask = "";
    try {
      const payload: {
        repo: string;
        label?: string;
        changed_only?: boolean;
        base_commit?: string;
        head_commit?: string;
      } = { repo };
      if (label.trim()) payload.label = label.trim();
      if (changedOnly) payload.changed_only = true;
      if (baseCommit.trim() && headCommit.trim()) {
        payload.base_commit = baseCommit.trim();
        payload.head_commit = headCommit.trim();
      }
      const started = await api<{ task_id?: string; detail?: string }>(
        "/api/modules/m12/scan/start",
        { method: "POST", body: JSON.stringify(payload) },
      );
      currentTask = started.task_id ?? "";
      if (!currentTask) throw new Error(started.detail || "Scan did not start");
      setTaskId(currentTask);
      setProgress({ percent: 0, message: "queued" });
      for (;;) {
        await new Promise((resolve) => setTimeout(resolve, 250));
        const state = await api<{
          status?: string;
          detail?: string;
          output?: ScanResult;
          error?: { message?: string };
          progress?: { percent?: number; message?: string } | null;
        }>(`/api/modules/m12/tasks/${encodeURIComponent(currentTask)}`);
        setProgress(state.progress ?? null);
        if (state.status === "succeeded") {
          setResult(state.output ?? (state as unknown as ScanResult));
          setError("");
          loadRuns();
          return;
        }
        if (state.status === "cancelled") {
          setError("Scan cancelled");
          return;
        }
        if (state.status === "failed") {
          throw new Error(state.error?.message || "Scan failed");
        }
        if (state.status === "unavailable") {
          throw new Error(state.detail || "Scan unavailable");
        }
      }
    } catch (problem) {
      setResult(null);
      setError(errorMessage(problem, "Scan failed"));
    } finally {
      setBusy(false);
      setTaskId("");
      setProgress(null);
    }
  }

  async function cancelScan() {
    if (!taskId) return;
    try {
      const data = await api<{ status?: string; detail?: string }>(
        `/api/modules/m12/tasks/${encodeURIComponent(taskId)}/cancel`,
        { method: "POST" },
      );
      if (data.status === "unavailable") {
        throw new Error(data.detail || "Cancel failed");
      }
    } catch (problem) {
      setError(errorMessage(problem, "Cancel failed"));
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

  function downloadReport() {
    if (!report) return;
    const markdown = report.format === "markdown";
    const sarif = report.format === "sarif";
    const text = markdown
      ? String(report.report ?? "")
      : JSON.stringify(report.report ?? report, null, 2);
    const blob = new Blob([text], {
      type: markdown ? "text/markdown" : sarif ? "application/sarif+json" : "application/json",
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `devpilot-${report.run_id}.${markdown ? "md" : sarif ? "sarif" : "json"}`;
    link.click();
    URL.revokeObjectURL(url);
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
        <input
          value={baseCommit}
          onChange={(e) => setBaseCommit(e.target.value)}
          placeholder="base commit"
        />
        <input
          value={headCommit}
          onChange={(e) => setHeadCommit(e.target.value)}
          placeholder="head commit"
        />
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
        {busy && progress ? (
          <span>
            {progress.percent ?? 0}% {progress.message ?? ""}
          </span>
        ) : null}
        {busy ? (
          <button type="button" onClick={cancelScan} disabled={!taskId}>
            Stop
          </button>
        ) : null}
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

          {canReport ? (
            <>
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
              onChange={(e) =>
                setReportFormat(e.target.value as "json" | "markdown" | "sarif")
              }
            >
              <option value="json">json</option>
              <option value="markdown">markdown</option>
              <option value="sarif">sarif</option>
            </select>
            <button type="button" onClick={openReport} disabled={!reportRunId}>
              Open report
            </button>
              </div>
              {reportError ? <p className="error">{reportError}</p> : null}
              {report ? (
                <>
                  <button type="button" onClick={downloadReport}>
                    Download report
                  </button>
                  <ReportBody report={report} />
                  <BaselineReview report={report} />
                </>
              ) : null}
            </>
          ) : null}

          {canCompare ? (
            <>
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
            </>
          ) : null}
        </div>
      ) : null}
    </section>
  );
}
