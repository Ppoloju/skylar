import { expect, test } from "@playwright/test";

const TOKEN = "e2e-token";

test.beforeEach(async ({ page }) => {
  // The token lives in sessionStorage, not localStorage: one browser session.
  await page.addInitScript((token) => sessionStorage.setItem("skylar.token", token), TOKEN);
});

test("a message streams back and is saved to the thread", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "SKYLAR" })).toBeVisible();

  await page.getByLabel("Message").fill("hello there");
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.getByText("hello there")).toBeVisible();
  await expect(page.getByText("Hello from the fake model.")).toBeVisible({ timeout: 15_000 });
  await expect(page.getByText(/Saved/)).toBeVisible();
});

test("phone width keeps the composer and the send button usable", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await page.goto("/");

  const composer = page.getByLabel("Message");
  await expect(composer).toBeVisible();
  const box = await page.getByRole("button", { name: "Send" }).boundingBox();
  expect(box).not.toBeNull();
  expect((box?.x ?? 0) + (box?.width ?? 0)).toBeLessThanOrEqual(360);
});
