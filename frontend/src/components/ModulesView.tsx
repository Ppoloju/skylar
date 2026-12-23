import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";

import { api } from "../api/client";
import type {
  AuditEvent,
  ModuleToken,
  ModuleTokenAction,
  ModuleTokenActionResponse,
  ModuleTokenAuditResponse,
  ModuleTokenList,
} from "../api/types";

interface ModuleHealth {
  enabled?: boolean;
  status?: string;
  compatible?: boolean;
  detail?: string;
  health?: { status?: string; version?: string };
  capabilities?: string[];
}

const MODULES = [
  { id: "m12", name: "M12 DevPilot" },
  { id: "llm", name: "E03 LLM" },
];

function errorMessage(problem: unknown, fallback: string): string {
  return problem instanceof Error ? problem.message : fallback;
}

function when(value: string): string {
  return value ? value.replace("T", " ").slice(0, 19) : "—";
}

export function ModulesView() {
  const [modules, setModules] = useState<Record<string, ModuleHealth>>({});
  const [tokens, setTokens] = useState<ModuleToken[]>([]);
  const [audit, setAudit] = useState<AuditEvent[]>([]);
  const [moduleId, setModuleId] = useState("m12");
  const [label, setLabel] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [loadingTokens, setLoadingTokens] = useState(true);
  const [busy, setBusy] = useState(false);

  const loadHealth = useCallback(async () => {
    const rows = await Promise.all(
      MODULES.map(async (item) => {
        try {
          const data = await api<ModuleHealth>(`/api/modules/${item.id}/health`);
          return [item.id, data] as const;
        } catch {
          return [item.id, { enabled: false, status: "unreachable" }] as const;
        }
      }),
    );
    setModules(Object.fromEntries(rows));
  }, []);

  const loadTokens = useCallback(async () => {
    setLoadingTokens(true);
    try {
      const listing = await api<ModuleTokenList>("/api/modules/tokens");
      const auditBody = await api<ModuleTokenAuditResponse>(
        "/api/modules/tokens/audit?limit=50",
      );
      setTokens(listing.module_tokens ?? []);
      setAudit(auditBody.events ?? []);
      setError("");
    } catch (problem) {
      setError(errorMessage(problem, "could not load module tokens"));
    } finally {
      setLoadingTokens(false);
    }
  }, []);

  const refresh = useCallback(async () => {
    await Promise.all([loadHealth(), loadTokens()]);
  }, [loadHealth, loadTokens]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  async function rotateToken(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const cleanLabel = label.trim();
    if (!cleanLabel) {
      setError("Enter a token label first.");
      return;
    }
    setBusy(true);
    setMessage("");
    setError("");
    try {
      const payload: ModuleTokenAction = { module_id: moduleId, label: cleanLabel };
      const body = await api<ModuleTokenActionResponse>("/api/modules/tokens/rotate", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setLabel("");
      setMessage(
        `Rotated ${body.module_token.module_id}:${body.module_token.label}. ` +
          "The plain token stays in the protected runtime file and is not shown here.",
      );
      await loadTokens();
    } catch (problem) {
      setError(errorMessage(problem, "could not rotate the module token"));
    } finally {
      setBusy(false);
    }
  }

  async function revokeToken(token: ModuleToken) {
    setBusy(true);
    setMessage("");
    setError("");
    try {
      const payload: ModuleTokenAction = {
        module_id: token.module_id,
        label: token.label,
      };
      await api<ModuleTokenActionResponse>("/api/modules/tokens/revoke", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setMessage(`Revoked ${token.module_id}:${token.label}.`);
      await loadTokens();
    } catch (problem) {
      setError(errorMessage(problem, "could not revoke the module token"));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel" aria-label="Modules">
      <div className="row space">
        <h2>Modules</h2>
        <button
          type="button"
          className="secondary"
          onClick={() => void refresh()}
          disabled={busy || loadingTokens}
        >
          Refresh
        </button>
      </div>
      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}
      <table>
        <thead>
          <tr>
            <th>Module</th>
            <th>Status</th>
            <th>Version</th>
            <th>Capabilities</th>
          </tr>
        </thead>
        <tbody>
          {MODULES.map((item) => {
            const data = modules[item.id];
            const state = data
              ? data.enabled
                ? data.status || "ok"
                : data.status || "disabled"
              : "loading";
            return (
              <tr key={item.id}>
                <td>{item.name}</td>
                <td>
                  {state}
                  {data?.compatible === false ? " (version mismatch)" : ""}
                  {data?.detail ? ` - ${data.detail}` : ""}
                </td>
                <td>{data?.health?.version ?? ""}</td>
                <td>{(data?.capabilities ?? []).join(", ")}</td>
              </tr>
            );
          })}
        </tbody>
      </table>

      <h3>Module tokens</h3>
      <p className="muted small">
        Rotate or revoke bearer tokens for M12 and E03. The database stores only SHA-256
        hashes, and plain tokens are never shown here.
      </p>
      <form className="token-form" onSubmit={rotateToken}>
        <select
          aria-label="Token module"
          value={moduleId}
          onChange={(event) => setModuleId(event.target.value)}
        >
          {MODULES.map((item) => (
            <option key={item.id} value={item.id}>
              {item.name}
            </option>
          ))}
        </select>
        <input
          aria-label="Token label"
          placeholder="label, for example 2026-12"
          maxLength={80}
          value={label}
          onChange={(event) => setLabel(event.target.value)}
        />
        <button type="submit" disabled={busy || loadingTokens}>
          Rotate token
        </button>
      </form>
      {message ? (
        <p className="muted small" role="status">
          {message}
        </p>
      ) : null}
      {!loadingTokens && tokens.length === 0 && !error ? (
        <p className="muted">No module tokens yet.</p>
      ) : null}
      {tokens.length > 0 ? (
        <table>
          <thead>
            <tr>
              <th>Module</th>
              <th>Label</th>
              <th>Status</th>
              <th>Fingerprint</th>
              <th>Created</th>
              <th>Revoked</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {tokens.map((token) => (
              <tr key={token.id}>
                <td>{token.module_id}</td>
                <td>{token.label}</td>
                <td>
                  <span className={`pill ${token.status}`}>{token.status}</span>
                </td>
                <td className="mono">{token.fingerprint}</td>
                <td>{when(token.created_at)}</td>
                <td>{when(token.revoked_at)}</td>
                <td>
                  <button
                    type="button"
                    className="danger"
                    aria-label={`Revoke ${token.module_id} ${token.label}`}
                    disabled={busy || token.status === "revoked"}
                    onClick={() => void revokeToken(token)}
                  >
                    Revoke
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}

      <h3>Token audit</h3>
      {!loadingTokens && audit.length === 0 && !error ? (
        <p className="muted">No module token audit events yet.</p>
      ) : null}
      {audit.length > 0 ? (
        <table>
          <thead>
            <tr>
              <th>When</th>
              <th>Action</th>
              <th>Target</th>
              <th>State</th>
              <th>By</th>
            </tr>
          </thead>
          <tbody>
            {audit.map((event) => (
              <tr key={event.id}>
                <td>{when(event.created_at)}</td>
                <td>{event.tool}</td>
                <td>{event.inputs_summary || "—"}</td>
                <td>
                  <span className={`pill ${event.state}`}>{event.state}</span>
                </td>
                <td>{event.decided_by || "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
    </section>
  );
}
