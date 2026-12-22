import { useEffect, useState } from "react";

import { api } from "../api/client";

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

export function ModulesView() {
  const [modules, setModules] = useState<Record<string, ModuleHealth>>({});
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all(
      MODULES.map(async (item) => {
        try {
          const data = await api<ModuleHealth>(`/api/modules/${item.id}/health`);
          return [item.id, data] as const;
        } catch {
          return [item.id, { enabled: false, status: "unreachable" }] as const;
        }
      }),
    )
      .then((rows) => {
        if (active) setModules(Object.fromEntries(rows));
      })
      .catch(() => {
        if (active) setError("could not load module status");
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <section className="panel" aria-label="Modules">
      <h2>Modules</h2>
      {error ? <p className="error">{error}</p> : null}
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
            const state = data ? (data.enabled ? data.status || "ok" : data.status || "disabled") : "loading";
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
    </section>
  );
}
