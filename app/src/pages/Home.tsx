import { useMemo, useState } from "react";
import { extendedUnlock, patterns, problems, totals } from "../content";
import { useAllProgress, useAttempts, type ProblemProgress } from "../lib/db";
import { buildSession } from "../lib/session";
import { readiness } from "../lib/readiness";
import { Heatmap } from "../components/Heatmap";
import { href } from "../lib/router";
import { TopBar } from "../components/Shell";
import { DifficultyBadge, LockIcon, StatusDot, cx } from "../components/ui";
import type { SeedProblem } from "../types";
import { SdOverview } from "./SdPages";
import { Welcome } from "../components/Welcome";

type Filter = "neet150" | "blind75";
type Track = "coding" | "design";

const isDone = (p?: ProblemProgress) => p && (p.status === "solved" || p.status === "mastered");

export function Home({ track: initial }: { track?: "design" }) {
  const progress = useAllProgress();
  const [filter, setFilter] = useState<Filter>(() => (localStorage.getItem("filter") as Filter) || "neet150");
  const track: Track = initial === "design" ? "design" : "coding";
  const setTrack = (t: Track) => { location.hash = t === "design" ? href.design() : href.home(); };
  const setF = (f: Filter) => { setFilter(f); localStorage.setItem("filter", f); };

  const all = useMemo(() => patterns.flatMap((p) => p.problems), []);
  const stats = useMemo(() => {
    const count = (list: SeedProblem[]) => list.filter((s) => isDone(progress[s.id])).length;
    return {
      neet: count(all),
      blind: count(all.filter((s) => s.lists.includes("blind75"))),
      mastered: all.filter((s) => progress[s.id]?.status === "mastered").length,
      ready: readiness(all.map((s) => s.id), progress),
    };
  }, [all, progress]);

  const attempts = useAttempts();
  const session = useMemo(() => buildSession(progress), [progress]);
  // The pattern you're working through: the one holding today's problem, else the first with something unsolved.
  const current = useMemo(() => {
    const main = session.main?.problemId;
    const owner = main && patterns.find((p) => p.problems.some((s) => s.id === main));
    return (owner || patterns.find((p) => p.problems.some((s) => s.id in problems && !isDone(progress[s.id]))))?.id;
  }, [session, progress]);
  const [open, setOpenState] = useState<Set<string>>(() => {
    const saved = localStorage.getItem("home-open");
    return new Set(saved ? (JSON.parse(saved) as string[]) : []);
  });
  const [touched, setTouched] = useState(() => localStorage.getItem("home-open") !== null);
  const setOpen = (next: Set<string>) => { setOpenState(next); setTouched(true); localStorage.setItem("home-open", JSON.stringify([...next])); };
  // Until you open or close something yourself, only the current pattern starts open.
  const shownOpen = touched ? open : new Set(current ? [current] : []);
  const toggle = (id: string) => { const n = new Set(shownOpen); if (n.has(id)) n.delete(id); else n.add(id); setOpen(n); };

  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-6">
        <div className="flex flex-wrap items-center gap-2" role="tablist" aria-label="Track">
          {(["coding", "design"] as Track[]).map((t) => (
            <button key={t} role="tab" aria-selected={track === t} onClick={() => setTrack(t)}
              className={cx("rounded-lg px-4 py-2 text-sm font-medium", track === t ? "bg-raised text-ink" : "text-muted hover:text-ink")}>
              {t === "coding" ? "Coding patterns" : "System design"}
            </button>
          ))}
        </div>

        {track === "design" ? <SdOverview /> : (
          <>
            <Welcome />
            <section className="grid grid-cols-2 gap-2 sm:grid-cols-4 sm:gap-3">
              <Stat label="NeetCode 150" value={stats.neet} total={totals.neet150} />
              <Stat label="Blind 75" value={stats.blind} total={totals.blind75} />
              <Stat label="Mastered" value={stats.mastered} total={totals.neet150} hint="Solved unaided on a later day" />
              <a href={href.stats()} className="contents"><Stat label="Readiness" value={stats.ready} total={100} unit="%" hint="Unaided solves, weighted by how well you still remember them. Details in Stats." /></a>
            </section>

            <a href={href.today()} className="group flex items-center justify-between gap-4 rounded-xl border border-accent/40 bg-accent/5 p-4 hover:bg-accent/10">
              <div>
                <div className="text-xs font-semibold uppercase tracking-wider text-accent">Today · 30 minutes</div>
                <div className="mt-1 text-lg font-semibold">{session.main ? problems[session.main.problemId].title : "Reviews and drills"}</div>
                <div className="text-sm text-muted">
                  {session.warmup.length ? `${session.warmup.length} review${session.warmup.length > 1 ? "s" : ""} due, then ` : ""}
                  {session.main ? session.main.why.toLowerCase() : "nothing new to start"}
                </div>
              </div>
              <span className="shrink-0 whitespace-nowrap rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-accent-ink group-hover:bg-sky-300">Start →</span>
            </a>

            <div className="-mt-2 flex flex-wrap gap-4 text-sm">
              <a href={href.codingMockPicker()} className="text-accent underline underline-offset-2">Practice a timed mock interview →</a>
              <a href={href.mixed()} className="text-accent underline underline-offset-2">Mixed practice (patterns hidden) →</a>
              <a href={href.stats()} className="text-accent underline underline-offset-2">Your stats →</a>
              <a href={href.cheatsheet()} className="text-accent underline underline-offset-2">Cheat sheet →</a>
            </div>

            <Heatmap progress={progress} attempts={attempts} />

            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-lg font-semibold">Patterns</h2>
              <div className="flex overflow-hidden rounded-lg border border-line text-sm" role="group" aria-label="Problem list">
                {(["neet150", "blind75"] as Filter[]).map((f) => (
                  <button key={f} onClick={() => setF(f)} aria-pressed={filter === f} className={cx("px-3 py-1.5", filter === f ? "bg-raised text-ink" : "text-muted")}>
                    {f === "neet150" ? "NeetCode 150" : "Blind 75"}
                  </button>
                ))}
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-2 -mt-2 text-xs text-muted">
              <span>Tap a pattern to open its problems.</span>
              <span className="flex gap-3">
                <button className="underline underline-offset-2 hover:text-ink" onClick={() => setOpen(new Set(patterns.map((p) => p.id)))}>Expand all</button>
                <button className="underline underline-offset-2 hover:text-ink" onClick={() => setOpen(new Set())}>Collapse all</button>
              </span>
            </div>

            <div className="grid grid-cols-1 items-start gap-3 md:grid-cols-2 xl:grid-cols-3">
              {patterns.map((p, i) => {
                const list = p.problems.filter((s) => filter === "neet150" || s.lists.includes("blind75"));
                if (!list.length) return null;
                const done = list.filter((s) => isDone(progress[s.id])).length;
                const next = list.find((s) => s.id in problems && !isDone(progress[s.id]));
                const isOpen = shownOpen.has(p.id);
                return (
                  <section key={p.id} className={cx("flex min-w-0 flex-col rounded-xl border bg-surface", p.id === current ? "border-accent/40" : "border-line")}>
                    <div className="flex items-center gap-2 px-4 py-3">
                      <button onClick={() => toggle(p.id)} aria-expanded={isOpen} aria-controls={`pl-${p.id}`}
                        className="flex min-w-0 flex-1 items-baseline gap-2 text-left">
                        <span aria-hidden="true" className={cx("inline-block w-3 text-xs text-faint transition-transform", isOpen && "rotate-90")}>▸</span>
                        <span className="font-mono text-xs text-faint">{String(i + 1).padStart(2, "0")}</span>
                        <span className="truncate font-semibold">{p.title}</span>
                        {p.id === current && <span className="text-[10px] font-semibold uppercase tracking-wider text-accent">current</span>}
                      </button>
                      <span className="font-mono text-xs text-muted" aria-label={`${done} of ${list.length} solved`}>{done}/{list.length}</span>
                    </div>
                    <div className="h-1 bg-line"><div className="h-1 bg-ok transition-all" style={{ width: `${(done / list.length) * 100}%` }} /></div>
                    {!isOpen && (
                      <div className="flex items-center justify-between gap-2 px-4 py-2 text-xs">
                        {next ? <a href={href.problem(next.id)} className="min-w-0 truncate text-muted hover:text-ink">Next: <span className="text-ink">{next.title}</span></a>
                          : <span className="text-ok">All solved</span>}
                        <a href={href.pattern(p.id)} className="shrink-0 text-accent hover:underline">Pattern guide →</a>
                      </div>
                    )}
                    {isOpen && (
                      <div id={`pl-${p.id}`}>
                        <ul className="flex flex-col py-1">
                          {list.map((s) => <ProblemRow key={s.id} s={s} progress={progress[s.id]} />)}
                        </ul>
                        <a href={href.pattern(p.id)} className="block border-t border-line px-4 py-2 text-xs text-accent hover:bg-raised/50">Pattern guide: the idea, signals and template →</a>
                        {filter === "neet150" && p.extended && p.extended.length > 0 && <Extended list={p.extended} unlock={extendedUnlock(p, (id) => !!isDone(progress[id]))} progress={progress} />}
                      </div>
                    )}
                  </section>
                );
              })}
            </div>
            <p className="text-center text-xs text-faint">{Object.keys(problems).length} problems: the core {totals.neet150}{totals.extended ? ` plus ${totals.extended} extended practice problems` : ""}.</p>
          </>
        )}
      </main>
    </div>
  );
}

