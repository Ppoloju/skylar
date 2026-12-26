import { expect, test } from "@playwright/test";

const TOKEN = "e2e-token-0123456789abcdef01234567";
const REAL_M12 = process.env.SKYLAR_E2E_REAL_M12 === "1";

test.beforeEach(async ({ page }) => {
  await page.addInitScript((token) => sessionStorage.setItem("skylar.token", token), TOKEN);
});

test("scans the sample repo, opens a saved report and compares two scans", async ({ page }) => {
  if (!REAL_M12) {
    const runs: Array<Record<string, unknown>> = [];
    let nextRun = 1;
    let output: Record<string, unknown> = {};

    await page.route("**/api/modules/m12/**", async (route) => {
      const request = route.request();
      const path = new URL(request.url()).pathname;
      const method = request.method();
      const reply = (body: unknown, status = 200) =>
        route.fulfill({
          status,
          contentType: "application/json",
          body: JSON.stringify(body),
        });

      if (path.endsWith("/health")) {
        return reply({
          enabled: true,
          health: { status: "ok", version: "0.1.0" },
          compatible: true,
          capabilities: ["repo.scan", "repo.report", "repo.compare"],
        });
      }
      if (path.endsWith("/runs")) return reply({ runs });
      if (path.endsWith("/scan/stream") && method === "POST") {
        const body = request.postDataJSON() as { repo?: string; label?: string };
        const runId = `run-${nextRun++}`;
        const repo = body.repo ?? "sample";
        runs.unshift({
          run_id: runId,
          repo,
          label: body.label ?? null,
          finding_count: 9,
          created_at: new Date().toISOString(),
        });
        output = { run_id: runId, repo, commit: "abc123", finding_count: 9 };
        const events = [
          { type: "started", request_id: "req-e2e", task_id: "tsk-1" },
          { type: "delta", task_id: "tsk-1", delta: "walking repository" },
          { type: "done", task_id: "tsk-1", output },
        ];
        return route.fulfill({
          status: 200,
          contentType: "text/event-stream",
          body: events.map((event) => `data: ${JSON.stringify(event)}\n\n`).join(""),
        });
      }
      if (path.endsWith("/report")) {
        const body = request.postDataJSON() as { run_id?: string; format?: string };
        return reply({
          run_id: body.run_id,
          format: body.format,
          report: "# DevPilot report — sample\n\n- Run ID: `run-1`",
        });
      }
      if (path.endsWith("/compare")) {
        const body = request.postDataJSON() as { base_run_id?: string; head_run_id?: string };
        return reply({
          base_run_id: body.base_run_id,
          head_run_id: body.head_run_id,
          counts: { new: 0, resolved: 0, persistent: 9 },
          new_by_rule: {},
          resolved_by_rule: {},
        });
      }
      return reply({ error: { code: "not_found", message: "not found" } }, 404);
    });
  }

  await page.goto("/");
  await page.getByRole("button", { name: "DevPilot" }).click();
  await expect(page.getByRole("heading", { name: "DevPilot" })).toBeVisible();
  await expect(page.getByText("Module: ok")).toBeVisible();

  const scan = page.getByRole("button", { name: "Scan", exact: true });
  await scan.click();
  await expect(page.locator("pre").first()).toContainText('"run_id"', { timeout: 30_000 });
  const firstRun = await page.locator("pre").first().innerText();
  await scan.click();
  await expect
    .poll(async () => page.locator("pre").first().innerText(), { timeout: 30_000 })
    .not.toBe(firstRun);
  await expect.poll(async () => page.locator("ul li").count(), { timeout: 10_000 }).toBeGreaterThanOrEqual(2);

  await page.getByLabel("report format").selectOption("markdown");
  await page.getByRole("button", { name: "Open report" }).click();
  await expect(page.getByRole("heading", { name: /DevPilot report/ })).toBeVisible({
    timeout: 30_000,
  });

  await page.getByLabel("base run").selectOption({ index: 1 });
  await page.getByLabel("head run").selectOption({ index: 0 });
  await page.getByRole("button", { name: "Compare", exact: true }).click();
  await expect(page.getByText(/New: 0 Resolved: 0 Persistent: [1-9]/)).toBeVisible({
    timeout: 30_000,
  });
});
