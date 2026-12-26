import { createHash } from "node:crypto";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { defineConfig, devices } from "@playwright/test";

// At least 24 characters, like a real token; the API refuses a shorter one.
const TOKEN = "e2e-token-0123456789abcdef01234567";
const API_PORT = process.env.SKYLAR_E2E_PORT ?? "8000";
const API_URL = `http://127.0.0.1:${API_PORT}`;
const REAL_M12 = process.env.SKYLAR_E2E_REAL_M12 === "1";
const M12_PORT = process.env.SKYLAR_E2E_M12_PORT ?? "8823";
const M12_URL = `http://127.0.0.1:${M12_PORT}`;
const M12_DATA = mkdtempSync(join(tmpdir(), "skylar-e2e-m12-"));
const REAL_LLM = process.env.SKYLAR_E2E_REAL_LLM === "1";
const LLM_PORT = process.env.SKYLAR_E2E_LLM_PORT ?? "8802";
const LLM_URL = `http://127.0.0.1:${LLM_PORT}`;
const LLM_DATA = mkdtempSync(join(tmpdir(), "skylar-e2e-llm-"));
const M12_TOKEN_HASH = createHash("sha256").update(TOKEN).digest("hex");
const backendEnv: Record<string, string> = {
  SKYLAR_E2E_TOKEN: TOKEN,
  SKYLAR_E2E_PORT: API_PORT,
};
if (REAL_M12) {
  backendEnv.SKYLAR_E2E_REAL_M12 = "1";
  backendEnv.SKYLAR_E2E_M12_URL = M12_URL;
}
if (REAL_LLM) {
  backendEnv.SKYLAR_E2E_REAL_LLM = "1";
  backendEnv.SKYLAR_E2E_LLM_URL = LLM_URL;
}

const webServer = [
  {
    // Fake provider, temporary database, the same token the browser uses.
    command: "cd backend && uv run python scripts/e2e_server.py",
    cwd: "..",
    // `/` is public; `/health` would wait forever on a 401 without the token.
    url: `${API_URL}/`,
    env: backendEnv,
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
];

if (REAL_M12) {
  webServer.unshift({
    command: "cd modules/skylar-module-software-engineering && uv run skylar-module-software-engineering",
    cwd: "..",
    url: `${M12_URL}/health`,
    env: {
      MODULE_SOFTWARE_ENGINEERING_TOKEN_HASH: M12_TOKEN_HASH,
      MODULE_SOFTWARE_ENGINEERING_DATA_DIR: M12_DATA,
      MODULE_SOFTWARE_ENGINEERING_PORT: M12_PORT,
    },
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
  });
}

if (REAL_LLM) {
  webServer.unshift({
    command: "cd modules/skylar-module-llm && uv run skylar-module-llm",
    cwd: "..",
    url: `${LLM_URL}/health`,
    env: {
      MODULE_LLM_TOKEN_HASH: M12_TOKEN_HASH,
      MODULE_LLM_DATA_DIR: LLM_DATA,
      MODULE_LLM_PORT: LLM_PORT,
      MODULE_LLM_PROVIDER: "fake",
      MODULE_LLM_MODEL: "fake-1",
    },
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
  });
}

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
  webServer,
});
