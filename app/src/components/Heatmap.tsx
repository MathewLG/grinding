import { t } from "../lib/i18n";
import { patterns, problems } from "../content";
import type { Attempt, ProblemProgress } from "../lib/db";
import { href } from "../lib/router";
import { patternAccuracy } from "../lib/session";
import { masteryLevel } from "../lib/srs";

/** Pattern mastery heatmap (SPEC §9.1): one tile per pattern, shaded by average mastery 0–5 over its problems,
 * with pattern-ID accuracy underneath. Tapping a tile starts a drill of that pattern. */
const shade = (level: number) => ({ backgroundColor: `color-mix(in srgb, var(--color-ok) ${Math.round((level / 5) * 70)}%, var(--color-surface))` });

export function Heatmap({ progress, attempts }: { progress: Record<string, ProblemProgress>; attempts: Attempt[] }) {
  const acc = patternAccuracy(attempts);
  return (
    <section className="flex flex-col gap-2">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <h2 className="text-lg font-semibold">{t("Mastery")}</h2>
        <span className="flex items-center gap-1.5 text-xs text-faint" aria-hidden="true">
          {t("new")} {[0, 1, 2, 3, 4, 5].map((l) => <span key={l} className="inline-block h-3 w-3 rounded-sm border border-line" style={shade(l)} />)} {t("mastered")}
        </span>
      </div>
      <p className="-mt-1 text-xs text-muted">{t("Each tile is a pattern, darker as you master its problems (0 new, 3 solved, 5 mastered and retained). Tap one for a quick pattern-recognition drill.")}</p>
      <div className="grid grid-cols-3 gap-1.5 sm:grid-cols-6">
        {patterns.map((p) => {
          const levels = p.problems.map((s) => masteryLevel(progress[s.id]));
          const avg = levels.reduce((a, b) => a + b, 0) / Math.max(1, levels.length);
          const a = acc[p.id];
          const playable = p.problems.some((s) => s.id in problems);
          const label = `${p.title}: ${t("mastery {v} of 5", { v: avg.toFixed(1) })}${a ? `, ${t("pattern ID {r} of {n}", { r: a.right, n: a.total })}` : ""}`;
          const body = (
            <>
              <div className="truncate text-[11px] font-medium">{p.title}</div>
              <div className="font-mono text-[10px] text-muted"><span className="sr-only">{t("mastery")} </span>{avg.toFixed(1)}<span className="sr-only"> {t("of 5")}</span>{a ? <> · <span className="sr-only">{t("pattern")} </span>ID {Math.round((a.right / a.total) * 100)}%</> : ""}</div>
            </>
          );
          const style = shade(avg);
          return playable ? (
            <a key={p.id} href={href.drill(p.id)} title={label} style={style}
              className="group rounded-md border border-line p-2 hover:border-accent/60">{body}<div className="mt-0.5 text-[10px] text-accent opacity-0 transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100">{t("Drill →")}</div></a>
          ) : (
            <div key={p.id} title={label} style={style} className="rounded-md border border-line p-2 opacity-60">{body}</div>
          );
        })}
      </div>
    </section>
  );
}
