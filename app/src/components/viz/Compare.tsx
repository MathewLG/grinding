import { useState } from "react";
import type { Growth, Problem } from "../../types";
import { python } from "../../py/client";
import { GrowthChart } from "../GrowthChart";
import { Button, Spinner } from "../ui";

const fmtMs = (t: number) => (t >= 100 ? t.toFixed(0) : t >= 1 ? t.toFixed(1) : t.toFixed(2));

const ratio = (b: number, r: number) => { const x = b / Math.max(r, 1e-3); return x >= 10 ? Math.round(x).toLocaleString() : x.toFixed(1); };

/**
 * Compare mode (SPEC §6.2): the brute force and the reference race on the same generated inputs while n doubles.
 * We time them on this device instead of counting operations: a brute force that leans on fast built-ins can run
 * fewer Python lines and still lose badly, and time is what the interviewer's "will it pass?" is about.
 */
export function Compare({ problem }: { problem: Problem }) {
  const [state, setState] = useState<"idle" | "running" | Growth | { error: string }>("idle");
  const cx = problem.complexity;
  const run = async () => {
    setState("running");
    setState(await python.race(problem));
  };

  return (
    <section className="flex flex-col gap-3 rounded-xl border border-line bg-surface p-4" aria-label="Compare brute force and optimal">
      <p className="text-sm text-muted">
        Both versions run on the same inputs, doubling n each time.
        {cx.brute && cx.solution && <> The brute force is {cx.brute.time}; the optimal is {cx.solution.time}.</>}
      </p>
      {state === "idle" && <div><Button onClick={run}>Race them</Button></div>}
      {state === "running" && <p className="flex items-center gap-2 text-sm text-muted"><Spinner /> Timing both on this device…</p>}
      {typeof state === "object" && "error" in state && <p className="text-sm text-muted">{state.error}</p>}
      {typeof state === "object" && "n" in state && (
        <>
          <table className="w-full max-w-md text-left text-xs">
            <thead className="text-faint">
              <tr><th className="py-1 font-normal">n</th><th className="font-normal">Brute force</th><th className="font-normal">Optimal</th><th className="font-normal">Slower by</th></tr>
            </thead>
            <tbody className="font-mono">
              {state.n.map((n, i) => (
                <tr key={n} className="border-t border-line">
                  <td className="py-1">{n.toLocaleString()}</td>
                  <td className="text-warn">{fmtMs(state.ms[i])} ms</td>
                  <td className="text-ok">{fmtMs(state.ref_ms[i])} ms</td>
                  <td>{ratio(state.ms[i], state.ref_ms[i])}×</td>
                </tr>
              ))}
            </tbody>
          </table>
          {state.n.length < 4 && <p className="text-xs text-faint">The brute force stopped early: the next size would have taken too long.</p>}
          <GrowthChart g={state} mine="Brute force" />
          <div><Button onClick={run}>Race again</Button></div>
        </>
      )}
    </section>
  );
}
