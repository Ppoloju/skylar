import { expect, test } from "@playwright/test";

const TOKEN = "e2e-token-0123456789abcdef01234567";

test.beforeEach(async ({ page }) => {
  // The token lives in sessionStorage, not localStorage: one browser session.
  await page.addInitScript((token) => sessionStorage.setItem("skylar.token", token), TOKEN);
});

test("the manifest and icons are served for an installed app", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator('link[rel="manifest"]')).toHaveAttribute("href", "/manifest.webmanifest");
  await expect(page.locator('meta[name="theme-color"]')).toHaveAttribute("content", "#0f1218");

  const response = await page.request.get("/manifest.webmanifest");
  expect(response.ok()).toBe(true);
  expect(response.headers()["content-type"]).toContain("application/manifest+json");
  const manifest = (await response.json()) as {
    name: string;
    display: string;
    start_url: string;
    icons: { src: string; sizes: string; type: string; purpose: string }[];
  };
  expect(manifest.name).toBe("SKYLAR");
  expect(manifest.display).toBe("standalone");
  expect(manifest.start_url).toBe("/");
  expect(manifest.icons.map((icon) => icon.sizes)).toContain("192x192");
  expect(manifest.icons.map((icon) => icon.sizes)).toContain("512x512");
  expect(manifest.icons.some((icon) => icon.purpose === "maskable")).toBe(true);

  for (const icon of manifest.icons) {
    const iconResponse = await page.request.get(icon.src);
    expect(iconResponse.ok()).toBe(true);
    expect(iconResponse.headers()["content-type"]).toBe("image/png");
  }
});

test("Chromium reports no installability error", async ({ page, context }) => {
  await page.goto("/");
  await page.evaluate(async () => {
    await navigator.serviceWorker.ready;
  });

  const cdp = await context.newCDPSession(page);
  const manifest = await cdp.send("Page.getAppManifest");
  expect(manifest.errors).toEqual([]);
  const result = await cdp.send("Page.getInstallabilityErrors");
  expect(result.installabilityErrors).toEqual([]);
});

test("the worker caches only the app shell and shows the offline page", async ({
  page,
  context,
}) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "SKYLAR" })).toBeVisible();

  // Use the app first, so chat traffic exists and must stay out of the cache.
  await page.getByLabel("Message").fill("offline check");
  await page.getByRole("button", { name: "Send" }).click();
  await expect(page.getByText(/Saved/)).toBeVisible();

  await expect
    .poll(() =>
      page.evaluate(async () => {
        const registration = await navigator.serviceWorker.ready;
        return registration.active !== null && navigator.serviceWorker.controller !== null;
      }),
    )
    .toBe(true);

  const cachedPaths = await page.evaluate(async () => {
    const paths: string[] = [];
    for (const name of await caches.keys()) {
      const cache = await caches.open(name);
      for (const request of await cache.keys()) {
        paths.push(new URL(request.url).pathname);
      }
    }
    return paths;
  });
  expect(cachedPaths).toContain("/offline.html");
  expect(cachedPaths).toContain("/manifest.webmanifest");
  expect(cachedPaths).toContain("/icons/icon-192.png");
  for (const path of cachedPaths) {
    expect(path.startsWith("/api/")).toBe(false);
    expect(["/health", "/version"].includes(path)).toBe(false);
  }

  await context.setOffline(true);
  await page.reload();
  await expect(page.getByRole("heading", { name: "SKYLAR is offline" })).toBeVisible();
  await expect(page.getByText("SKYLAR cannot reach its backend right now.")).toBeVisible();
  await context.setOffline(false);
});
