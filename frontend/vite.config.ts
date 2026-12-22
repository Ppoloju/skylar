import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// One origin in production: FastAPI serves the built app. In development and
// preview, these proxies stand in for that single origin, so the browser never
// needs CORS and the token is never sent cross-site.
const API = process.env.SKYLAR_API_URL || "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "127.0.0.1",
    port: 5173,
    strictPort: true,
    proxy: { "/api": API, "/health": API, "/version": API },
  },
  build: {
    // The second page is a test harness for the audio analyser (6B.10).
    rollupOptions: { input: { main: "index.html", mouth: "e2e/mouth.html" } },
  },
  preview: {
    host: "127.0.0.1",
    port: 4173,
    strictPort: true,
    proxy: { "/api": API, "/health": API, "/version": API },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["src/test/setup.ts"],
    exclude: ["e2e/**", "node_modules/**"],
  },
});
