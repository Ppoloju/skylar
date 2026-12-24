import { expect, test } from "@playwright/test";
import type { Page } from "@playwright/test";

const TOKEN = "e2e-token-0123456789abcdef01234567";

const PENDING = {
  approvals: [
    {
      id: "e2e-approval-1",
      tool: "create_file",
      risk: "write",
      summary: '{"path":"notes.md","content":"a long summary that should wrap on a phone"}',
      status: "pending",
      requested_at: "2026-12-15T10:00:00+00:00",
      expires_at: "2099-12-15T10:05:00+00:00",
      decided_by: "",
    },
  ],
};

test.beforeEach(async ({ page }) => {
  await page.addInitScript((token) => sessionStorage.setItem("skylar.token", token), TOKEN);
});

async function expectInsideScreen(page: Page, locator: ReturnType<Page["getByRole"]>) {
  await expect(locator).toBeVisible();
  const box = await locator.boundingBox();
  const width = await page.evaluate(() => window.innerWidth);
  expect(box).not.toBeNull();
  expect((box?.x ?? 0) >= 0).toBeTruthy();
  expect((box?.x ?? 0) + (box?.width ?? 0)).toBeLessThanOrEqual(width + 1);
}

async function expectNoSidewaysScroll(page: Page) {
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(0);
}

test("chat, approvals and Stop stay reachable on the screen", async ({ page }) => {
  await page.route("**/api/approvals", (route) => route.fulfill({ json: PENDING }));

  await page.goto("/");
  await expect(page.getByLabel("Message")).toBeVisible();
  await expectNoSidewaysScroll(page);

  // The approval panel fits and its buttons are inside the screen.
  const approve = page.getByRole("button", { name: "Approve" });
  const deny = page.getByRole("button", { name: "Deny" });
  await expect(approve).toBeVisible();
  await expectInsideScreen(page, approve);
  await expectInsideScreen(page, deny);

  // Send a message; while it streams, Stop appears inside the screen.
  await page.getByLabel("Message").fill("hello there");
  await page.getByRole("button", { name: "Send" }).click();
  const stop = page.getByRole("button", { name: "Stop", exact: true });
  await expect(stop).toBeVisible();
  await expectInsideScreen(page, stop);
  await expectNoSidewaysScroll(page);

  // The composer stays docked above the bottom edge.
  const composer = await page.getByLabel("Message").boundingBox();
  const height = await page.evaluate(() => window.innerHeight);
  expect((composer?.y ?? height) + (composer?.height ?? 0)).toBeLessThanOrEqual(height + 1);
});

test("small screens use a drawer, a smaller avatar and a docked composer", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/");
  const avatar = page.locator(".skylar-avatar svg");
  await expect(avatar).toBeVisible();
  expect((await avatar.boundingBox())?.width).toBe(40);

  await page.setViewportSize({ width: 360, height: 740 });
  await expect.poll(async () => (await avatar.boundingBox())?.width).toBe(32);
  await expectNoSidewaysScroll(page);

  // The sidebar starts off screen. The Threads button opens it as a drawer,
  // and choosing New closes it again.
  const toggle = page.getByRole("button", { name: "Threads" });
  await expect(toggle).toBeVisible();
  const threads = page.locator("aside.threads");
  await expect.poll(async () => (await threads.boundingBox())?.x ?? 0).toBeLessThan(0);
  await toggle.click();
  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await expect.poll(async () => (await threads.boundingBox())?.x ?? -1).toBeGreaterThanOrEqual(-1);
  expect((await threads.boundingBox())?.x ?? 0).toBeGreaterThanOrEqual(-1);
  await page.getByRole("button", { name: "New", exact: true }).click();
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await expect.poll(async () => (await threads.boundingBox())?.x ?? 0).toBeLessThan(0);

  // A shorter viewport stands in for the on-screen keyboard: the composer
  // and Send must stay inside the visible area.
  await page.setViewportSize({ width: 360, height: 420 });
  const input = page.getByLabel("Message");
  const send = page.getByRole("button", { name: "Send" });
  await expect(input).toBeVisible();
  await expect(send).toBeVisible();
  const inputBox = await input.boundingBox();
  const sendBox = await send.boundingBox();
  expect(inputBox?.y ?? -1).toBeGreaterThanOrEqual(0);
  expect((inputBox?.y ?? 999) + (inputBox?.height ?? 0)).toBeLessThanOrEqual(421);
  expect(sendBox?.y ?? -1).toBeGreaterThanOrEqual(0);
  expect((sendBox?.y ?? 999) + (sendBox?.height ?? 0)).toBeLessThanOrEqual(421);
  await expectNoSidewaysScroll(page);
});
