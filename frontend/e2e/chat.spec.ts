import { expect, test } from "@playwright/test";

const TOKEN = "e2e-token-0123456789abcdef01234567";

test.beforeEach(async ({ page }) => {
  // The token lives in sessionStorage, not localStorage: one browser session.
  await page.addInitScript((token) => sessionStorage.setItem("skylar.token", token), TOKEN);
});

// The desktop and phone projects share one backend and one database, so each
// test uses its own words and checks the last answer in the log.
function uniqueWords(testInfo: { project: { name: string }; title: string }): string {
  return `hello there ${testInfo.project.name} ${testInfo.title}`;
}

test("a message streams back and is saved to the thread", async ({ page }, testInfo) => {
  const message = uniqueWords(testInfo);
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "SKYLAR" })).toBeVisible();

  await page.getByLabel("Message").fill(message);
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.getByText(message)).toBeVisible();
  const answer = page.locator(".log .msg.assistant").last();
  await expect(answer).toContainText("Hello from the fake model.", { timeout: 15_000 });
  await expect(page.getByText(/Saved/)).toBeVisible();
});

test("the avatar shows thinking while a reply streams, then goes idle", async ({
  page,
}, testInfo) => {
  const message = uniqueWords(testInfo);
  await page.goto("/");
  await expect(page.locator('.skylar-avatar[data-pose="idle"]')).toBeVisible();
  await expect(page.getByText("Idle", { exact: true })).toBeVisible();

  await page.getByLabel("Message").fill(message);
  await page.getByRole("button", { name: "Send" }).click();

  await expect(page.locator('.skylar-avatar[data-pose="thinking"]')).toBeVisible();
  await expect(page.getByText("Thinking", { exact: true })).toBeVisible();
  const answer = page.locator(".log .msg.assistant").last();
  await expect(answer).toContainText("Hello from the fake model.", { timeout: 15_000 });
  await expect(page.getByText(/Saved/)).toBeVisible();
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
