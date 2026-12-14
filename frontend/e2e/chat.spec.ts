import { expect, test } from "@playwright/test";

const TOKEN = "e2e-token-0123456789abcdef01234567";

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

test("the avatar shows thinking while a reply streams, then goes idle", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator('.skylar-avatar[data-pose="idle"]')).toBeVisible();
  await expect(page.getByText("Idle", { exact: true })).toBeVisible();

  await page.getByLabel("Message").fill("hello there");
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.locator('.skylar-avatar[data-pose="thinking"]')).toBeVisible();
  await expect(page.getByText("Thinking", { exact: true })).toBeVisible();
  await expect(page.getByText(/Saved/)).toBeVisible({ timeout: 15_000 });
  await expect(page.locator('.skylar-avatar[data-pose="idle"]')).toBeVisible();
});

test.describe("reduced motion", () => {
  test.use({ reducedMotion: "reduce" });

  test("the avatar holds its pose and still shows the status in words", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByText("Idle", { exact: true })).toBeVisible();

    const still = await page
      .locator(".skylar-avatar .float")
      .evaluate((element) => getComputedStyle(element).animationName);
    expect(still).toBe("none");
  });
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
