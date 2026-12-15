import { defineConfig, devices } from "@playwright/test";

// At least 24 characters, like a real token; the API refuses a shorter one.
const TOKEN = "e2e-token-0123456789abcdef01234567";

export default defineConfig({
  testDir: "./e2e",
  timeout: 30_000,
  expect: { timeout: 10_000 },
  fullyParallel: false,
  workers: 1,
  reporter: process.env.CI ? "github" : "list",
  use: {
    baseURL: "http://127.0.0.1:4173",
    trace: "retain-on-failure",
  },
  // Phase 12.1: every browser test runs once at desktop size and once at phone size.
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    {
      name: "phone",
      use: { ...devices["Desktop Chrome"], viewport: { width: 360, height: 740 }, hasTouch: true },
    },
  ],
  webServer: [
    {
      // Fake provider, temporary database, the same token the browser uses.
      command: "cd backend && uv run python scripts/e2e_server.py",
      cwd: "..",
      // `/` is public; `/health` would wait forever on a 401 without the token.
      url: "http://127.0.0.1:8000/",
      env: { SKYLAR_E2E_TOKEN: TOKEN },
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
    {
      command: "npm run build && npm run preview -- --host 127.0.0.1 --port 4173 --strictPort",
      url: "http://127.0.0.1:4173",
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
  ],
});
