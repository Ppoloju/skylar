import { useCallback, useEffect, useState } from "react";

import { api, clearSkip, clearToken, getToken, onUnauthorized, skippedAuthentication } from "./api/client";
import type { Health } from "./api/types";
import { ActivityView } from "./components/ActivityView";
import { AgentBoard } from "./components/AgentBoard";
import { ChatView } from "./components/ChatView";
import { KnowledgeView } from "./components/KnowledgeView";
import { DevPilotView } from "./components/DevPilotView";
import { MemoryView } from "./components/MemoryView";
import { ModelView } from "./components/ModelView";
import { ModulesView } from "./components/ModulesView";
import { SettingsView } from "./components/SettingsView";
import { TokenGate } from "./components/TokenGate";

type View =
  | "chat"
  | "agents"
  | "memory"
  | "knowledge"
  | "activity"
  | "settings"
  | "devpilot"
  | "modules"
  | "model";

const VIEWS: { id: View; label: string }[] = [
  { id: "chat", label: "Chat" },
  { id: "agents", label: "Agents" },
  { id: "memory", label: "Memory" },
  { id: "knowledge", label: "Knowledge" },
  { id: "activity", label: "Activity" },
  { id: "settings", label: "Settings" },
  { id: "devpilot", label: "DevPilot" },
  { id: "model", label: "Model" },
  { id: "modules", label: "Modules" },
];

export default function App() {
  const [ready, setReady] = useState(() => getToken() !== "" || skippedAuthentication());
  const [view, setView] = useState<View>("chat");
  const [health, setHealth] = useState<Health | null>(null);
  const [healthError, setHealthError] = useState("");

  const loadHealth = useCallback(async () => {
    try {
      setHealth(await api<Health>("/health"));
      setHealthError("");
    } catch (problem) {
      setHealth(null);
      setHealthError(problem instanceof Error ? problem.message : "API unreachable");
    }
  }, []);

  useEffect(() => {
    onUnauthorized(() => {
      clearToken();
      clearSkip();
      setReady(false);
      setHealth(null);
    });
    return () => onUnauthorized(null);
  }, []);

  useEffect(() => {
    if (ready) void loadHealth();
  }, [ready, loadHealth]);

  if (!ready) return <TokenGate onReady={() => setReady(true)} />;

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <span className="dot" aria-hidden="true" />
          <h1>SKYLAR</h1>
        </div>
        <nav aria-label="Views">
          {VIEWS.map((item) => (
            <button
              key={item.id}
              type="button"
              className={view === item.id ? "nav active" : "nav"}
              aria-pressed={view === item.id}
              onClick={() => setView(item.id)}
            >
              {item.label}
            </button>
          ))}
        </nav>
        <span className={health ? "chip" : "chip down"} title={healthError || undefined}>
          {health ? `${health.provider} · ${health.model}` : healthError ? "API unreachable" : "…"}
        </span>
      </header>

      <main className="workspace">
        {view === "chat" ? <ChatView onModelChanged={() => void loadHealth()} /> : null}
        {view === "agents" ? <AgentBoard /> : null}
        {view === "memory" ? <MemoryView /> : null}
        {view === "knowledge" ? <KnowledgeView /> : null}
        {view === "activity" ? <ActivityView /> : null}
        {view === "settings" ? (
          <SettingsView onModelChanged={() => void loadHealth()} />
        ) : null}
        {view === "devpilot" ? <DevPilotView /> : null}
        {view === "model" ? <ModelView /> : null}
        {view === "modules" ? <ModulesView /> : null}
      </main>
    </div>
  );
}
