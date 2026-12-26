import { expect, test } from "@playwright/test";
import type { Page } from "@playwright/test";

const TOKEN = "e2e-token-0123456789abcdef01234567";
const REAL_STREAMS =
  process.env.SKYLAR_E2E_REAL_M12 === "1" && process.env.SKYLAR_E2E_REAL_LLM === "1";

interface StreamResult {
  ok: boolean;
  status: number;
  contentType: string;
  events: Array<Record<string, unknown>>;
}

/**
 * Run one streaming request from the browser and read its server-sent events
 * as they arrive on the page's own origin.
 */
async function watchStream(
  page: Page,
  path: string,
  body: Record<string, unknown>,
  extraHeaders: Record<string, string> = {},
): Promise<StreamResult> {
  return page.evaluate(
    async ({ path, body, extraHeaders, token }) => {
      const events: Array<Record<string, unknown>> = [];
      const response = await fetch(path, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
          ...extraHeaders,
        },
        body: JSON.stringify(body),
      });
      const contentType = response.headers.get("content-type") ?? "";
      if (!response.ok || response.body === null) {
        return { ok: response.ok, status: response.status, contentType, events };
      }
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      const collect = (final: boolean) => {
        const parts = buffer.split("\n\n");
        buffer = final ? "" : (parts.pop() ?? "");
        for (const part of parts) {
          for (const line of part.split("\n")) {
            if (!line.startsWith("data:")) continue;
            events.push(JSON.parse(line.slice(5).trim()) as Record<string, unknown>);
          }
        }
      };
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        collect(false);
      }
      buffer += decoder.decode();
      collect(true);
      return { ok: response.ok, status: response.status, contentType, events };
    },
    { path, body, extraHeaders, token: TOKEN },
  );
}

test.beforeEach(async ({ page }) => {
  await page.addInitScript((token) => sessionStorage.setItem("skylar.token", token), TOKEN);
});

test("watches a real M12 scan stream and an LLM reply stream through central", async ({
  page,
}, testInfo) => {
  test.skip(
    !REAL_STREAMS,
    "set SKYLAR_E2E_REAL_M12=1 and SKYLAR_E2E_REAL_LLM=1 to start both real modules",
  );
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "SKYLAR" })).toBeVisible();

  const scan = await watchStream(
    page,
    "/api/modules/m12/scan/stream",
    { repo: "sample" },
    { "Idempotency-Key": `e2e-stream-${testInfo.project.name}-${Date.now()}` },
  );
  expect(scan.ok).toBe(true);
  expect(scan.status).toBe(200);
  expect(scan.contentType).toContain("text/event-stream");
  const scanTypes = scan.events.map((event) => String(event.type));
  expect(scanTypes[0]).toBe("started");
  expect(scanTypes).toContain("delta");
  expect(scanTypes[scanTypes.length - 1]).toBe("done");
  const scanDeltas = scan.events
    .filter((event) => event.type === "delta")
    .map((event) => String(event.delta));
  expect(scanDeltas.length).toBeGreaterThan(0);
  expect(scanDeltas.join(" | ")).toContain("walking repository");
  const scanDone = scan.events[scan.events.length - 1];
  const scanOutput = scanDone.output as Record<string, unknown>;
  expect(scanOutput.repo).toBe("sample");
  expect(typeof scanOutput.run_id).toBe("string");

  const llm = await watchStream(page, "/api/modules/llm/complete/stream", {
    prompt: "Hello from the browser stream test",
  });
  expect(llm.ok).toBe(true);
  expect(llm.status).toBe(200);
  expect(llm.contentType).toContain("text/event-stream");
  const llmTypes = llm.events.map((event) => String(event.type));
  expect(llmTypes[0]).toBe("started");
  expect(llmTypes).toContain("delta");
  expect(llmTypes[llmTypes.length - 1]).toBe("done");
  const llmDeltas = llm.events
    .filter((event) => event.type === "delta")
    .map((event) => String(event.delta));
  expect(llmDeltas.length).toBeGreaterThan(1);
  const llmDone = llm.events[llm.events.length - 1];
  const llmOutput = llmDone.output as Record<string, unknown>;
  expect(llmOutput.text).toBe(llmDeltas.join(""));
  expect(String(llmOutput.text)).toContain("fake reply to: Hello from the browser stream test");
  expect(llmOutput.provider).toBe("fake");
});
