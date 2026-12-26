import { useEffect, useRef, useState } from "react";

import { api } from "../api/client";
import { streamLlmComplete } from "../api/stream";

interface LlmStatus {
  enabled?: boolean;
  status?: string;
  compatible?: boolean;
  detail?: string;
  health?: { status?: string; version?: string };
  capabilities?: string[];
}

function errorMessage(problem: unknown, fallback: string): string {
  return problem instanceof Error ? problem.message : fallback;
}

/** Small test page for the optional E03 LLM module stream. */
export function ModelView() {
  const [status, setStatus] = useState<LlmStatus | null>(null);
  const [prompt, setPrompt] = useState("Say hello");
  const [model, setModel] = useState("");
  const [reply, setReply] = useState("");
  const [provider, setProvider] = useState("");
  const [usedModel, setUsedModel] = useState("");
  const [warnings, setWarnings] = useState<string[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const abortRef = useRef<AbortController | null>(null);
  const capabilities = status?.capabilities ?? [];
  const canStream = !capabilities.length || capabilities.includes("llm.complete");

  useEffect(() => {
    api<LlmStatus>("/api/modules/llm/health")
      .then(setStatus)
      .catch(() => setStatus({ enabled: false, status: "unavailable" }));
  }, []);

  async function send() {
    const clean = prompt.trim();
    if (!clean) {
      setError("Enter a prompt first.");
      return;
    }
    const controller = new AbortController();
    abortRef.current = controller;
    setBusy(true);
    setError("");
    setReply("");
    setWarnings([]);
    setProvider("");
    setUsedModel("");
    let assembled = "";
    let streamProblem = "";
    try {
      const body: { prompt: string; model?: string } = { prompt: clean };
      if (model.trim()) body.model = model.trim();
      await streamLlmComplete(
        body,
        {
          onEvent(event) {
            if (event.type === "delta") {
              const piece = String(event.delta ?? "");
              assembled += piece;
              setReply(assembled);
            } else if (event.type === "done") {
              const output = event.output ?? {};
              setProvider(String(output.provider ?? ""));
              setUsedModel(String(output.model ?? ""));
              setWarnings(Array.isArray(output.warnings) ? output.warnings.map(String) : []);
              if (typeof output.text === "string" && !assembled) setReply(output.text);
            } else if (event.type === "error") {
              streamProblem = event.error?.message || "The model call failed";
            }
          },
        },
        controller.signal,
      );
      if (streamProblem) throw new Error(streamProblem);
    } catch (problem) {
      if (controller.signal.aborted) setError("Stopped");
      else setError(errorMessage(problem, "The model call failed"));
    } finally {
      if (abortRef.current === controller) {
        abortRef.current = null;
        setBusy(false);
      }
    }
  }

  function stop() {
    abortRef.current?.abort();
  }

  return (
    <section className="panel">
      <h2>Model</h2>
      {status ? (
        <p className="status">
          Module: {status.enabled ? status.health?.status || status.status || "ok" : "disabled"}
          {status.compatible === false ? " (version mismatch)" : ""}
          {status.detail ? ` - ${status.detail}` : ""}
        </p>
      ) : null}
      <div className="row">
        <input value={prompt} onChange={(e) => setPrompt(e.target.value)} placeholder="prompt" />
        <input
          value={model}
          onChange={(e) => setModel(e.target.value)}
          placeholder="model (optional)"
        />
        <button type="button" onClick={send} disabled={busy || !canStream}>
          {busy ? "Streaming..." : "Send"}
        </button>
        {busy ? (
          <button type="button" onClick={stop}>
            Stop
          </button>
        ) : null}
      </div>
      {error ? <p className="error">{error}</p> : null}
      {provider || usedModel ? (
        <p className="status">
          Provider: {provider || "unknown"} Model: {usedModel || "unknown"}
        </p>
      ) : null}
      {reply ? <pre>{reply}</pre> : null}
      {warnings.length > 0 ? (
        <ul>
          {warnings.map((warning, index) => (
            <li key={index}>{warning}</li>
          ))}
        </ul>
      ) : null}
    </section>
  );
}
