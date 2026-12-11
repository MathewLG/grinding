// Stats (SPEC §15 M7): activity, accuracy and retention trends, per-pattern progress, and a mistake journal.
import { t, plural } from "../lib/i18n";
import { useMemo } from "react";
import { patterns, problems } from "../content";
import { TopBar } from "../components/Shell";
import { SectionTitle, cx } from "../components/ui";
import { useAllProgress, useAttempts } from "../lib/db";
import { href } from "../lib/router";
import { DAY, masteryLevel } from "../lib/srs";
import { readiness } from "../lib/readiness";
import { isSolved, mistakeJournal, recentMistakes, streak, totals, unaidedShare, weekly } from "../lib/stats";

const pct = (a: number, b: number) => (b ? `${Math.round((a / b) * 100)}%` : "–");

export function StatsPage() {
  const attempts = useAttempts();
  const progress = useAllProgress();
  const now = Date.now();
  const all = useMemo(() => totals(attempts), [attempts]);
  const month = useMemo(() => totals(attempts, now - 30 * DAY), [attempts]); // eslint-disable-line react-hooks/exhaustive-deps
  const weeks = useMemo(() => weekly(attempts), [attempts]);
  const journal = useMemo(() => mistakeJournal(attempts).slice(0, 10), [attempts]);
  const recent = useMemo(() => recentMistakes(attempts), [attempts]);
  const unaided = unaidedShare(attempts);
  const max = Math.max(1, ...weeks.map((w) => w.coding + w.reviews));
  const coding = attempts.filter((a) => !a.problemId.startsWith("sd:"));

  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-4xl flex-col gap-6 px-4 py-6">
        <h1 className="text-2xl font-semibold">{t("Stats")}</h1>

        <section className="grid grid-cols-2 gap-3 sm:grid-cols-4" aria-label={t("Summary")}>
          <Tile label={t("Streak")} value={plural("{n} day", "{n} days", streak(attempts))} />
          <Tile label={t("Days practised")} value={String(all.activeDays)} />
          <Tile label={t("Problems solved")} value={String(Object.values(progress).filter(isSolved).length)} />
          <Tile label={t("Solved without hints")} value={unaided === null ? "–" : `${Math.round(unaided * 100)}%`} />
        </section>

        <ReadinessSection progress={progress} now={now} />

        <section aria-label={t("Activity")}>
          <SectionTitle>{t("Last 12 weeks")}</SectionTitle>
          <div className="flex h-32 items-end gap-1.5" role="img" aria-label={t("Weekly activity: {list}", { list: weeks.map((w) => w.coding + w.reviews).join(", ") })}>
            {weeks.map((w) => (
              <div key={w.start} className="flex flex-1 flex-col justify-end" title={t("Week of {d}: {c} runs and submits, {r} reviews", { d: new Date(w.start).toLocaleDateString(), c: w.coding, r: w.reviews })}>
                <div className="rounded-t bg-violet-400/70" style={{ height: (w.reviews / max) * 112 }} />
                <div className="bg-accent/70" style={{ height: (w.coding / max) * 112 }} />
              </div>
            ))}
          </div>
          <p className="mt-1 text-xs text-faint"><span className="text-accent">■</span> {t("runs and submits")} · <span className="text-violet-400">■</span> {t("reviews and drills")}</p>
        </section>

        <section aria-label={t("Accuracy")}>
          <SectionTitle>{t("Accuracy")}</SectionTitle>
          <table className="w-full text-sm [&_td]:px-2 [&_td:first-child]:pl-0 [&_td:last-child]:pr-0 [&_td+td]:whitespace-nowrap [&_th]:px-2 [&_th:first-child]:pl-0 [&_th:last-child]:pr-0 [&_th]:align-bottom">
            <thead><tr className="text-left text-xs text-muted"><th className="py-1 font-medium"></th><th className="font-medium">{t("Last 30 days")}</th><th className="font-medium">{t("All time")}</th></tr></thead>
            <tbody>
              <Row label={t("Submits accepted")} a={pct(month.accepted, month.submits)} b={pct(all.accepted, all.submits)} />
              <Row label={t("Problems solved on the first submit, unaided")} a={pct(month.firstTry, month.solvedProblems)} b={pct(all.firstTry, all.solvedProblems)} />
              <Row label={t("Reviews recalled (Good or Easy)")} a={pct(month.recalled, month.reviews)} b={pct(all.recalled, all.reviews)} />
            </tbody>
          </table>
        </section>

        <section aria-label={t("Mistake journal")}>
          <SectionTitle>{t("Mistake journal")}</SectionTitle>
          {journal.length === 0 ? <p className="text-sm text-muted">{t("No failing tests recorded yet. When a submit fails, the edge cases it missed show up here, so you can see what keeps tripping you up.")}</p> : (
            <>
              <p className="mb-2 text-sm text-muted">{t("Edge cases your failing tests had in common, counted once per problem per day.")}</p>
              <ul className="flex flex-col gap-1.5">
                {journal.map((j) => (
                  <li key={j.tag} className="flex items-center gap-3 text-sm">
                    <span className="w-40 shrink-0 font-mono text-xs">{j.tag}</span>
                    <div className="h-2 rounded bg-bad/60" style={{ width: `${(j.count / journal[0].count) * 40}%` }} />
                    <span className="text-xs text-muted">{j.count}× · {j.problems.slice(0, 3).map((id) => problems[id]?.title ?? id).join(", ")}{j.problems.length > 3 ? "…" : ""}</span>
                  </li>
                ))}
              </ul>
            </>
          )}
          {recent.length > 0 && (
            <div className="mt-4">
              <p className="mb-1 text-xs font-semibold text-muted">{t("Known mistakes you made recently")}</p>
              <ul className="flex flex-col gap-1 text-sm">
                {recent.map((r) => {
                  const m = problems[r.problemId]?.mistakes.find((x) => x.id === r.mistake);
                  return <li key={`${r.problemId}|${r.mistake}`}><a className="text-accent underline underline-offset-2" href={href.problem(r.problemId)}>{problems[r.problemId]?.title ?? r.problemId}</a>: <span className="text-muted">{m?.message ?? r.mistake}</span></li>;
                })}
              </ul>
            </div>
          )}
        </section>

        <section aria-label={t("By pattern")}>
          <SectionTitle>{t("By pattern")}</SectionTitle>
          <div className="overflow-x-auto scrollbar-thin">
          <table className="w-full text-sm [&_td]:px-2 [&_td:first-child]:pl-0 [&_td:last-child]:pr-0 [&_td+td]:whitespace-nowrap [&_th]:px-2 [&_th:first-child]:pl-0 [&_th:last-child]:pr-0 [&_th]:align-bottom">
            <thead><tr className="text-left text-xs text-muted"><th className="py-1 font-medium">{t("Pattern")}</th><th className="font-medium">{t("Solved")}</th><th className="font-medium">{t("Mastery")}</th><th className="font-medium">{t("Readiness")}</th><th className="font-medium">{t("Submits accepted")}</th></tr></thead>
            <tbody>
              {patterns.map((p) => {
                const ids = p.problems.map((s) => s.id);
                const solved = ids.filter((id) => isSolved(progress[id])).length;
                const mastery = ids.reduce((a, id) => a + masteryLevel(progress[id]), 0) / Math.max(1, ids.length);
                const subs = coding.filter((a) => a.mode === "submit" && ids.includes(a.problemId));
                return (
                  <tr key={p.id} className="border-t border-line">
                    <td className="py-1.5"><a href={href.pattern(p.id)} className="hover:underline">{p.title}</a></td>
                    <td className="font-mono text-xs">{solved}/{ids.length}</td>
                    <td><div className="flex items-center gap-2"><div className="hidden h-1.5 w-16 rounded bg-line sm:block"><div className={cx("h-1.5 rounded bg-ok")} style={{ width: `${(mastery / 5) * 100}%` }} /></div><span className="font-mono text-xs text-muted">{mastery.toFixed(1)}</span></div></td>
                    <td className="font-mono text-xs">{readiness(ids, progress, now)}%</td>
                    <td className="font-mono text-xs">{pct(subs.filter((a) => a.status === "accepted").length, subs.length)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          </div>
        </section>
      </main>
    </div>
  );
}

function Tile({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-line bg-surface p-3">
      <div className="text-xs text-muted">{label}</div>
      <div className="mt-1 text-xl font-semibold">{value}</div>
    </div>
  );
}

function Row({ label, a, b }: { label: string; a: string; b: string }) {
  return <tr className="border-t border-line"><td className="py-1.5 pr-2">{label}</td><td className="font-mono text-xs">{a}</td><td className="font-mono text-xs">{b}</td></tr>;
}

function ReadinessSection({ progress, now }: { progress: ReturnType<typeof useAllProgress>; now: number }) {
  const core = patterns.flatMap((p) => p.problems);
  const overall = readiness(core.map((s) => s.id), progress, now);
  const blind = readiness(core.filter((s) => s.lists.includes("blind75")).map((s) => s.id), progress, now);
  const ranked = patterns.map((p) => ({ p, r: readiness(p.problems.map((s) => s.id), progress, now) })).sort((a, b) => a.r - b.r);
  return (
    <section aria-label={t("Readiness")} className="rounded-xl border border-line bg-surface p-4">
      <SectionTitle>{t("Interview readiness")}</SectionTitle>
      <div className="flex flex-wrap gap-6">
        <div><div className="text-3xl font-semibold">{overall}%</div><div className="text-xs text-muted">NeetCode 150</div></div>
        <div><div className="text-3xl font-semibold">{blind}%</div><div className="text-xs text-muted">Blind 75</div></div>
        <div className="min-w-0 flex-1 text-sm text-muted">
          {t("Weakest:")} {ranked.slice(0, 3).map(({ p, r }, i) => <span key={p.id}>{i > 0 && ", "}<a className="text-accent underline underline-offset-2" href={href.drill(p.id)}>{p.title}</a> ({r}%)</span>)}.
        </div>
      </div>
      <p className="mt-2 text-xs text-faint">
        {t("A problem solved without hints counts fully, one solved with help 60%. Either is scaled by how likely you still remember it (from its review schedule), so readiness fades if you stop reviewing. Learned or attempted problems count a little.")}
      </p>
    </section>
  );
}
