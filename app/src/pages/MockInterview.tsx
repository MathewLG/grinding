// Coding mock interview (SPEC §11.1 "Interview mode"): a timed attempt with no hints, lesson or visualizer, a
// written plan, the authored follow-up questions, and a debrief with the reference, model answers and key points.
import { t } from "../lib/i18n";
import { useEffect, useMemo, useState } from "react";
import { getPattern, problems } from "../content";
import { CodeEditor } from "../components/CodeEditor";
import { InlineMarkdown, Markdown } from "../components/Markdown";
import { Results } from "../components/Results";
import { TopBar } from "../components/Shell";
import { fmt } from "../components/viz/structures";
import { Button, Chip, DifficultyBadge, SectionTitle, cx } from "../components/ui";
import { recordAttempt, recordReview, useAllProgress, type ProblemProgress } from "../lib/db";
import { href } from "../lib/router";
import { GRADES, type Grade } from "../lib/srs";
import { python } from "../py/client";
import type { Problem, RunResult } from "../types";

const MINUTES = [25, 45] as const;

function Shell({ children, wide }: { children: React.ReactNode; wide?: boolean }) {
  return (
    <div className="min-h-full">
      <TopBar />
      <main className={cx("mx-auto flex flex-col gap-6 px-4 py-6", wide ? "max-w-7xl" : "max-w-3xl")}>{children}</main>
    </div>
  );
}

/** Problems ordered for a mock: never-solved first is unfair, so prefer ones solved before but not recently. */
export function mockCandidates(all: Record<string, Problem>, progress: Record<string, ProblemProgress>, difficulty: "any" | Problem["difficulty"]): string[] {
  const ids = Object.keys(all).filter((id) => difficulty === "any" || all[id].difficulty === difficulty);
  const solved = ids.filter((id) => progress[id]?.firstSolvedAt !== undefined);
  const pool = solved.length >= 3 ? solved : ids;
  const last = (id: string) => progress[id]?.lastSolvedAt ?? 0;
  return [...pool].sort((a, b) => last(a) - last(b) || a.localeCompare(b));
}

export function MockPickerPage() {
  const progress = useAllProgress();
  const [difficulty, setDifficulty] = useState<"any" | Problem["difficulty"]>("medium");
  const [minutes, setMinutes] = useState<(typeof MINUTES)[number]>(45);
  const choices = useMemo(() => mockCandidates(problems, progress, difficulty).slice(0, 8), [progress, difficulty]);
  const surprise = choices.length ? choices[Math.floor(Math.random() * Math.min(4, choices.length))] : undefined;
  return (
    <Shell>
      <div>
        <h1 className="text-2xl font-semibold">{t("Mock interview")}</h1>
        <p className="mt-1 text-sm text-muted">
          {t("One problem against the clock, like a real interview: no hints, lesson or visualizer, and the pattern isn't named. Say your plan in writing, code it, then answer the interviewer's follow-up questions. The debrief shows the reference, model answers and a checklist, and your grade schedules the problem's next review.")}
        </p>
      </div>
      <div className="flex flex-wrap items-center gap-4 text-sm">
        <label className="flex items-center gap-2">{t("Difficulty")}
          <select value={difficulty} onChange={(e) => setDifficulty(e.target.value as typeof difficulty)} className="rounded-md border border-line bg-canvas px-2 py-1">
            <option value="any">{t("Any")}</option><option value="easy">{t("Easy")}</option><option value="medium">{t("Medium")}</option><option value="hard">{t("Hard")}</option>
          </select>
        </label>
        <div className="flex items-center gap-2" role="group" aria-label={t("Time limit")}>
          {t("Time")}
          {MINUTES.map((m) => <Button key={m} variant={m === minutes ? "primary" : "secondary"} onClick={() => setMinutes(m)}>{t("{n} min", { n: m })}</Button>)}
        </div>
      </div>
      {surprise && <a href={href.codingMock(surprise, minutes)} className="w-fit rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-accent-ink hover:bg-sky-300">{t("Start with a surprise problem →")}</a>}
      <section>
        <SectionTitle>{t("Or pick one")}</SectionTitle>
        <p className="mb-2 text-xs text-muted">{t("Problems you solved longest ago come first; the titles hint at nothing about the pattern.")}</p>
        <ul className="flex flex-col divide-y divide-line rounded-xl border border-line">
          {choices.map((id) => (
            <li key={id}><a href={href.codingMock(id, minutes)} className="flex items-center justify-between gap-2 px-4 py-2 text-sm hover:bg-raised">
              <span>{problems[id].title}</span><DifficultyBadge d={problems[id].difficulty} />
            </a></li>
          ))}
        </ul>
      </section>
    </Shell>
  );
}

