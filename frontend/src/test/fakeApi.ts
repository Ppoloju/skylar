import { vi } from "vitest";

import type {
  AgentRun,
  AgentTask,
  AuditEvent,
  Citation,
  KnowledgeDocument,
  MemoryEntry,
  Message,
  PendingApproval,
} from "../api/types";

interface Options {
  reply?: string;
  /** End the chat stream with this error instead of an answer. */
  replyError?: string;
  /** Hold the stream after the first token until Stop is called. */
  hold?: boolean;
  audit?: AuditEvent[];
  memories?: MemoryEntry[];
  documents?: KnowledgeDocument[];
  citations?: Citation[];
  approvals?: PendingApproval[];
  agentAnswer?: string;
  tasks?: AgentTask[];
  runs?: AgentRun[];
}

export interface FakeApi {
  stopCalls: string[];
  settingsPuts: unknown[];
  speakCalls: unknown[];
  approvalCalls: string[];
  agentCalls: string[];
  agentModes: string[];
  agentOrigins: string[];
  researchCalls: string[];
  restore: () => void;
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

/**
 * The same endpoints the page calls, with a stream the test can hold open so a
 * Stop has something real to interrupt.
 */
export function installFakeApi(options: Options = {}): FakeApi {
  const reply = options.reply ?? "Hello from the fake model. No network needed.";
  const stoppedMessages: Message[] = [];
  const stopCalls: string[] = [];
  const settingsPuts: unknown[] = [];
  const memories: MemoryEntry[] = options.memories ? [...options.memories] : [];
  let memorySeq = memories.length;
  const documents: KnowledgeDocument[] = options.documents ? [...options.documents] : [];
  let documentSeq = documents.length;
  const speakCalls: unknown[] = [];
  const approvals = options.approvals ? [...options.approvals] : [];
  const approvalCalls: string[] = [];
  const agentCalls: string[] = [];
  const agentModes: string[] = [];
  const agentOrigins: string[] = [];
  const researchCalls: string[] = [];
  const tasks = options.tasks ? [...options.tasks] : [];
  const runs = options.runs ? [...options.runs] : [];
  let conversation = "default";
  let selected = { provider: "fake", model: "fake-1" };
  let released = false;
  let release: () => void = () => undefined;
  const held = new Promise<void>((resolve) => {
    release = () => {
      released = true;
      resolve();
    };
  });

  const original = globalThis.fetch;
  globalThis.fetch = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    const method = init?.method ?? "GET";

    if (url === "/api/voice") {
      return json({
        available: true,
        stt: "fake-stt",
        tts: "fake-tts",
        voice: "en_US-ljspeech-medium",
        speed: 1,
        reason: "",
      });
    }
    if (url === "/api/voice/speak" && method === "POST") {
      speakCalls.push(JSON.parse(String(init?.body ?? "{}")));
      return new Response(new Blob(["RIFF-fake"], { type: "audio/wav" }), {
        status: 200,
        headers: { "Content-Type": "audio/wav" },
      });
    }
    if (url === "/api/voice/transcribe" && method === "POST") {
      return json({ text: "spoken question", language: "en", duration_s: 1, ms: 12 });
    }
    if (url === "/health") {
      return json({ status: "ok", provider: selected.provider, model: selected.model });
    }
    if (url === "/api/models") {
      return json({
        models: [
          {
            id: "fake-1",
            provider: "fake",
            local: true,
            selected: selected.provider === "fake",
          },
          {
            id: "gpt-4o-mini",
            provider: "cloud",
            local: false,
            selected: selected.provider === "cloud",
          },
        ],
      });
    }
    if (url === "/api/settings" && method === "GET") {
      return json({
        model: selected.model,
        provider: selected.provider,
        llm_mode: "local-only",
        default: { provider: "fake", model: "fake-1" },
      });
    }
    if (url === "/api/settings" && method === "PUT") {
      const body = JSON.parse(String(init?.body ?? "{}")) as { model?: string; provider?: string };
      settingsPuts.push(body);
      selected = { provider: body.provider ?? "fake", model: body.model ?? "fake-1" };
      return json({
        model: selected.model,
        provider: selected.provider,
        llm_mode: "local-only",
        default: { provider: "fake", model: "fake-1" },
      });
    }
    if (url.startsWith("/api/conversations")) {
      return json({
        conversations: [
          { id: "default", title: "First thread", created_at: "", updated_at: "" },
        ],
      });
    }
    if (url.startsWith("/api/messages")) {
      return json({ messages: stoppedMessages });
    }
    if (url.startsWith("/api/audit")) {
      return json({ events: options.audit ?? [] });
    }
    if (url === "/api/approvals" && method === "GET") {
      return json({ approvals });
    }
    const approvalMatch = url.match(/^\/api\/approvals\/([^/]+)\/(approve|deny)$/);
    if (approvalMatch && method === "POST") {
      const [, id, decision] = approvalMatch;
      approvalCalls.push(`${decision}:${id}`);
      const index = approvals.findIndex((item) => item.id === id);
      if (index < 0) return json({ error: { code: "not_found" } }, 404);
      const [item] = approvals.splice(index, 1);
      return json({
        approval: { ...item, status: decision === "approve" ? "approved" : "denied" },
      });
    }
    if (url === "/api/agent" && method === "POST") {
      const body = JSON.parse(String(init?.body ?? "{}")) as {
        message: string;
        conversation_id?: string;
        mode?: string;
        origin?: string;
      };
      conversation = body.conversation_id ?? "default";
      agentCalls.push(body.message);
      agentModes.push(body.mode ?? "ask");
      agentOrigins.push(body.origin ?? "typed");
      stoppedMessages.push({
        id: stoppedMessages.length + 1,
        conversation_id: conversation,
        role: "user",
        content: body.message,
        model: "",
        stopped: false,
        created_at: "",
      });
      const encoder = new TextEncoder();
      let push!: (event: object) => void;
      let close!: () => void;
      const stream = new ReadableStream<Uint8Array>({
        start(controller) {
          push = (event) =>
            controller.enqueue(encoder.encode(`data: ${JSON.stringify(event)}\n\n`));
          close = () => controller.close();
        },
      });
      push({ run_id: "run-agent" });
      void (async () => {
        await sleep(5);
        if (options.hold) await held;
        const answer = options.agentAnswer ?? "Done with tools.";
        if (released) {
          push({ stopped: true });
          close();
          return;
        }
        stoppedMessages.push({
          id: stoppedMessages.length + 1,
          conversation_id: conversation,
          role: "assistant",
          content: answer,
          model: "fake-1",
          stopped: false,
          created_at: "",
        });
        push({ agent: { answer, status: "answered", steps: [], approval: null } });
        push({ done: true, model: "fake-1" });
        close();
      })();
      return new Response(stream, {
        status: 200,
        headers: { "Content-Type": "text/event-stream" },
      });
    }
    if (url.startsWith("/api/documents")) {
      const parsed = new URL(url, "http://localhost");
      const path = parsed.pathname;
      if (path === "/api/documents" && method === "GET") {
        return json({ documents, count: documents.length });
      }
      if (path === "/api/documents" && method === "POST") {
        documentSeq += 1;
        const document: KnowledgeDocument = {
          id: `d${documentSeq}`,
          name: parsed.searchParams.get("name") ?? "upload.pdf",
          kind: "pdf",
          size: 1024,
          pages: 1,
          chunks: 1,
          created_at: "2026-11-25T10:00:00+00:00",
        };
        documents.unshift(document);
        return json({ document });
      }
      const match = path.match(/^\/api\/documents\/([^/]+)$/);
      if (match && method === "DELETE") {
        const index = documents.findIndex((document) => document.id === match[1]);
        if (index < 0) return new Response("not found", { status: 404 });
        documents.splice(index, 1);
        return json({ deleted: true, id: match[1] });
      }
    }
    if (url === "/api/memories/export" && method === "GET") {
      return json({ version: 1, count: memories.length, memories });
    }
    if (url === "/api/kill-switch" && method === "POST") {
      return json({ halted: true, stopped: 0 });
    }
    if (url === "/api/kill-switch" && method === "DELETE") {
      return json({ halted: false });
    }
    if (url === "/api/export" && method === "GET") {
      return json({
        version: 1,
        exported_at: "2026-12-14T00:00:00+00:00",
        conversations: [],
        messages: [],
        memories: [],
        documents: [],
        chunks: [],
        tasks: [],
        runs: [],
        audit_events: [],
        settings: [],
      });
    }
    if (url.startsWith("/api/data") && method === "DELETE") {
      const parsed = new URL(url, "http://localhost");
      if (parsed.searchParams.get("confirm") !== "delete-everything") {
        return new Response(JSON.stringify({ error: { code: "confirmation_required", message: "pass ?confirm=delete-everything to delete every stored row" } }), { status: 400, headers: { "Content-Type": "application/json" } });
      }
      const deleted = { conversations: 0, messages: 0, memories: memories.length, documents: documents.length, chunks: 0, tasks: 0, runs: 0, audit_events: 0, settings: 0 };
      memories.length = 0;
      documents.length = 0;
      return json({ deleted, total: Object.values(deleted).reduce((a,b)=>a+b,0) });
    }
    if (url.startsWith("/api/memories")) {
      const parsed = new URL(url, "http://localhost");
      const path = parsed.pathname;
      if (path === "/api/memories" && method === "GET") {
        const status = parsed.searchParams.get("status");
        const query = parsed.searchParams.get("q")?.toLowerCase() ?? "";
        const rows = memories.filter(
          (memory) =>
            (!status || memory.status === status) &&
            (!query || memory.text.toLowerCase().includes(query)),
        );
        return json({ memories: rows, count: rows.length });
      }
      if (path === "/api/memories" && method === "POST") {
        const body = JSON.parse(String(init?.body ?? "{}")) as {
          text: string;
          scope?: string;
        };
        memorySeq += 1;
        const memory: MemoryEntry = {
          id: `m${memorySeq}`,
          scope: body.scope ?? "user",
          text: body.text,
          source: "user",
          status: body.scope === "shared" ? "proposed" : "active",
          untrusted: false,
          supersedes_id: null,
          created_at: "",
          expires_at: "",
          score: null,
        };
        memories.unshift(memory);
        return json({ memory });
      }
      const match = path.match(/^\/api\/memories\/([^/]+)(?:\/(approve|reject))?$/);
      if (match) {
        const [, id, decision] = match;
        const index = memories.findIndex((memory) => memory.id === id);
        if (index < 0) return new Response("not found", { status: 404 });
        if (method === "DELETE") {
          memories.splice(index, 1);
          return json({ deleted: true, id });
        }
        if (method === "PUT") {
          const body = JSON.parse(String(init?.body ?? "{}")) as { text: string };
          memories[index] = { ...memories[index], text: body.text };
          return json({ memory: memories[index] });
        }
        if (method === "POST" && decision) {
          memories[index] = {
            ...memories[index],
            status: decision === "approve" ? "active" : "archived",
          };
          return json({ memory: memories[index] });
        }
      }
    }
    if (url === "/api/runs/limits") {
      return json({
        limits: { max_concurrent: 2, max_tokens_per_day: 200000, max_runs_per_day: 40 },
        used: { day: "2026-12-09", runs: runs.length, tokens: 0, running: 0 },
        full: false,
      });
    }
    if (url.startsWith("/api/runs?")) {
      return json({ runs, count: runs.length });
    }
    if (url.startsWith("/api/tasks?")) {
      return json({ tasks, count: tasks.length });
    }
    if (url.startsWith("/api/runs/") && url.endsWith("/stop") && method === "POST") {
      const runId = url.slice("/api/runs/".length, -"/stop".length);
      stopCalls.push(runId);
      release();
      return json({ run_id: runId, stopped: true });
    }
    if (url === "/api/research" && method === "POST") {
      const body = JSON.parse(String(init?.body ?? "{}")) as {
        question: string;
        conversation_id?: string;
      };
      conversation = body.conversation_id ?? "default";
      researchCalls.push(body.question);
      const sources = [
        {
          number: 1,
          title: "HTTP caching guide",
          url: "https://example.org/guides/http-caching",
          engine: "searxng",
          cited: true,
        },
      ];
      stoppedMessages.push({
        id: stoppedMessages.length + 1,
        conversation_id: conversation,
        role: "user",
        content: body.question,
        model: "",
        stopped: false,
        created_at: "",
      });
      stoppedMessages.push({
        id: stoppedMessages.length + 1,
        conversation_id: conversation,
        role: "assistant",
        content: "A cache stores a response. [1]",
        model: "fake-1",
        stopped: false,
        citations: sources.map((source) => ({
          document_id: source.url,
          document: source.title,
          page: null,
          text: "",
          url: source.url,
        })),
        created_at: "",
      });
      return json({
        question: body.question,
        answer: "A cache stores a response. [1]",
        queries: [body.question],
        sources,
        claims: [{ text: "A cache stores a response.", sources: [1], supported: true }],
        unsupported_claims: [],
        model: "fake-1",
        cached: false,
        markdown: "A cache stores a response. [1]\n\nSources:\n1. [HTTP caching guide](https://example.org/guides/http-caching)",
        message_id: stoppedMessages.length,
      });
    }
    if (url === "/api/chat" && method === "POST") {
      const body = JSON.parse(String(init?.body ?? "{}")) as {
        message: string;
        conversation_id?: string;
      };
      conversation = body.conversation_id ?? "default";
      stoppedMessages.push({
        id: stoppedMessages.length + 1,
        conversation_id: conversation,
        role: "user",
        content: body.message,
        model: "",
        stopped: false,
        created_at: "",
      });
      const encoder = new TextEncoder();
      let push!: (event: object) => void;
      let close!: () => void;
      const stream = new ReadableStream<Uint8Array>({
        start(controller) {
          push = (event) =>
            controller.enqueue(encoder.encode(`data: ${JSON.stringify(event)}\n\n`));
          close = () => controller.close();
        },
      });
      const send = (event: object) => push(event);
      send({ run_id: "run-1" });
      if (options.replyError) {
        send({ error: options.replyError });
        close();
        return new Response(stream, {
          status: 200,
          headers: { "Content-Type": "text/event-stream" },
        });
      }
      if (options.citations) send({ citations: options.citations });
      void (async () => {
        const words = reply.split(" ").map((word, index, all) =>
          index === all.length - 1 ? word : `${word} `,
        );
        let shown = "";
        for (const [index, word] of words.entries()) {
          if (released) break;
          await sleep(5);
          shown += word;
          send({ delta: word });
          if (options.hold && index === 0) await held;
        }
        const stopped = released;
        stoppedMessages.push({
          id: stoppedMessages.length + 1,
          conversation_id: conversation,
          role: "assistant",
          content: shown.trimEnd(),
          model: "fake-1",
          stopped,
          citations: options.citations ?? [],
          created_at: "",
        });
        send(stopped ? { stopped: true, message_id: 2 } : { done: true, message_id: 2, model: "fake-1" });
        close();
      })();
      return new Response(stream, {
        status: 200,
        headers: { "Content-Type": "text/event-stream" },
      });
    }
    return new Response("not found", { status: 404 });
  }) as typeof fetch;

  return {
    stopCalls,
    settingsPuts,
    speakCalls,
    approvalCalls,
    agentCalls,
    agentModes,
    agentOrigins,
    researchCalls,
    restore: () => {
      globalThis.fetch = original;
    },
  };
}
