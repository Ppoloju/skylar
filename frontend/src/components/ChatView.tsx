import { useCallback, useEffect, useRef, useState } from "react";
import type { FormEvent, KeyboardEvent } from "react";

import { api } from "../api/client";
import { loadVoiceStatus, speak } from "../api/speech";
import type { VoiceStatus } from "../api/speech";
import { streamAgent, streamChat } from "../api/stream";
import type {
  Citation,
  Conversation,
  Message,
  ResearchResponse,
  SettingsSnapshot,
} from "../api/types";
import { ApprovalPanel } from "./ApprovalPanel";
import { ModelSelector } from "./ModelSelector";
import { SkylarAvatar } from "./SkylarAvatar";
import type { SkylarState } from "./SkylarAvatar";
import { trackMouthLevel } from "./mouthLevel";
import { VoiceControls } from "./VoiceControls";

const DEFAULT_CONVERSATION = "default";

function Sources({ citations }: { citations: Citation[] }) {
  return (
    <div className="sources">
      <span className="muted small">Sources</span>
      <ul>
        {citations.map((citation, index) => (
          <li key={`${citation.document_id}-${index}`}>
            {citation.url ? (
              <a href={citation.url} target="_blank" rel="noreferrer">
                {citation.document || citation.url}
              </a>
            ) : (
              <span className="mono">{citation.document}</span>
            )}
            {citation.page === null ? null : (
              <span className="muted small">, page {citation.page}</span>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}

interface Props {
  onModelChanged: () => void;
}

function newConversationId(): string {
  const random = globalThis.crypto?.randomUUID?.();
  return random ?? `thread-${Date.now()}`;
}

export function ChatView({ onModelChanged }: Props) {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState(DEFAULT_CONVERSATION);
  const [messages, setMessages] = useState<Message[]>([]);
  const [draft, setDraft] = useState("");
  const [streaming, setStreaming] = useState("");
  const [busy, setBusy] = useState(false);
  const [runId, setRunId] = useState<string | null>(null);
  const [status, setStatus] = useState("Ready");
  const [error, setError] = useState("");
  const [threadsOpen, setThreadsOpen] = useState(false);
  const [voice, setVoice] = useState<VoiceStatus | null>(null);
  const [speakReplies, setSpeakReplies] = useState(false);
  // Ask never acts: it answers through the chat route, which has no tools. Assist
  // offers the tools, and a call that changes something still waits for approval.
  const [mode, setMode] = useState<"ask" | "assist" | "research">("ask");
  // Hardening task 19: the next send came from heard words, not the keyboard.
  // Typing clears it, so a person cannot hear one thing and send another.
  const [draftOrigin, setDraftOrigin] = useState<"typed" | "voice">("typed");
  const [speaking, setSpeaking] = useState(false);
  const [listening, setListening] = useState(false);
  const [mouthLevel, setMouthLevel] = useState(0);
  const [pendingApprovals, setPendingApprovals] = useState(0);
  const [citations, setCitations] = useState<Citation[]>([]);
  const abort = useRef<AbortController | null>(null);
  const audio = useRef<HTMLAudioElement | null>(null);
  const speechUrl = useRef<string | null>(null);
  const stopMouth = useRef<(() => void) | null>(null);

  const loadConversations = useCallback(async () => {
    const body = await api<{ conversations: Conversation[] }>("/api/conversations");
    setConversations(body.conversations);
  }, []);

  const loadMessages = useCallback(async (conversationId: string) => {
    const body = await api<{ messages: Message[] }>(
      `/api/messages?conversation_id=${encodeURIComponent(conversationId)}`,
    );
    setMessages(body.messages);
  }, []);

  useEffect(() => {
    void loadConversations().catch((problem: unknown) => {
      setError(problem instanceof Error ? problem.message : "could not load threads");
    });
  }, [loadConversations]);

  useEffect(() => {
    void loadMessages(activeId).catch((problem: unknown) => {
      setError(problem instanceof Error ? problem.message : "could not load messages");
    });
  }, [activeId, loadMessages]);

  useEffect(() => () => abort.current?.abort(), []);

  useEffect(() => {
    // The microphone stays disabled with a reason when the server has no engines.
    void loadVoiceStatus()
      .then(setVoice)
      .catch(() => setVoice(null));
  }, []);

  // Speaking is queued so sentences play in order, and a generation number makes
  // Stop abandon whatever was already fetching instead of playing it late.
  const speechGeneration = useRef(0);
  const speechChain = useRef<Promise<void>>(Promise.resolve());

  const stopSpeaking = useCallback(() => {
    speechGeneration.current += 1;
    speechChain.current = Promise.resolve();
    stopMouth.current?.();
    stopMouth.current = null;
    setMouthLevel(0);
    audio.current?.pause();
    audio.current = null;
    if (speechUrl.current) {
      URL.revokeObjectURL(speechUrl.current);
      speechUrl.current = null;
    }
    setSpeaking(false);
  }, []);

  const play = useCallback(async (text: string) => {
    const generation = speechGeneration.current;
    try {
      const blob = await speak(text);
      // Stop may have been pressed while the audio was being made.
      if (generation !== speechGeneration.current) return;
      const url = URL.createObjectURL(blob);
      speechUrl.current = url;
      const element = new Audio(url);
      stopMouth.current?.();
      stopMouth.current = trackMouthLevel(element, setMouthLevel);
      element.onended = () => {
        URL.revokeObjectURL(url);
        stopMouth.current?.();
        stopMouth.current = null;
        setMouthLevel(0);
        if (audio.current === element) {
          audio.current = null;
          speechUrl.current = null;
          setSpeaking(false);
        }
      };
      audio.current = element;
      setSpeaking(true);
      await element.play();
    } catch (problem) {
      if (generation === speechGeneration.current) {
        setSpeaking(false);
        setError(problem instanceof Error ? problem.message : "the reply could not be spoken");
      }
    }
  }, []);

  const queueSpeech = useCallback(
    (text: string) => {
      if (text.trim() === "") return;
      setSpeaking(true);
      speechChain.current = speechChain.current.then(() => play(text)).catch(() => undefined);
    },
    [play],
  );

  useEffect(() => () => stopSpeaking(), [stopSpeaking]);

  /**
   * Phase 9.4: one turn through the agent loop. It is streamed, so the run_id
   * arrives before the turn ends and Stop can end a held approval wait.
   */
  async function sendWithTools(text: string, origin: "typed" | "voice" = "typed") {
    setBusy(true);
    setError("");
    setDraft("");
    setStatus("Running with tools…");
    setMessages((previous) => [
      ...previous,
      {
        id: -1,
        conversation_id: activeId,
        role: "user",
        content: text,
        model: "",
        stopped: false,
        created_at: "",
      },
    ]);
    const controller = new AbortController();
    abort.current = controller;
    let stopped = false;
    let denied = false;
    try {
      await streamAgent(
        { message: text, conversation_id: activeId, mode: "assist", origin },
        {
          onEvent: (chunk) => {
            if (chunk.run_id) setRunId(chunk.run_id);
            if (chunk.agent) {
              denied = chunk.agent.status === "denied";
              setStatus(
                chunk.agent.status === "answered"
                  ? "Answered with tools"
                  : `Tools · ${chunk.agent.status}`,
              );
            }
            if (chunk.stopped) {
              stopped = true;
              setStatus("Stopped · nothing ran");
            }
            if (chunk.error) setError(chunk.error);
          },
        },
        controller.signal,
      );
      if (denied && !stopped) {
        setError("The tool call was denied or expired, so nothing ran.");
      }
    } catch (problem) {
      if (!controller.signal.aborted) {
        setError(problem instanceof Error ? problem.message : "the tool run failed");
        setStatus("Failed");
      }
    } finally {
      abort.current = null;
      setRunId(null);
      setBusy(false);
      await loadMessages(activeId).catch(() => undefined);
      await loadConversations().catch(() => undefined);
    }
  }

  /**
   * Phase 8: one research turn. The route answers with its numbered sources
   * and saves both turns, so the source list comes back from the saved thread.
   */
  async function sendResearch(text: string) {
    setBusy(true);
    setError("");
    setDraft("");
    setStatus("Researching the web…");
    setMessages((previous) => [
      ...previous,
      {
        id: -1,
        conversation_id: activeId,
        role: "user",
        content: text,
        model: "",
        stopped: false,
        created_at: "",
      },
    ]);
    try {
      const answer = await api<ResearchResponse>("/api/research", {
        method: "POST",
        body: JSON.stringify({ question: text, conversation_id: activeId }),
      });
      setStatus(answer.cached ? "Research · cached" : `Research · ${answer.model}`.trim());
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "the research turn failed");
      setStatus("Failed");
    } finally {
      setBusy(false);
      await loadMessages(activeId).catch(() => undefined);
      await loadConversations().catch(() => undefined);
    }
  }

  async function send(event: FormEvent) {
    event.preventDefault();
    const text = draft.trim();
    if (!text || busy) return;
    const origin = draftOrigin;
    stopSpeaking();
    setDraftOrigin("typed");
    if (mode === "assist") {
      await sendWithTools(text, origin);
      return;
    }
    if (mode === "research") {
      await sendResearch(text);
      return;
    }
    setBusy(true);
    setError("");
    setStreaming("");
    setCitations([]);
    setDraft("");
    setStatus("Thinking…");
    setMessages((previous) => [
      ...previous,
      {
        id: -1,
        conversation_id: activeId,
        role: "user",
        content: text,
        model: "",
        stopped: false,
        created_at: "",
      },
    ]);
    const controller = new AbortController();
    abort.current = controller;
    let answer = "";
    let spokenUpTo = 0;
    try {
      await streamChat(
        { message: text, conversation_id: activeId },
        {
          onEvent: (chunk) => {
            if (chunk.run_id) setRunId(chunk.run_id);
            if (chunk.citations) setCitations(chunk.citations);
            if (chunk.delta) {
              answer += chunk.delta;
              setStreaming((previous) => previous + chunk.delta);
              setStatus("Streaming…");
              // Start speaking as soon as a sentence exists, instead of after the
              // whole reply: that is the difference between 3 s and 7 s to voice.
              if (speakReplies && spokenUpTo === 0) {
                const found = /[.!?](\s|$)/.exec(answer);
                if (found?.index !== undefined) {
                  const end = found.index + 1;
                  spokenUpTo = end;
                  queueSpeech(answer.slice(0, end));
                }
              }
            }
            if (chunk.stopped) setStatus("Stopped · only what you saw was saved");
            if (chunk.done) setStatus(`Saved · ${chunk.model ?? ""}`.trim());
            if (chunk.error) {
              setError(chunk.error);
              setStatus("Failed");
            }
          },
        },
        controller.signal,
      );
      if (speakReplies) {
        const rest = answer.slice(spokenUpTo).trim();
        if (rest !== "") queueSpeech(rest);
      }
    } catch (problem) {
      if (!controller.signal.aborted) {
        setError(problem instanceof Error ? problem.message : "the reply failed");
        setStatus("Failed");
      }
    } finally {
      abort.current = null;
      setRunId(null);
      setStreaming("");
      setCitations([]);
      setBusy(false);
      // The server is the source of truth once a run ends.
      await loadMessages(activeId).catch(() => undefined);
      await loadConversations().catch(() => undefined);
    }
  }

  async function stop() {
    if (!runId) return;
    setStatus("Stopping…");
    try {
      await api<{ stopped: boolean }>(`/api/runs/${encodeURIComponent(runId)}/stop`, {
        method: "POST",
      });
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not stop the run");
    }
  }

  function switchTo(conversationId: string) {
    if (busy) return;
    setActiveId(conversationId);
    setThreadsOpen(false);
    setStatus("Ready");
  }

  function startThread() {
    if (busy) return;
    setActiveId(newConversationId());
    setMessages([]);
    setThreadsOpen(false);
    setStatus("New thread");
  }

  function onKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  }

  // A held microphone outranks a waiting call; a failed turn outranks a quiet wait.
  const avatarState: SkylarState = speaking
    ? "speaking"
    : listening
      ? "listening"
      : pendingApprovals > 0
        ? "approval"
        : error !== ""
          ? "sorry"
          : busy
            ? "thinking"
            : "idle";

  const modelChanged = (snapshot: SettingsSnapshot) => {
    setStatus(`Model · ${snapshot.model}`);
    onModelChanged();
  };

  return (
    <div className="chat-layout">
      <aside className={`threads ${threadsOpen ? "open" : ""}`} aria-label="Threads">
        <div className="row space">
          <h2>Threads</h2>
          <button type="button" className="secondary small" onClick={startThread} disabled={busy}>
            New
          </button>
        </div>
        {conversations.length === 0 ? (
          <p className="muted small">No saved threads yet.</p>
        ) : (
          <ul>
            {conversations.map((conversation) => (
              <li key={conversation.id}>
                <button
                  type="button"
                  className={conversation.id === activeId ? "thread active" : "thread"}
                  onClick={() => switchTo(conversation.id)}
                  disabled={busy}
                >
                  {conversation.title || conversation.id}
                </button>
              </li>
            ))}
          </ul>
        )}
      </aside>

      <section className="chat" aria-label="Chat">
        <div className="chat-bar">
          <button
            type="button"
            className="secondary small threads-toggle"
            onClick={() => setThreadsOpen((open) => !open)}
            aria-expanded={threadsOpen}
          >
            Threads
          </button>
          <ModelSelector onChanged={modelChanged} />
          <div className="avatar-row">
            <SkylarAvatar state={avatarState} mouthLevel={mouthLevel} />
            <span className="status" role="status">
              {status}
            </span>
          </div>
        </div>

        <div className="log" aria-live="polite">
          {messages.length === 0 && !busy ? (
            <p className="muted">Ask SKYLAR anything. The answer is streamed and saved locally.</p>
          ) : null}
          {messages.map((message) => (
            <article
              key={`${message.id}-${message.role}-${message.created_at}`}
              className={`msg ${message.role}`}
            >
              <p>{message.content}</p>
              {message.citations && message.citations.length > 0 ? (
                <Sources citations={message.citations} />
              ) : null}
              {message.stopped ? <span className="muted small">stopped</span> : null}
            </article>
          ))}
          {busy ? (
            <article className="msg assistant streaming">
              {streaming === "" ? <span className="muted">…</span> : streaming}
              {citations.length > 0 ? <Sources citations={citations} /> : null}
            </article>
          ) : null}
          {error ? (
            <p className="error" role="alert">
              {error}
            </p>
          ) : null}
        </div>

        <ApprovalPanel onPendingChange={setPendingApprovals} />

        <div className="voice-row">
          <VoiceControls
            status={voice}
            disabled={busy}
            onListeningChange={setListening}
            onTranscript={(text) => {
              setDraftOrigin("voice");
              setDraft((current) =>
                current.trim() === "" ? text : `${current.trim()} ${text}`,
              );
            }}
          />
          <button
            type="button"
            className="secondary small"
            aria-pressed={speakReplies}
            disabled={!voice?.available}
            onClick={() => {
              setSpeakReplies((on) => {
                if (on) stopSpeaking();
                return !on;
              });
            }}
          >
            Speak replies
          </button>
          <div className="row" role="group" aria-label="Mode">
            {(["ask", "assist", "research"] as const).map((choice) => (
              <button
                key={choice}
                type="button"
                className="secondary small"
                aria-pressed={mode === choice}
                disabled={busy}
                onClick={() => setMode(choice)}
              >
                {choice === "ask" ? "Ask" : choice === "assist" ? "Assist" : "Research"}
              </button>
            ))}
          </div>
          {speaking ? (
            <button type="button" className="secondary small" onClick={stopSpeaking}>
              Stop speaking
            </button>
          ) : null}
        </div>

        <form className="composer" onSubmit={send}>
          <label className="sr-only" htmlFor="message">
            Message
          </label>
          <textarea
            id="message"
            aria-label="Message"
            rows={1}
            placeholder="Ask something…"
            value={draft}
            onChange={(event) => {
              setDraftOrigin("typed");
              setDraft(event.target.value);
            }}
            onKeyDown={onKeyDown}
          />
          {busy ? (
            <button type="button" className="danger" onClick={() => void stop()} disabled={!runId}>
              Stop
            </button>
          ) : null}
          <button type="submit" disabled={busy || draft.trim() === ""}>
            Send
          </button>
        </form>
      </section>
    </div>
  );
}
