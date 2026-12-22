import { defineConfig, devices } from "@playwright/test";

// At least 24 characters, like a real token; the API refuses a shorter one.
const TOKEN = "e2e-token-0123456789abcdef01234567";
const API_PORT = process.env.SKYLAR_E2E_PORT ?? "8000";
const API_URL = `http://127.0.0.1:${API_PORT}`;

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
      url: `${API_URL}/`,
      env: { SKYLAR_E2E_TOKEN: TOKEN, SKYLAR_E2E_PORT: API_PORT },
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
    {
      command: "npm run build && npm run preview -- --host 127.0.0.1 --port 4173 --strictPort",
      url: "http://127.0.0.1:4173",
      env: { SKYLAR_API_URL: API_URL },
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
  ],
});