/** The pattern's extended tier: collapsed, and locked until most of the core is solved. */
function Extended({ list, unlock, progress }: { list: SeedProblem[]; unlock: { open: boolean; need: number }; progress: Record<string, ProblemProgress> }) {
  const done = list.filter((s) => isDone(progress[s.id])).length;
  return (
    <details className="mt-auto border-t border-line">
      <summary className="flex cursor-pointer items-center justify-between gap-2 px-4 py-2 text-xs text-muted hover:bg-raised/50">
        <span>Extended practice{unlock.open ? "" : ` · solve ${unlock.need} more to unlock`}</span>
        <span className="font-mono">{done}/{list.length}</span>
      </summary>
      {unlock.open ? (
        <ul className="flex flex-col pb-1">{list.map((s) => <ProblemRow key={s.id} s={s} progress={progress[s.id]} />)}</ul>
      ) : (
        <>
          <p className="px-4 pb-1 text-xs text-muted">These open once you've solved most of the core problems above.</p>
          <ul className="flex flex-col pb-1">{list.map((s) => <ProblemRow key={s.id} s={s} locked />)}</ul>
        </>
      )}
    </details>
  );
}

function ProblemRow({ s, progress, locked }: { s: SeedProblem; progress?: ProblemProgress; locked?: boolean }) {
  const authored = s.id in problems && !locked;
  const inner = (
    <>
      {locked ? <span className="flex w-2.5 justify-center text-faint"><LockIcon /></span> : <StatusDot status={progress?.status ?? "new"} />}
      <span className={cx("flex-1 truncate text-sm", !authored && "text-faint")}>{s.title}</span>
      {s.lists.includes("blind75") && <span className="text-[10px] font-semibold text-faint" title="Blind 75">B75</span>}
      {s.id in problems ? <DifficultyBadge d={s.difficulty} /> : <span className="text-[11px] text-faint">planned</span>}
    </>
  );
  return (
    <li>
      {authored ? (
        <a href={href.problem(s.id)} className="flex items-center gap-2.5 px-4 py-1.5 hover:bg-raised">{inner}</a>
      ) : (
        <div className="flex items-center gap-2.5 px-4 py-1.5" aria-disabled="true">{inner}</div>
      )}
    </li>
  );
}

function Stat({ label, value, total, hint, unit }: { label: string; value: number; total: number; hint?: string; unit?: string }) {
  return (
    <div className="min-w-0 rounded-xl border border-line bg-surface p-3 sm:p-4" title={hint}>
      <div className="truncate text-xs font-medium text-muted">{label}</div>
      <div className="mt-1 flex items-baseline gap-1"><span className="text-xl font-semibold sm:text-2xl">{value}{unit}</span>{!unit && <span className="text-xs text-faint sm:text-sm">/ {total}</span>}</div>
      <div className="mt-2 h-1.5 rounded-full bg-line"><div className="h-1.5 rounded-full bg-ok" style={{ width: `${(value / total) * 100}%` }} /></div>
    </div>
  );
}

