import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { CommandPalette } from "./components/CommandPalette";
import "./index.css";
import { startSync } from "./lib/sync";
import { registerServiceWorker } from "./pwa/register";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
    <CommandPalette />
  </StrictMode>,
);

startSync();
registerServiceWorker();
