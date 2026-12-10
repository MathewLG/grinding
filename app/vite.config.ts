import { readdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// Strict CSP for the production build only (the dev server needs inline scripts and websockets).
const CSP = [
  "default-src 'self'",
  "script-src 'self' 'wasm-unsafe-eval'",
  "worker-src 'self' blob:",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "connect-src 'self'",
  "font-src 'self'",
].join("; ");

const csp = (): Plugin => ({
  name: "inject-csp",
  apply: "build",
  transformIndexHtml: (html) =>
    html.replace("<head>", `<head>\n    <meta http-equiv="Content-Security-Policy" content="${CSP}" />`),
});

// Emits sw.js with the list of built files to precache (src/pwa/sw-template.js).
const serviceWorker = (): Plugin => ({
  name: "emit-service-worker",
  apply: "build",
  generateBundle(_, bundle) {
    const files = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png",
      ...Object.keys(bundle).filter((f) => !f.endsWith(".map")).map((f) => `./${f}`)];
    const unique = [...new Set(files)].sort();
    const version = createHash("sha256").update(unique.join("\n")).digest("hex").slice(0, 12);
    const source = readFileSync(new URL("./src/pwa/sw-template.js", import.meta.url), "utf8")
      .replace('"__VERSION__"', JSON.stringify(version))
      .replace("__PRECACHE__", JSON.stringify(unique, null, 0))
      .replace("__PYODIDE__", JSON.stringify(readdirSync(new URL("./public/pyodide", import.meta.url)).map((f) => `./pyodide/${f}`)));
    this.emitFile({ type: "asset", fileName: "sw.js", source });
  },
});

export default defineConfig({
  plugins: [react(), tailwindcss(), csp(), serviceWorker()],
  base: "./",
  worker: { format: "es" },
  build: { target: "es2022", chunkSizeWarningLimit: 1500 },
});
