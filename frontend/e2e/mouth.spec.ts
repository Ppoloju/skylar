import { expect, test } from "@playwright/test";

/**
 * Phase 6B.10: the level that opens the avatar's mouth comes from a real audio
 * element in a browser, not from a value the test made up.
 */

const peak = async (page: import("@playwright/test").Page) =>
  Number(await page.locator("#mouth").getAttribute("data-peak"));

const frames = async (page: import("@playwright/test").Page) =>
  Number(await page.locator("#mouth").getAttribute("data-frames"));

test("the analyser hears a playing tone and shuts on silence", async ({ page }) => {
  await page.goto("/e2e/mouth.html");
  await page.getByRole("button", { name: "Play tone" }).click();

  // The mouth opens: the analyser reports real loudness from the playing clip.
  await expect.poll(() => peak(page), { timeout: 10_000 }).toBeGreaterThan(0.1);
  await expect.poll(() => frames(page), { timeout: 10_000 }).toBeGreaterThan(5);

  // The clip ends, the analyser closes the mouth again.
  await expect
    .poll(async () => page.locator("#mouth").getAttribute("data-level"), { timeout: 10_000 })
    .toBe("0.0000");
});

test("a silent clip keeps the mouth closed", async ({ page }) => {
  await page.goto("/e2e/mouth.html");
  await page.getByRole("button", { name: "Play silence" }).click();

  // Frames arrive, but every sample is centred, so the level stays at zero.
  await expect.poll(() => frames(page), { timeout: 10_000 }).toBeGreaterThan(5);
  expect(await peak(page)).toBeLessThan(0.01);
});