type Phase = "coding" | "follow-ups" | "debrief";

export function MockInterviewPage({ id, minutes }: { id: string; minutes: number }) {
  const problem = problems[id];
  if (!problem) return <Shell><p>{t("No problem called “{id}”.", { id })} <a className="underline" href={href.codingMockPicker()}>{t("Back")}</a></p></Shell>;
  return <Mock key={id} problem={problem} minutes={minutes} />;
}

function useClock(start: number, stopped: number | null) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    if (stopped) return;
    const iv = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(iv);
  }, [stopped]);
  return (stopped ?? now) - start;
}

const mmss = (ms: number) => {
  const s = Math.max(0, Math.round(Math.abs(ms) / 1000));
  return `${ms < 0 ? "-" : ""}${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
};

function Mock({ problem, minutes }: { problem: Problem; minutes: number }) {
  const [start] = useState(() => Date.now());
  const [phase, setPhase] = useState<Phase>("coding");
  const [stopped, setStopped] = useState<number | null>(null);
  const elapsed = useClock(start, stopped);
  const left = minutes * 60_000 - elapsed;
  const [plan, setPlan] = useState("");
  const [code, setCode] = useState(problem.starter);
  const [result, setResult] = useState<RunResult | null>(null);
  const [submitted, setSubmitted] = useState<RunResult | null>(null);
  const [running, setRunning] = useState(false);
  const [answers, setAnswers] = useState<string[]>([]);
  const follow = problem.follow_ups ?? [];

  useEffect(() => { void python.warmUp().catch(() => undefined); }, []);

  const execute = async (mode: "run" | "submit") => {
    if (running) return;
    setRunning(true);
    try {
      const res = await python.run(problem, code, mode);
      setResult(res);
      if (mode === "submit") {
        setSubmitted(res);
        await recordAttempt({ problemId: problem.id, at: Date.now(), mode, status: res.status, passed: res.passed ?? 0, total: res.total ?? 0, rung: 0 }, res.status === "accepted");
      }
    } finally { setRunning(false); }
  };
  const finishCoding = () => { setStopped(Date.now()); setPhase(follow.length ? "follow-ups" : "debrief"); };

  const header = (
    <div className="flex flex-wrap items-center gap-3">
      <Chip tone="accent">{t("Mock interview")}</Chip>
      <h1 className="text-xl font-semibold">{problem.title}</h1>
      <DifficultyBadge d={problem.difficulty} />
      <span role="timer" aria-label={t("Time left")} className={cx("ml-auto rounded-md border px-2 py-0.5 font-mono text-sm", left < 0 ? "border-bad text-bad" : left < 5 * 60_000 ? "border-warn text-warn" : "border-line text-ink")}>
        {left < 0 ? t("over by {t}", { t: mmss(-left) }) : mmss(left)}
      </span>
    </div>
  );

  if (phase === "coding") {
    return (
      <Shell wide>
        {header}
        <div className="grid gap-4 lg:grid-cols-2">
          <div className="flex flex-col gap-4">
            <Markdown text={problem.statement} />
            {problem.examples.map((ex, i) => (
              <div key={i} className="rounded-lg border border-line bg-surface p-3 font-mono text-[13px]">
                <div><span className="text-faint">{t("Input:")} </span>{Object.entries(ex.input).map(([k, v]) => `${k} = ${fmt(v)}`).join(", ")}</div>
                <div><span className="text-faint">{t("Output:")} </span>{fmt(ex.output)}</div>
              </div>
            ))}
            <ul className="font-mono text-[13px] text-muted">{problem.constraints.map((c) => <li key={c}>• {c}</li>)}</ul>
            <label className="flex flex-col gap-1 text-sm">
              <span className="font-semibold">{t("Your plan, as you'd say it out loud")}</span>
              <span className="text-xs text-muted">{t("Approach, why it works, and its time and space complexity. You'll compare it with the reference.")}</span>
              <textarea value={plan} onChange={(e) => setPlan(e.target.value)} rows={6} aria-label={t("Your plan")}
                className="rounded-md border border-line bg-canvas p-2 font-mono text-sm" placeholder={t("e.g. one pass with a hash map of value → index… O(n) time, O(n) space")} />
            </label>
          </div>
          <div className="flex min-w-0 flex-col gap-3">
            <div className="h-[420px] overflow-hidden rounded-lg border border-line">
              <CodeEditor value={code} onChange={setCode} onRun={() => execute("run")} onSubmit={() => execute("submit")} ariaLabel={t("Your solution")} />
            </div>
            <div className="flex flex-wrap gap-2">
              <Button onClick={() => execute("run")} disabled={running}>{t("Run examples")}</Button>
              <Button variant="primary" onClick={() => execute("submit")} disabled={running}>{t("Submit")}</Button>
              <Button onClick={finishCoding} className="ml-auto">{submitted?.status === "accepted" ? t("Continue to follow-ups →") : t("End coding")}</Button>
            </div>
            <Results problem={problem} result={result} running={running} loadingPython={python.state !== "ready"} />
          </div>
        </div>
      </Shell>
    );
  }

  if (phase === "follow-ups") {
    const i = answers.length;
    const q = follow[Math.min(i, follow.length - 1)];
    return (
      <Shell>
        {header}
        <section className="flex flex-col gap-3 rounded-xl border border-line bg-surface p-4" aria-label={t("Follow-up question")}>
          <p className="text-xs text-muted">{t("The interviewer asks ({n} of {m}):", { n: i + 1, m: follow.length })}</p>
          <p className="font-semibold"><InlineMarkdown text={q.q} /></p>
          <FollowUpAnswer key={i} onNext={(text) => {
            const next = [...answers.slice(0, i), text];
            setAnswers(next);
            if (next.length >= follow.length) setPhase("debrief");
          }} last={i === follow.length - 1} />
        </section>
      </Shell>
    );
  }

  return (
    <Shell wide>
      {header}
      <Debrief problem={problem} plan={plan} code={code} submitted={submitted} answers={answers} elapsed={elapsed} minutes={minutes} />
    </Shell>
  );
}

function FollowUpAnswer({ onNext, last }: { onNext: (v: string) => void; last: boolean }) {
  const [text, setText] = useState("");
  return (
    <>
      <textarea value={text} onChange={(e) => setText(e.target.value)} rows={5} aria-label={t("Your answer")}
        className="rounded-md border border-line bg-canvas p-2 text-sm" placeholder={t("Answer as you would out loud.")} />
      <Button variant="primary" className="w-fit" onClick={() => onNext(text)}>{last ? t("Finish and see the debrief") : t("Next question")}</Button>
    </>
  );
}

function Debrief({ problem, plan, code, submitted, answers, elapsed, minutes }: {
  problem: Problem; plan: string; code: string; submitted: RunResult | null; answers: string[]; elapsed: number; minutes: number;
}) {
  const [ticked, setTicked] = useState<Set<number>>(new Set());
  const [saved, setSaved] = useState<Grade | null>(null);
  const accepted = submitted?.status === "accepted";
  const onTime = elapsed <= minutes * 60_000;
  const share = ticked.size / Math.max(1, problem.key_points.length);
  const suggested: Grade = !accepted ? 1 : !onTime || share < 0.5 ? 2 : share >= 0.999 ? 4 : 3;
  const ref = problem.complexity[Object.keys(problem.complexity).find((k) => k !== "brute") ?? ""] ?? Object.values(problem.complexity)[0];
  const pattern = getPattern(problem.pattern);
  return (
    <div className="flex flex-col gap-6">
      <section className="grid grid-cols-2 gap-3 sm:grid-cols-3" aria-label={t("Summary")}>
        <Fact label={t("Result")} value={submitted ? (accepted ? t("Accepted") : t("{p}/{n} tests", { p: submitted.passed ?? 0, n: submitted.total ?? 0 })) : t("Not submitted")} good={accepted} />
        <Fact label={t("Time")} value={t("{a} of {b}", { a: mmss(elapsed), b: `${minutes}:00` })} good={onTime} />
        <Fact label={t("Pattern")} value={pattern?.title ?? problem.pattern} />
      </section>

      <section>
        <SectionTitle>{t("Your plan vs the reference")}</SectionTitle>
        <div className="grid gap-3 md:grid-cols-2">
          <pre className="whitespace-pre-wrap rounded-lg border border-line bg-surface p-3 text-sm">{plan.trim() || t("(no plan written)")}</pre>
          <div className="rounded-lg border border-line bg-surface p-3 text-sm">
            <Markdown text={problem.lesson.key_insight} />
            {ref && <p className="mt-2 font-mono text-xs text-muted">{t("Time")} {ref.time} · {t("Space")} {ref.space}</p>}
          </div>
        </div>
      </section>

      <section>
        <SectionTitle>{t("Code")}</SectionTitle>
        <div className="grid min-w-0 gap-3 xl:grid-cols-2">
          <div className="min-w-0 overflow-x-auto"><p className="mb-1 text-xs text-muted">{t("Yours")}</p><Markdown text={"```python\n" + code + "\n```"} /></div>
          <div className="min-w-0 overflow-x-auto"><p className="mb-1 text-xs text-muted">{t("Reference")}</p><Markdown text={"```python\n" + problem.solution + "\n```"} /></div>
        </div>
      </section>

      {(problem.follow_ups ?? []).length > 0 && (
        <section>
          <SectionTitle>{t("Follow-ups")}</SectionTitle>
          <ol className="flex flex-col gap-3">
            {problem.follow_ups!.map((f, i) => (
              <li key={i} className="rounded-lg border border-line bg-surface p-3 text-sm">
                <p className="font-semibold"><InlineMarkdown text={f.q} /></p>
                <p className="mt-2 text-xs text-muted">{t("You said")}</p>
                <p className="whitespace-pre-wrap">{answers[i]?.trim() || "(no answer)"}</p>
                <p className="mt-2 text-xs text-muted">{t("Model answer")}</p>
                <Markdown text={f.a} />
              </li>
            ))}
          </ol>
        </section>
      )}

      <section className="rounded-xl border border-accent/40 bg-accent/5 p-4" aria-label={t("Key points")}>
        <h2 className="font-semibold">{t("Did you cover the key points?")}</h2>
        <ul className="mt-2 flex flex-col gap-1.5">
          {problem.key_points.map((k, i) => (
            <li key={i}><label className="flex cursor-pointer gap-2 text-sm">
              <input type="checkbox" checked={ticked.has(i)} onChange={() => { const n = new Set(ticked); if (n.has(i)) n.delete(i); else n.add(i); setTicked(n); }} className="mt-0.5 accent-sky-400" />
              <span><InlineMarkdown text={k} /></span>
            </label></li>
          ))}
        </ul>
        {saved ? <p className="mt-3 text-sm text-ok">{t("Saved as {g}.", { g: GRADES[saved - 1].label })} <a className="underline" href={href.codingMockPicker()}>{t("Another mock")}</a> · <a className="underline" href={href.problem(problem.id)}>{t("Open the problem")}</a></p> : (
          <div className="mt-3 flex flex-wrap items-center gap-2" role="group" aria-label={t("Grade this mock")}>
            <span className="text-sm text-muted">{t("Suggested")} <b className="text-ink">{GRADES[suggested - 1].label}</b>:</span>
            {GRADES.map((g) => (
              <Button key={g.grade} variant={g.grade === suggested ? "primary" : "secondary"} title={g.hint}
                onClick={async () => { await recordReview(problem.id, "mock", g.grade, true, { passed: ticked.size, total: problem.key_points.length }); setSaved(g.grade); }}>{g.label}</Button>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function Fact({ label, value, good }: { label: string; value: string; good?: boolean }) {
  return (
    <div className="rounded-xl border border-line bg-surface p-3">
      <div className="text-xs text-muted">{label}</div>
      <div className={cx("mt-1 font-semibold", good === true && "text-ok", good === false && "text-bad")}>{value}</div>
    </div>
  );
}
