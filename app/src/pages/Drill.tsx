import { t } from "../lib/i18n";
import { useMemo, useState } from "react";
import { getPattern, patterns, problems } from "../content";
import { recordReview, useAllProgress } from "../lib/db";
import { href } from "../lib/router";
import { hash, startOfDay } from "../lib/session";
import { TopBar } from "../components/Shell";
import { Markdown, InlineMarkdown } from "../components/Markdown";
import { shuffle } from "../components/review/formats";
import { Button, Chip, cx } from "../components/ui";

const ROUND = 10;

/** Pattern ID drill (SPEC §9.1): statements in a row, name the pattern of each. Problems you've met come first. */
export function Drill({ pattern }: { pattern?: string }) {
  const progress = useAllProgress();
  const [seed] = useState(() => hash(String(startOfDay()) + (pattern ?? "")) ^ Date.now());
  const items = useMemo(() => {
    const ids = Object.keys(problems).filter((id) => problems[id].pattern_quiz?.length && (!pattern || problems[id].pattern === pattern));
    const seen = ids.filter((id) => progress[id] && progress[id].status !== "new");
    const rest = ids.filter((id) => !seen.includes(id));
    return [...shuffle(seen, seed), ...shuffle(rest, seed + 1)].slice(0, ROUND);
    // Only reshuffle when the filter changes, not every time progress is written.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pattern, seed, Object.keys(progress).length > 0]);
  const [i, setI] = useState(0);
  const [picked, setPicked] = useState<number | undefined>();
  const [score, setScore] = useState(0);
  const title = pattern ? getPattern(pattern)?.title : undefined;

  if (!items.length) return <div><TopBar /><p className="p-6">{t("No problems to drill yet.")}</p></div>;
  const finished = i >= items.length;
  const p = finished ? undefined : problems[items[i]];
  const opts = p ? shuffle(p.pattern_quiz!, seed + i) : [];
  const choose = (k: number) => {
    if (picked !== undefined || !p) return;
    setPicked(k);
    const ok = !!opts[k].correct;
    if (ok) setScore(score + 1);
    recordReview(p.id, "pattern-id", ok ? 3 : 1, false);
  };
  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-3xl flex-col gap-4 px-4 py-6">
        <div className="flex items-center gap-2">
          <Chip tone="accent">{t("Pattern ID")}</Chip>
          <h1 className="text-lg font-semibold">{title ? t("{title} drill", { title }) : t("Which pattern?")}</h1>
          <span className="ml-auto font-mono text-sm text-muted">{Math.min(i + 1, items.length)}/{items.length} · {t("{s} right", { s: score })}</span>
        </div>
        {finished ? (
          <section className="rounded-xl border border-line bg-surface p-5">
            <p className="text-lg font-semibold">{t("{s} of {n} right.", { s: score, n: items.length })}</p>
            <p className="mt-1 text-sm text-muted">{t("Recognition is most of the battle. Missed ones count against that pattern on the heatmap.")}</p>
            <div className="mt-3 flex gap-2">
              <Button variant="primary" onClick={() => { setI(0); setScore(0); setPicked(undefined); }}>{t("Another round")}</Button>
              <a href={href.today()}><Button>{t("Back to today")}</Button></a>
            </div>
          </section>
        ) : p && (
          <>
            <section className="rounded-xl border border-line bg-surface p-4">
              <Markdown text={p.statement.split("\n\n")[0]} />
            </section>
            <div className="flex flex-col gap-2">
              {opts.map((o, k) => {
                const chosen = picked === k;
                const reveal = picked !== undefined;
                return (
                  <div key={k}>
                    <button onClick={() => choose(k)} disabled={reveal}
                      className={cx("w-full rounded-md border px-3 py-2 text-left text-sm",
                        reveal && o.correct ? "border-ok bg-ok/10" : chosen ? "border-bad bg-bad/10" : "border-line hover:border-line-strong")}>
                      {getPattern(o.pattern ?? "")?.title ?? o.pattern}
                    </button>
                    {reveal && (chosen || o.correct) && <p className="mt-1 px-1 text-sm text-muted"><InlineMarkdown text={o.why} /></p>}
                  </div>
                );
              })}
            </div>
            {picked !== undefined && (
              <div className="flex items-center gap-3">
                <Button variant="primary" onClick={() => { setI(i + 1); setPicked(undefined); }}>{i + 1 < items.length ? t("Next →") : t("Finish")}</Button>
                <span className="text-sm text-muted">{t("It was")} <a className="underline" href={href.problem(p.id)}>{p.title}</a>.</span>
              </div>
            )}
          </>
        )}
        {!pattern && (
          <p className="text-xs text-faint">{t("Drill one pattern:")} {patterns.filter((pt) => pt.problems.some((s) => s.id in problems)).map((pt, k) => (
            <span key={pt.id}>{k > 0 && " · "}<a className="underline" href={href.drill(pt.id)}>{pt.title}</a></span>
          ))}</p>
        )}
      </main>
    </div>
  );
}
