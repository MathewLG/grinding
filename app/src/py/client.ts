// Main-thread client for the Python worker: lazy start, request/response, timeouts with respawn.
import { content } from "../content";
import type { Growth, OwnTrace, Problem, RunResult, SmallFailure, VizFrame } from "../types";

type Pending = { resolve: (json: string) => void; reject: (e: Error) => void; onProgress?: (t: string) => void };
export type PyState = "idle" | "loading" | "ready" | "error";

const RUN_TIMEOUT_MS = 10_000;
const SUBMIT_TIMEOUT_MS = 20_000;

class PythonClient {
  private worker: Worker | null = null;
  private ready: Promise<void> | null = null;
  private pending = new Map<number, Pending>();
  private nextId = 1;
  private listeners = new Set<(s: PyState) => void>();
  state: PyState = "idle";

  subscribe(fn: (s: PyState) => void): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  private setState(s: PyState) {
    this.state = s;
    this.listeners.forEach((fn) => fn(s));
  }

  /** Start loading Pyodide (idempotent). */
  warmUp(): Promise<void> {
    if (this.ready) return this.ready;
    this.setState("loading");
    const worker = new Worker(new URL("./worker.ts", import.meta.url), { type: "module" });
    this.worker = worker;
    this.ready = new Promise<void>((resolve, reject) => {
      worker.onmessage = (e: MessageEvent) => {
        const msg = e.data;
        if (msg.type === "ready") {
          this.setState("ready");
          resolve();
        } else if (msg.type === "progress") {
          this.pending.get(msg.id)?.onProgress?.(msg.test);
        } else if (msg.type === "result") {
          this.pending.get(msg.id)?.resolve(msg.json);
          this.pending.delete(msg.id);
        } else if (msg.type === "error") {
          if (msg.id === undefined) {
            this.setState("error");
            reject(new Error(msg.message));
          } else {
            this.pending.get(msg.id)?.reject(new Error(msg.message));
            this.pending.delete(msg.id);
          }
        }
      };
      worker.onerror = (e) => {
        this.setState("error");
        reject(new Error(e.message || "Python worker failed to start"));
      };
    });
    worker.postMessage({ type: "init", base: new URL(import.meta.env.BASE_URL, location.href).href, harness: content.harness });
    return this.ready;
  }

  /** Kill a stuck worker and start a fresh one in the background. */
  private restart() {
    this.worker?.terminate();
    this.worker = null;
    this.ready = null;
    for (const p of this.pending.values()) p.reject(new Error("restarted"));
    this.pending.clear();
    this.setState("idle");
    void this.warmUp().catch(() => undefined);
  }

  private async request(msg: Record<string, unknown>, timeoutMs: number, onProgress?: (t: string) => void): Promise<string> {
    await this.warmUp();
    const id = this.nextId++;
    return new Promise<string>((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new TimeoutError());
        this.restart();
      }, timeoutMs);
      this.pending.set(id, {
        resolve: (json) => { clearTimeout(timer); resolve(json); },
        reject: (e) => { clearTimeout(timer); reject(e); },
        onProgress,
      });
      this.worker!.postMessage({ ...msg, id });
    });
  }

  async run(problem: Problem, code: string, mode: "run" | "submit", custom: Record<string, unknown>[] = []): Promise<RunResult> {
    let lastTest: string | undefined;
    try {
      const json = await this.request(
        { type: "run", spec: JSON.stringify(problem.spec), code, mode, custom: JSON.stringify(custom) },
        mode === "submit" ? SUBMIT_TIMEOUT_MS : RUN_TIMEOUT_MS,
        (t) => { lastTest = t; },
      );
      return JSON.parse(json) as RunResult;
    } catch (e) {
      if (e instanceof TimeoutError) {
        return { status: "tle", mode, tests: [], timedOutTest: lastTest };
      }
      throw e;
    }
  }

  /** Smallest generated input the code gets wrong (null if none found or on any problem). */
  async shrink(problem: Problem, code: string): Promise<SmallFailure | null> {
    if (!problem.spec.generator) return null;
    try {
      const json = await this.request({ type: "shrink", spec: JSON.stringify(problem.spec), code }, 6_000);
      const f = JSON.parse(json) as SmallFailure | null;
      return f && { ...f, code };
    } catch {
      return null;
    }
  }

  /** Compare mode: time the brute force and the reference on the same generated inputs as n grows. */
  async race(problem: Problem): Promise<Growth | { error: string }> {
    if (!problem.brute) return { error: "This problem has no brute force to compare." };
    try {
      const json = await this.request({ type: "race", spec: JSON.stringify(problem.spec), brute: problem.brute }, SUBMIT_TIMEOUT_MS);
      return JSON.parse(json);
    } catch (e) {
      if (e instanceof TimeoutError) return { error: "The comparison took too long on this device." };
      return { error: e instanceof Error ? e.message : String(e) };
    }
  }

  /** Run the learner's code with the tracer on one input, and find where it first differs from the reference. */
  async traceOwn(problem: Problem, code: string, input: Record<string, unknown>): Promise<OwnTrace | { error: string }> {
    try {
      const json = await this.request({ type: "trace", spec: JSON.stringify(problem.spec), code, input: JSON.stringify(input) }, RUN_TIMEOUT_MS);
      const out = JSON.parse(json);
      return "error" in out ? out : { ...out, code };
    } catch (e) {
      if (e instanceof TimeoutError) return { error: "Your code ran too long to draw. Does it loop forever on this input?" };
      return { error: e instanceof Error ? e.message : String(e) };
    }
  }

  async visualize(problem: Problem, input: Record<string, unknown>): Promise<{ frames: VizFrame[]; result: unknown } | { error: string }> {
    if (!problem.viz_code) return { error: "This problem has no visualization yet." };
    try {
      const json = await this.request(
        { type: "viz", vizCode: problem.viz_code, solution: problem.solution, params: JSON.stringify(problem.spec.params), input: JSON.stringify(input), returns: problem.spec.returns ?? "" },
        RUN_TIMEOUT_MS,
      );
      return JSON.parse(json);
    } catch (e) {
      if (e instanceof TimeoutError) return { error: "The visualization took too long. Try a smaller input." };
      return { error: e instanceof Error ? e.message : String(e) };
    }
  }
}

class TimeoutError extends Error {
  constructor() { super("timeout"); }
}

export const python = new PythonClient();
