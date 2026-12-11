import { t } from "../lib/i18n";
import { useMemo, useState } from "react";
import { getPattern, problems } from "../content";
import { recordReview, useAllProgress } from "../lib/db";
import { href } from "../lib/router";
import { hash, startOfDay } from "../lib/session";
import { isDue, type Grade } from "../lib/srs";
import { TopBar } from "../components/Shell";
import { InlineMarkdown, Markdown } from "../components/Markdown";
import { shuffle } from "../components/review/formats";
import { Button, Chip, cx } from "../components/ui";
import type { ProblemProgress } from "../lib/db";

export const MIXED_SIZE = 5;

/** Up to `n` problems from different patterns: ones you've worked on first (due ones before the rest), then unseen. */
export function pickMixed(progress: Record<string, ProblemProgress>, seed: number, n = MIXED_SIZE, now = Date.now()): string[] {
  const ids = Object.keys(problems).filter((id) => problems[id].pattern_quiz?.length && problems[id].key_points.length);
  const met = (id: string) => progress[id] && progress[id].status !== "new";
  const tiers = [
    ids.filter((id) => met(id) && isDue(progress[id], now)),
    ids.filter((id) => met(id) && !isDue(progress[id], now)),
    ids.filter((id) => !met(id)),
  ];
  const out: string[] = [];
  const used = new Set<string>();
  for (const [k, tier] of tiers.entries()) {
    for (const id of shuffle(tier, seed + k)) {
      if (out.length >= n) break;
      const pat = problems[id].pattern;
      if (used.has(pat)) continue;
      used.add(pat);
      out.push(id);
    }
  }
  return out;
}

type Step = "pattern" | "approach" | "check";
interface Answer { id: string; patternOk: boolean; grade: Grade }

/** Interleaved practice (SPEC §16): mixed patterns with the title and pattern hidden. Name the pattern, sketch the
 * approach, then check it against the key points. Problems that are due get rescheduled by the grade. */
