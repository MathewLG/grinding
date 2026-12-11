import { useEffect, useMemo, useState } from "react";
import { problems } from "../content";
import { park, startFresh, useAllProgress, useAttempts } from "../lib/db";
import { href } from "../lib/router";
import { FORMAT_LABEL, buildSession, doneToday, sessionClock, setSessionMain } from "../lib/session";
import { describeDue, dueAt } from "../lib/srs";
import { TopBar } from "../components/Shell";
import { Markdown } from "../components/Markdown";
import { Button, Chip, DifficultyBadge, cx } from "../components/ui";
import { useSd } from "../sd/data";
import { SD_FORMAT_LABEL, buildSdSession, dayKind } from "../sd/session";
import { usePlan } from "../lib/plan";
import { pace } from "../lib/pace";

const BLOCKS = [{ name: "Warm-up", min: 5 }, { name: "Main", min: 20 }, { name: "Wrap-up", min: 5 }];

/** The 30-minute daily session (SPEC §9.2). */
export function Today() {
  const progress = useAllProgress();
  const attempts = useAttempts();
  const done = useMemo(() => doneToday(attempts), [attempts]);
  const plan = usePlan();
  const session = useMemo(() => buildSession(progress, Date.now(), done.reviewed, plan), [progress, done, plan]);
  const [clock] = useState(() => sessionClock());
  const [now, setNow] = useState(Date.now());
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 15000); return () => clearInterval(t); }, []);
  const minutes = Math.floor((now - clock.start) / 60000);
  const [flipped, setFlipped] = useState(false);
  const sd = useSd();
  const kind = dayKind(now, plan);
  const pc = useMemo(() => pace(progress, plan), [progress, plan]);
  const sdSession = useMemo(() => (sd ? buildSdSession(sd, progress, Date.now(), done.reviewed, kind === "design" ? 3 : 1) : undefined), [sd, progress, done, kind]);
  const sdMain = kind === "design" ? sdSession?.main : undefined;

  const main = session.main;
  const mainDone = main ? done.solved.has(main.problemId) : false;
  const upcoming = Object.values(progress).map((p) => dueAt(p)).filter((d): d is number => d !== undefined && d > now).sort((a, b) => a - b)[0];

  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-3xl flex-col gap-5 px-4 py-6">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h1 className="flex items-center gap-2 text-xl font-semibold">Today's session
            <Chip tone={kind === "design" ? "accent" : kind === "light" ? "ok" : undefined}>{kind === "design" ? "system design day" : kind === "light" ? "light day" : "coding day"}</Chip>
          </h1>
          <span className="font-mono text-sm text-muted">{minutes} / 30 min</span>
        </div>
        <div className="flex h-2 overflow-hidden rounded-full bg-line" aria-hidden="true">
          {BLOCKS.map((b, i) => {
            const start = BLOCKS.slice(0, i).reduce((s, x) => s + x.min, 0);
            const fill = Math.max(0, Math.min(1, (minutes - start) / b.min));
            return <div key={b.name} className="relative h-2 border-r border-canvas" style={{ width: `${(b.min / 30) * 100}%` }}>
              <div className="h-2 bg-accent" style={{ width: `${fill * 100}%` }} />
            </div>;
          })}
        </div>

        {pc && (
          <a href={href.settings()} className="rounded-lg border border-line bg-surface px-3 py-2 text-sm hover:bg-raised">
            <span className="font-semibold">Interview in {pc.daysLeft} day{pc.daysLeft === 1 ? "" : "s"}.</span>{" "}
            <span className="text-muted">{pc.remaining ? `${pc.remaining} new ${pc.focus === "blind75" ? "Blind 75" : "core"} problems left, about ${pc.perDay} per coding day.` : "Every core problem is solved: keep reviewing."}</span>
          </a>
        )}

        <Block title="Warm-up" minutes={5} hint="Due reviews in fast formats. Works well on a phone.">
          {session.warmup.length || sdSession?.warmup.length ? (
            <ul className="flex flex-col gap-2">
              {sdSession?.warmup.map((w) => {
                const ok = done.reviewed.has(w.key);
                const title = w.kind === "concept" ? sd!.concepts[w.id].title : sd!.cases[w.id].title;
                return (
                  <li key={w.key}>
                    <a href={href.sdReview(w.kind, w.id, w.format)} className={cx("flex items-center gap-3 rounded-lg border px-3 py-2 hover:bg-raised", ok ? "border-ok/40" : "border-line")}>
                      <span className={cx("font-bold", ok ? "text-ok" : "text-faint")} aria-hidden="true">{ok ? "✓" : "○"}</span>
                      <span className="sr-only">{ok ? "done:" : "to do:"}</span>
                      <span className="flex-1 text-sm">{title} <span className="text-xs text-faint">· system design</span></span>
                      <Chip>{SD_FORMAT_LABEL[w.format]}</Chip>
                    </a>
                  </li>
                );
              })}
              {session.warmup.map((w) => {
                const ok = done.reviewed.has(w.problemId);
                return (
                  <li key={w.problemId}>
                    <a href={href.review(w.problemId, w.format)} className={cx("flex items-center gap-3 rounded-lg border px-3 py-2 hover:bg-raised", ok ? "border-ok/40" : "border-line")}>
                      <span className={cx("font-bold", ok ? "text-ok" : "text-faint")} aria-hidden="true">{ok ? "✓" : "○"}</span>
                      <span className="sr-only">{ok ? "done:" : "to do:"}</span>
                      <span className="flex-1 text-sm">{problems[w.problemId].title}</span>
                      <Chip>{FORMAT_LABEL[w.format]}</Chip>
                    </a>
                  </li>
                );
              })}
            </ul>
          ) : (
            <p className="text-sm text-muted">
              Nothing is due{upcoming ? <> (next review {describeDue(upcoming, now)})</> : null}. Warm up with a{" "}
              <a className="underline" href={href.drill()}>pattern ID drill</a> or <a className="underline" href={href.mixed()}>mixed practice</a>.
            </p>
          )}
        </Block>

        <Block title="Main" minutes={20} hint={sdMain ? "One concept or case study, then grade yourself at the end of the page." : "One problem. If it isn't solved by about minute 25, climb a rung or park it for tomorrow."}>
          {kind === "light" && <p className="text-sm text-muted">Light day: the warm-up is enough. The main problem below is optional.</p>}
          {sdMain && sd ? (
            <div className="flex flex-col gap-3 rounded-lg border border-accent/40 bg-accent/5 p-3">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-lg font-semibold">{sdMain.kind === "concept" ? sd.concepts[sdMain.id].title : sd.cases[sdMain.id].title}</span>
                <Chip>{sdMain.kind === "concept" ? "concept" : "case study"}</Chip>
              </div>
              <p className="text-sm text-muted">{sdMain.why}.</p>
              <div className="flex flex-wrap items-center gap-3">
                <Button variant="primary" onClick={() => { location.hash = sdMain.kind === "concept" ? href.concept(sdMain.id) : href.caseStudy(sdMain.id); }}>Start →</Button>
                {main && <a className="text-sm text-muted underline" href={href.problem(main.problemId)}>Rather code today? {problems[main.problemId].title}</a>}
              </div>
            </div>
          ) : main ? (
            <div className={cx("flex flex-col gap-3 rounded-lg border p-3", mainDone ? "border-ok/40" : "border-accent/40 bg-accent/5")}>
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-lg font-semibold">{problems[main.problemId].title}</span>
                <DifficultyBadge d={problems[main.problemId].difficulty} />
                {mainDone && <Chip tone="ok">done</Chip>}
              </div>
              <p className="text-sm text-muted">{main.why}.</p>
              <div className="flex flex-wrap gap-2">
                <Button variant="primary" onClick={async () => {
                  setSessionMain(main.problemId);
                  if (main.kind === "retry" || main.kind === "resolve") await startFresh(main.problemId);
                  location.hash = href.problem(main.problemId);
                }}>{main.kind === "continue" ? "Continue →" : "Start →"}</Button>
                {!mainDone && minutes >= 25 && <Button onClick={() => park(main.problemId)}>Park for tomorrow</Button>}
              </div>
            </div>
          ) : <p className="text-sm text-muted">Every written problem is done and nothing is due. Nice.</p>}
        </Block>

        <Block title="Wrap-up" minutes={5} hint="Debrief, explain it back, one flashcard.">
          {session.wrapup ? (
            <button onClick={() => setFlipped(!flipped)} className="w-full rounded-lg border border-line bg-surface p-4 text-left">
              <div className="text-xs text-faint">Flashcard · {problems[session.wrapup.problemId].title}</div>
              {flipped ? <Markdown text={session.wrapup.point} className="mt-2 text-sm" />
                : <p className="mt-2 text-sm">What's one key point of this problem's solution? Think, then tap to check.</p>}
            </button>
          ) : <p className="text-sm text-muted">Solve something this week and its key points show up here as flashcards.</p>}
        </Block>
      </main>
    </div>
  );
}

function Block({ title, minutes, hint, children }: { title: string; minutes: number; hint: string; children: React.ReactNode }) {
  return (
    <section className="flex flex-col gap-2">
      <div className="flex items-baseline gap-2">
        <h2 className="font-semibold">{title}</h2>
        <span className="font-mono text-xs text-faint">~{minutes} min</span>
        <span className="hidden text-xs text-muted sm:inline">{hint}</span>
      </div>
      {children}
    </section>
  );
}
