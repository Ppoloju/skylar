import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import App from "./App";
import "./styles.css";

const root = document.getElementById("root");
if (root === null) {
  throw new Error("the page has no #root element");
}

createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
);

// Phase 12.5: cache the app shell and show the offline page when the backend
// cannot be reached. The build serves the worker from the same origin.
if ("serviceWorker" in navigator && import.meta.env.PROD) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/sw.js").catch(() => {
      // The app still works online without a service worker.
    });
  });
}
