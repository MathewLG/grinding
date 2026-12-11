import { t } from "../lib/i18n";
import type { Problem } from "../types";
import { climbTo } from "../lib/db";
import { Markdown } from "./Markdown";
import { Button, Chip, cx } from "./ui";

export const RUNGS = [
  { n: 1, title: t("Nudge"), cost: t("small") },
  { n: 2, title: t("Pattern & approach"), cost: t("medium") },
  { n: 3, title: t("Pseudocode"), cost: t("large") },
  { n: 4, title: t("Scaffold + visualization"), cost: t("large") },
  { n: 5, title: t("Guided walkthrough + lesson"), cost: t("learned, not solved") },
  { n: 6, title: t("Full solution"), cost: t("learned, not solved") },
] as const;

export const VIZ_RUNG = 4;
export const LESSON_RUNG = 5;

/** The support ladder (SPEC §8). Rungs open one at a time; every rung used is recorded. */
export function Ladder({ problem, rung, onLoadScaffold }: { problem: Problem; rung: number; onLoadScaffold: (code: string) => void }) {
  const next = RUNGS.find((r) => r.n === rung + 1);
  return (
    <div className="flex flex-col gap-3">
      <p className="text-sm text-muted">
        {t("Stuck? Take one step at a time. Rungs 1–4 still count as a solve; rungs 5–6 count as")} <i>{t("learned")}</i>{t(", and the problem comes back for an unaided retry.")}{" "}
        {rung === 0 && t("You haven't used any help on this attempt.")}
      </p>
      {RUNGS.filter((r) => r.n <= rung).map((r) => (
        <section key={r.n} className="rounded-lg border border-line bg-surface p-4">
          <div className="mb-2 flex items-center gap-2">
            <span className="flex h-6 w-6 items-center justify-center rounded-full bg-raised font-mono text-xs text-accent">{r.n}</span>
            <h3 className="font-semibold">{r.title}</h3>
          </div>
          <RungBody problem={problem} n={r.n} onLoadScaffold={onLoadScaffold} />
        </section>
      ))}
      {next && (
        <Button variant="secondary" className="self-start" onClick={() => climbTo(problem.id, next.n)}>
          {t("Show rung {n}: {title}", { n: next.n, title: next.title })} <Chip tone={next.n >= 5 ? "warn" : "default"}>{next.cost}</Chip>
        </Button>
      )}
    </div>
  );
}

function RungBody({ problem, n, onLoadScaffold }: { problem: Problem; n: number; onLoadScaffold: (code: string) => void }) {
  switch (n) {
    case 1:
      return <Markdown text={problem.hints[0] ?? problem.recognition} />;
    case 2:
      return (
        <div className="flex flex-col gap-2">
          <Markdown text={problem.hints[1] ?? ""} />
          <p className="text-sm"><Chip tone="accent">{problem.pattern}</Chip> {problem.subpattern && <Chip>{problem.subpattern}</Chip>}</p>
          <Markdown text={problem.recognition} />
        </div>
      );
    case 3:
      return (
        <div className="flex flex-col gap-2">
          {problem.hints[2] && <Markdown text={problem.hints[2]} />}
          {problem.pseudocode && <Markdown text={problem.pseudocode} />}
        </div>
      );
    case 4:
      return (
        <div className="flex flex-col gap-2">
          <p className="text-sm text-muted">{t("Fill in the")} <code className="font-mono text-ptr">___</code> {t("blanks. The")} <b className="text-ink">{t("Visualize")}</b> {t("tab is now unlocked: watch the idea run before you write it.")}</p>
          {problem.scaffold && <Markdown text={"```python\n" + problem.scaffold + "```"} />}
          {problem.scaffold && <Button className="self-start" onClick={() => onLoadScaffold(problem.scaffold!)}>{t("Load scaffold into the editor")}</Button>}
        </div>
      );
    case 5:
      return <Walkthrough problem={problem} />;
    case 6:
      return (
        <div className="flex flex-col gap-2">
          <Markdown text={"```python\n" + problem.solution + "```"} />
          <p className="text-sm text-muted">{t("Now")} <b className="text-ink">{t("type it yourself")}</b> {t("in the editor without looking. Paste is disabled for this rung. Typing it builds the memory; copying doesn't.")}</p>
        </div>
      );
    default:
      return null;
  }
}

function Walkthrough({ problem }: { problem: Problem }) {
  const steps = problem.walkthrough ?? [];
  return (
    <ol className="flex flex-col gap-4">
      {steps.map((s, i) => (
        <li key={i} className="flex flex-col gap-1.5">
          <div className="text-sm font-semibold"><span className="mr-2 font-mono text-accent">{i + 1}.</span>{s.title}</div>
          <Markdown text={s.explain} className="text-sm text-muted" />
          <Markdown text={"```python\n" + highlightNew(s.code, i > 0 ? steps[i - 1].code : "") + "```"} />
        </li>
      ))}
    </ol>
  );
}

/** Mark lines added since the previous step with a trailing comment. */
function highlightNew(code: string, prev: string): string {
  const before = new Set(prev.split("\n").map((l) => l.trimEnd()));
  return code.split("\n").map((l) => (l.trim() && !before.has(l.trimEnd()) ? `${l}  # ← new` : l)).join("\n").replace(/\s+$/, "") + "\n";
}

export function RungMeter({ rung }: { rung: number }) {
  return (
    <div className="flex items-center gap-1" title={rung === 0 ? t("No help used") : t("Help used: rung {n} of 6", { n: rung })} role="img" aria-label={t("Help used: rung {n} of 6", { n: rung })}>
      {[1, 2, 3, 4, 5, 6].map((n) => (
        <span key={n} className={cx("h-1.5 w-3 rounded-full", n <= rung ? (n >= 5 ? "bg-warn" : "bg-accent") : "bg-line")} />
      ))}
    </div>
  );
}
