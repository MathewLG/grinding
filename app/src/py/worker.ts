/// <reference lib="webworker" />
// Runs Python (Pyodide) off the main thread. The main thread may terminate this worker at any time (timeouts).

type InMsg =
  | { type: "init"; base: string; harness: Record<string, string> }
  | { type: "run"; id: number; spec: string; code: string; mode: string; custom: string }
  | { type: "viz"; id: number; vizCode: string; solution: string; params: string; input: string; returns: string }
  | { type: "shrink"; id: number; spec: string; code: string }
  | { type: "race"; id: number; spec: string; brute: string }
  | { type: "trace"; id: number; spec: string; code: string; input: string };

interface PyodideLike {
  FS: { mkdirTree(path: string): void; writeFile(path: string, data: string): void };
  runPython(code: string): unknown;
  globals: { get(name: string): (...args: unknown[]) => string };
}

let pyodide: PyodideLike | null = null;
let runJson: ((...args: unknown[]) => string) | null = null;
let vizJson: ((...args: unknown[]) => string) | null = null;
let shrinkJson: ((...args: unknown[]) => string) | null = null;
let raceJson: ((...args: unknown[]) => string) | null = null;
let traceJson: ((...args: unknown[]) => string) | null = null;

const post = (msg: unknown) => (self as unknown as DedicatedWorkerGlobalScope).postMessage(msg);

async function init(base: string, harness: Record<string, string>) {
  const url = new URL("pyodide/", base).href;
  const mod = await import(/* @vite-ignore */ `${url}pyodide.mjs`);
  pyodide = (await mod.loadPyodide({ indexURL: url })) as PyodideLike;
  pyodide.FS.mkdirTree("/home/pyodide/harness");
  for (const [name, code] of Object.entries(harness)) pyodide.FS.writeFile(`/home/pyodide/harness/${name}`, code);
  pyodide.runPython(`
import sys
if "/home/pyodide" not in sys.path:
    sys.path.insert(0, "/home/pyodide")
from harness.runner import run_json as _run_json
from harness.viz import run_viz_json as _viz_json
from harness.runner import shrink_json as _shrink_json
from harness.race import race_json as _race_json
from harness.trace import trace_json as _trace_json

def grinding_run(spec, code, mode, custom, js_progress):
    return _run_json(spec, code, mode, custom, lambda d: js_progress(d["test"]))
`);
  runJson = pyodide.globals.get("grinding_run");
  vizJson = pyodide.globals.get("_viz_json");
  shrinkJson = pyodide.globals.get("_shrink_json");
  raceJson = pyodide.globals.get("_race_json");
  traceJson = pyodide.globals.get("_trace_json");
  post({ type: "ready" });
}

self.onmessage = async (event: MessageEvent<InMsg>) => {
  const msg = event.data;
  try {
    if (msg.type === "init") {
      await init(msg.base, msg.harness);
    } else if (msg.type === "run") {
      if (!runJson) throw new Error("Python is not ready yet");
      const json = runJson(msg.spec, msg.code, msg.mode, msg.custom, (test: string) =>
        post({ type: "progress", id: msg.id, test }),
      );
      post({ type: "result", id: msg.id, json });
    } else if (msg.type === "viz") {
      if (!vizJson) throw new Error("Python is not ready yet");
      post({ type: "result", id: msg.id, json: vizJson(msg.vizCode, msg.solution, msg.params, msg.input, msg.returns) });
    } else if (msg.type === "shrink") {
      if (!shrinkJson) throw new Error("Python is not ready yet");
      post({ type: "result", id: msg.id, json: shrinkJson(msg.spec, msg.code) });
    } else if (msg.type === "race") {
      if (!raceJson) throw new Error("Python is not ready yet");
      post({ type: "result", id: msg.id, json: raceJson(msg.spec, msg.brute) });
    } else if (msg.type === "trace") {
      if (!traceJson) throw new Error("Python is not ready yet");
      post({ type: "result", id: msg.id, json: traceJson(msg.spec, msg.code, msg.input) });
    }
  } catch (err) {
    const id = "id" in msg ? msg.id : undefined;
    post({ type: "error", id, message: err instanceof Error ? err.message : String(err) });
  }
};