export function MixedPage() {
  const progress = useAllProgress();
  const [seed, setSeed] = useState(() => hash(String(startOfDay())) ^ Date.now());
  // Pick once per round, not on every progress write.
  const items = useMemo(() => pickMixed(progress, seed), [seed]); // eslint-disable-line react-hooks/exhaustive-deps
  const [i, setI] = useState(0);
  const [step, setStep] = useState<Step>("pattern");
  const [picked, setPicked] = useState<number>();
  const [text, setText] = useState("");
  const [ticked, setTicked] = useState<boolean[]>([]);
  const [answers, setAnswers] = useState<Answer[]>([]);

  const p = i < items.length ? problems[items[i]] : undefined;
  const opts = useMemo(() => (p ? shuffle(p.pattern_quiz!, seed + i) : []), [p, seed, i]);

  if (!items.length) return <div><TopBar /><p className="p-6">{t("No problems to mix yet.")}</p></div>;

  const restart = () => { setSeed(seed + 1); setI(0); setStep("pattern"); setPicked(undefined); setText(""); setAnswers([]); };

  if (!p) {
    const right = answers.filter((a) => a.patternOk).length;
    return (
      <div className="min-h-full">
        <TopBar />
        <main className="mx-auto flex max-w-3xl flex-col gap-4 px-4 py-6">
          <h1 className="text-xl font-semibold">{t("Mixed practice: done")}</h1>
          <p className="text-sm text-muted">{t("You named {r} of {n} patterns. Here's what each one was.", { r: right, n: answers.length })}</p>
          <ul className="flex flex-col gap-2">
            {answers.map((a) => (
              <li key={a.id} className="flex flex-wrap items-center gap-2 rounded-lg border border-line bg-surface px-3 py-2 text-sm">
                <span className={a.patternOk ? "text-ok" : "text-bad"} aria-hidden="true">{a.patternOk ? "✓" : "✗"}</span>
                <a className="font-medium underline-offset-2 hover:underline" href={href.problem(a.id)}>{problems[a.id].title}</a>
                <span className="text-muted">· {getPattern(problems[a.id].pattern)?.title}</span>
                <Chip>{["", t("Again"), t("Hard"), t("Good"), t("Easy")][a.grade]}</Chip>
              </li>
            ))}
          </ul>
          <div className="flex gap-2">
            <Button variant="primary" onClick={restart}>{t("Another round")}</Button>
            <a href={href.today()}><Button>{t("Back to today")}</Button></a>
          </div>
        </main>
      </div>
    );
  }

  const choose = (k: number) => {
    if (picked !== undefined) return;
    setPicked(k);
    void recordReview(p.id, "pattern-id", opts[k].correct ? 3 : 1, false);
  };
  const n = ticked.filter(Boolean).length;
  const grade: Grade = !opts[picked ?? -1]?.correct ? 1 : n === ticked.length ? 3 : n * 2 >= ticked.length ? 2 : 1;
  const save = async () => {
    await recordReview(p.id, "approach", grade, isDue(progress[p.id]));
    setAnswers([...answers, { id: p.id, patternOk: !!opts[picked!]?.correct, grade }]);
    setI(i + 1); setStep("pattern"); setPicked(undefined); setText("");
  };

  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-3xl flex-col gap-4 px-4 py-6">
        <div className="flex items-center gap-2">
          <Chip tone="accent">{t("Mixed practice")}</Chip>
          <h1 className="text-lg font-semibold">{t("Problem {n} of {m}", { n: i + 1, m: items.length })}</h1>
        </div>
        <p className="text-sm text-muted">{t("Patterns are mixed and hidden, like in a real interview. Name the pattern, then sketch your approach.")}</p>
        <section className="rounded-xl border border-line bg-surface p-4"><Markdown text={p.statement} /></section>

        <h2 className="text-sm font-semibold">{t("1. Which pattern fits?")}</h2>
        <div className="flex flex-col gap-2">
          {opts.map((o, k) => {
            const reveal = picked !== undefined;
            return (
              <div key={k}>
                <button onClick={() => choose(k)} disabled={reveal}
                  className={cx("w-full rounded-md border px-3 py-2 text-left text-sm",
                    reveal && o.correct ? "border-ok bg-ok/10" : picked === k ? "border-bad bg-bad/10" : "border-line hover:border-line-strong")}>
                  {getPattern(o.pattern ?? "")?.title ?? o.pattern}
                </button>
                {reveal && (picked === k || o.correct) && <p className="mt-1 px-1 text-sm text-muted"><InlineMarkdown text={o.why} /></p>}
              </div>
            );
          })}
        </div>

        {picked !== undefined && (
          <>
            <label htmlFor="mixed-approach" className="text-sm font-semibold">{t("2. How would you solve it? Data structure, idea, complexity.")}</label>
            <textarea id="mixed-approach" value={text} onChange={(e) => setText(e.target.value)} rows={4} placeholder={t("I'd keep a…")}
              className="w-full rounded-md border border-line bg-canvas p-2 text-sm" />
            {step !== "check" ? (
              <Button variant="primary" className="self-start" onClick={() => { setTicked(p.key_points.map(() => false)); setStep("check"); }}>{t("Compare with the key points")}</Button>
            ) : (
              <>
                <p className="text-sm text-muted">{t("Tick each point your answer covered.")}</p>
                <ul className="flex flex-col gap-1.5">
                  {p.key_points.map((k, j) => (
                    <li key={j}>
                      <label className="flex items-start gap-2 text-sm">
                        <input type="checkbox" className="mt-1 accent-emerald-500" checked={ticked[j] ?? false}
                          onChange={() => setTicked(ticked.map((t, x) => (x === j ? !t : t)))} />
                        <Markdown text={k} className="text-sm" />
                      </label>
                    </li>
                  ))}
                </ul>
                <div className="flex flex-wrap items-center gap-3 rounded-lg border border-line bg-surface p-3 text-sm">
                  <span>{t("{n} of {m} key points", { n, m: ticked.length })}{opts[picked]?.correct ? "" : t(", wrong pattern")}. {t("Grade:")} <b>{["", t("Again"), t("Hard"), t("Good"), t("Easy")][grade]}</b>.</span>
                  <Button variant="primary" onClick={save}>{i + 1 < items.length ? t("Save and next →") : t("Save and finish")}</Button>
                </div>
              </>
            )}
          </>
        )}
      </main>
    </div>
  );
}
