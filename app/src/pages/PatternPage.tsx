import { t } from "../lib/i18n";
import { extendedUnlock, getPattern, problems } from "../content";
import { useAllProgress } from "../lib/db";
import { href } from "../lib/router";
import { Markdown } from "../components/Markdown";
import { TopBar } from "../components/Shell";
import { DifficultyBadge, SectionTitle, StatusDot, cx } from "../components/ui";

export function PatternPage({ id }: { id: string }) {
  const pattern = getPattern(id);
  const progress = useAllProgress();
  if (!pattern) return <NotFound />;
  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto grid max-w-6xl gap-8 px-4 py-6 lg:grid-cols-[1fr_20rem]">
        <article className="flex min-w-0 flex-col gap-6">
          <div>
            <a href={href.home()} className="text-sm text-muted hover:text-ink">{t("← All patterns")}</a>
            <h1 className="mt-2 text-2xl font-semibold tracking-tight">{pattern.title}</h1>
            {pattern.summary && <p className="mt-2 text-lg text-muted">{pattern.summary}</p>}
          </div>
          {!pattern.authored && <p className="text-sm text-muted">{t("The page for this pattern hasn't been written yet. Its problems are listed on the right.")}</p>}
          {pattern.idea && <section><SectionTitle>{t("The idea")}</SectionTitle><Markdown text={pattern.idea} /></section>}
          {pattern.signals && (
            <section>
              <SectionTitle>{t("Recognition signals")}</SectionTitle>
              <ul className="flex flex-col gap-1.5">{pattern.signals.map((s) => <li key={s} className="flex gap-2 text-sm"><span className="text-accent">→</span><Markdown text={s} /></li>)}</ul>
            </section>
          )}
          {pattern.template && <section><SectionTitle>{t("Template")}</SectionTitle><Markdown text={"```python\n" + pattern.template + "```"} /></section>}
          {pattern.complexity && <section><SectionTitle>{t("Complexity")}</SectionTitle><Markdown text={pattern.complexity} /></section>}
          {pattern.pitfalls && (
            <section>
              <SectionTitle>{t("Pitfalls")}</SectionTitle>
              <ul className="flex flex-col gap-1.5">{pattern.pitfalls.map((s) => <li key={s} className="flex gap-2 text-sm"><span className="text-warn">!</span><Markdown text={s} /></li>)}</ul>
            </section>
          )}
          {pattern.related && (
            <section>
              <SectionTitle>{t("How it relates")}</SectionTitle>
              <ul className="flex flex-col gap-1.5">{pattern.related.map((s) => <li key={s} className="text-sm text-muted"><Markdown text={s} /></li>)}</ul>
            </section>
          )}
        </article>
        <aside className="lg:sticky lg:top-16 lg:self-start">
          <SectionTitle>{t("Problems, from canonical to disguised")}</SectionTitle>
          <ol className="flex flex-col rounded-xl border border-line bg-surface py-1">
            {pattern.problems.map((s, i) => {
              const authored = s.id in problems;
              const row = (
                <>
                  <span className="w-5 font-mono text-xs text-faint">{i + 1}</span>
                  <StatusDot status={progress[s.id]?.status ?? "new"} />
                  <span className={cx("flex-1 text-sm", !authored && "text-faint")}>{s.title}</span>
                  {authored ? <DifficultyBadge d={s.difficulty} /> : <span className="text-[11px] text-faint">{t("planned")}</span>}
                </>
              );
              return <li key={s.id}>{authored ? <a href={href.problem(s.id)} className="flex items-center gap-2 px-3 py-1.5 hover:bg-raised">{row}</a> : <div className="flex items-center gap-2 px-3 py-1.5">{row}</div>}</li>;
            })}
          </ol>
          {pattern.extended && pattern.extended.length > 0 && (() => {
            const unlock = extendedUnlock(pattern, (pid) => progress[pid]?.status === "solved" || progress[pid]?.status === "mastered");
            return (
              <div className="mt-5">
                <SectionTitle>{unlock.open ? t("Extended practice") : t("Extended practice · solve {n} more to unlock", { n: unlock.need })}</SectionTitle>
                <ol className="flex flex-col rounded-xl border border-line bg-surface py-1">
                  {pattern.extended.map((s) => {
                    const open = unlock.open && s.id in problems;
                    const row = (
                      <>
                        <StatusDot status={progress[s.id]?.status ?? "new"} />
                        <span className={cx("flex-1 text-sm", !open && "text-faint")}>{s.title}</span>
                        {s.id in problems ? <DifficultyBadge d={s.difficulty} /> : <span className="text-[11px] text-faint">{t("planned")}</span>}
                      </>
                    );
                    return <li key={s.id}>{open ? <a href={href.problem(s.id)} className="flex items-center gap-2 px-3 py-1.5 hover:bg-raised">{row}</a> : <div className="flex items-center gap-2 px-3 py-1.5">{row}</div>}</li>;
                  })}
                </ol>
              </div>
            );
          })()}
        </aside>
      </main>
    </div>
  );
}

export function NotFound() {
  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto max-w-xl px-4 py-16 text-center">
        <h1 className="text-xl font-semibold">{t("Not found")}</h1>
        <p className="mt-2 text-muted">{t("This page doesn't exist, or the problem hasn't been written yet.")}</p>
        <a className="mt-4 inline-block text-accent underline" href={href.home()}>{t("Back to all patterns")}</a>
      </main>
    </div>
  );
}
