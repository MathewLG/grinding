import { patterns, problems } from "../content";
import type { Attempt, ProblemProgress } from "../lib/db";
import { href } from "../lib/router";
import { patternAccuracy } from "../lib/session";
import { masteryLevel } from "../lib/srs";

/** Pattern mastery heatmap (SPEC §9.1): one tile per pattern, shaded by average mastery 0–5 over its problems,
 * with pattern-ID accuracy underneath. Tapping a tile starts a drill of that pattern. */
export function Heatmap({ progress, attempts }: { progress: Record<string, ProblemProgress>; attempts: Attempt[] }) {
  const acc = patternAccuracy(attempts);
  return (
    <section className="flex flex-col gap-2">
      <div className="flex items-baseline justify-between">
        <h2 className="text-lg font-semibold">Mastery</h2>
        <span className="text-xs text-faint">0 new · 3 solved · 5 mastered and retained · tap to drill</span>
      </div>
      <div className="grid grid-cols-3 gap-1.5 sm:grid-cols-6">
        {patterns.map((p) => {
          const levels = p.problems.map((s) => masteryLevel(progress[s.id]));
          const avg = levels.reduce((a, b) => a + b, 0) / Math.max(1, levels.length);
          const a = acc[p.id];
          const playable = p.problems.some((s) => s.id in problems);
          const label = `${p.title}: mastery ${avg.toFixed(1)} of 5${a ? `, pattern ID ${a.right} of ${a.total}` : ""}`;
          const body = (
            <>
              <div className="truncate text-[11px] font-medium">{p.title}</div>
              <div className="font-mono text-[10px] text-muted"><span className="sr-only">mastery </span>{avg.toFixed(1)}<span className="sr-only"> of 5</span>{a ? <> · <span className="sr-only">pattern </span>ID {Math.round((a.right / a.total) * 100)}%</> : ""}</div>
            </>
          );
          const style = { backgroundColor: `color-mix(in srgb, var(--color-ok) ${Math.round((avg / 5) * 70)}%, var(--color-surface))` };
          return playable ? (
            <a key={p.id} href={href.drill(p.id)} title={label} style={style}
              className="rounded-md border border-line p-2 hover:border-line-strong">{body}</a>
          ) : (
            <div key={p.id} title={label} style={style} className="rounded-md border border-line p-2 opacity-60">{body}</div>
          );
        })}
      </div>
    </section>
  );
}
