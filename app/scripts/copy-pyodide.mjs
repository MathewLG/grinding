// Copy the Pyodide runtime into public/pyodide so it is self-hosted (offline, no CDN).
import { cpSync, existsSync, mkdirSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "..", "node_modules", "pyodide");
const dest = join(here, "..", "public", "pyodide");
const keep = (f) => /\.(mjs|wasm|zip|json)$/.test(f) && f !== "package.json";

if (!existsSync(src)) throw new Error("pyodide is not installed: run npm install");
mkdirSync(dest, { recursive: true });
for (const f of readdirSync(src).filter(keep)) cpSync(join(src, f), join(dest, f));
console.log("Copied Pyodide runtime to public/pyodide");
