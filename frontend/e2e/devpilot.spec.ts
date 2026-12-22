import { expect, test } from "@playwright/test";

const TOKEN = "e2e-token-0123456789abcdef01234567";

test.beforeEach(async ({ page }) => {
  await page.addInitScript((token) => sessionStorage.setItem("skylar.token", token), TOKEN);
});

test("scans the sample repo, opens a saved report and compares two scans", async ({ page }) => {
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
