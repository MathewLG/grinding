import { t, plural } from "../../lib/i18n";
import { useCallback, useMemo, useState } from "react";
import type { Problem } from "../../types";
import type { Grade } from "../../lib/srs";
import { hash } from "../../lib/session";
import { Markdown } from "../Markdown";
import { Button, cx } from "../ui";
import { Player } from "../viz/Player";

type Done = (grade: Grade) => void;

/** Deterministic shuffle (seeded), so a reload shows the same puzzle. */
export function shuffle<T>(xs: T[], seed: number): T[] {
  const out = [...xs];
  let s = seed || 1;
  for (let i = out.length - 1; i > 0; i--) {
    s = (Math.imul(s, 1103515245) + 12345) >>> 0;
    const j = s % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

const stripComment = (line: string) => line.replace(/\s+#.*$/, "");

export function GradeNote({ grade, onSave, children }: { grade: Grade; onSave: () => void; children?: React.ReactNode }) {
  const label = ["", t("Again"), t("Hard"), t("Good"), t("Easy")][grade];
  return (
    <div className="flex flex-wrap items-center gap-3 rounded-lg border border-line bg-surface p-3 text-sm">
      <span>{children} {t("Grade:")} <b>{label}</b>.</span>
      <Button variant="primary" onClick={onSave}>{t("Save and continue")}</Button>
    </div>
  );
}

/** Approach recall: read the statement, write the approach, compare with the key points. */
export function ApproachRecall({ problem, onDone }: { problem: Problem; onDone: Done }) {
  const [text, setText] = useState("");
  const [shown, setShown] = useState(false);
  const [ticked, setTicked] = useState<boolean[]>(() => problem.key_points.map(() => false));
  const n = ticked.filter(Boolean).length;
  const grade: Grade = n === ticked.length ? 3 : n * 2 >= ticked.length ? 2 : 1;
  return (
    <div className="flex flex-col gap-3">
      <Markdown text={problem.statement} />
      <label className="text-sm font-semibold" htmlFor="recall">{t("How would you solve it? Data structure, idea, complexity.")}</label>
      <textarea id="recall" value={text} onChange={(e) => setText(e.target.value)} rows={5} placeholder={t("I'd keep a…")}
        className="w-full rounded-md border border-line bg-canvas p-2 text-sm" />
      {!shown ? (
        <Button variant="primary" className="self-start" onClick={() => setShown(true)}>{t("Compare with the key points")}</Button>
      ) : (
        <>
          <p className="text-sm text-muted">{t("Tick each point your answer covered.")}</p>
          <ul className="flex flex-col gap-1.5">
            {problem.key_points.map((k, i) => (
              <li key={i}>
                <label className="flex items-start gap-2 text-sm">
                  <input type="checkbox" className="mt-1 accent-emerald-500" checked={ticked[i]}
                    onChange={() => setTicked(ticked.map((t, j) => (j === i ? !t : t)))} />
                  <Markdown text={k} className="text-sm" />
                </label>
              </li>
            ))}
          </ul>
          <GradeNote grade={grade} onSave={() => onDone(grade)}>{n} of {ticked.length} key points.</GradeNote>
        </>
      )}
    </div>
  );
}

/** Parsons puzzle: put the shuffled lines of the solution back in order. */
export function Parsons({ problem, onDone }: { problem: Problem; onDone: Done }) {
  const lines = useMemo(() => problem.solution.split("\n").map(stripComment).filter((l) => l.trim()), [problem]);
  const [order, setOrder] = useState<number[]>(() => {
    const idx = lines.map((_, i) => i);
    const s = shuffle(idx, hash(problem.id));
    return s.every((v, i) => v === i) ? [...idx].reverse() : s;
  });
  const [checks, setChecks] = useState(0);
  const [result, setResult] = useState<boolean[] | null>(null);
  const [revealed, setRevealed] = useState(false);
  const solved = result !== null && result.every(Boolean);
  const move = (i: number, d: number) => {
    const j = i + d;
    if (j < 0 || j >= order.length) return;
    const o = [...order];
    [o[i], o[j]] = [o[j], o[i]];
    setOrder(o);
    setResult(null);
  };
  const check = () => {
    setChecks(checks + 1);
    setResult(order.map((v, i) => lines[v] === lines[i]));
  };
  const grade: Grade = revealed ? 1 : checks <= 1 ? 3 : 2;
  return (
    <div className="flex flex-col gap-3">
      <Markdown text={problem.statement.split("\n\n")[0]} className="text-sm" />
      <p className="text-sm text-muted">{t("Reorder the lines of the reference solution. Indentation is kept, so it's a clue.")}</p>
      <ol className="flex flex-col gap-1">
        {order.map((v, i) => (
          <li key={v} className={cx("flex items-center gap-1 rounded-md border bg-canvas",
            result ? (result[i] ? "border-ok/60" : "border-bad/60") : "border-line")}>
            <div className="flex flex-col">
              <button aria-label={t("Move line {n} up", { n: i + 1 })} onClick={() => move(i, -1)} disabled={i === 0 || solved || revealed} className="px-2 text-xs text-muted hover:text-ink disabled:opacity-30">▲</button>
              <button aria-label={t("Move line {n} down", { n: i + 1 })} onClick={() => move(i, 1)} disabled={i === order.length - 1 || solved || revealed} className="px-2 text-xs text-muted hover:text-ink disabled:opacity-30">▼</button>
            </div>
            <code className="whitespace-pre font-mono text-[13px]">{lines[v]}</code>
          </li>
        ))}
      </ol>
      {!solved && !revealed && (
        <div className="flex gap-2">
          <Button variant="primary" onClick={check}>{t("Check")}</Button>
          {checks > 0 && <Button variant="ghost" onClick={() => { setOrder(lines.map((_, i) => i)); setRevealed(true); setResult(lines.map(() => true)); }}>{t("Show the answer")}</Button>}
        </div>
      )}
      {result && !solved && <p className="text-sm text-bad">{result.filter((r) => !r).length} line(s) are out of place (red).</p>}
      {(solved || revealed) && <GradeNote grade={grade} onSave={() => onDone(grade)}>{revealed ? t("You revealed the answer.") : plural("Solved after {n} check.", "Solved after {n} checks.", checks)}</GradeNote>}
    </div>
  );
}

/** Spot the bug: a common mistake's code; tap the faulty line, then read the explanation. */
export function SpotBug({ problem, onDone }: { problem: Problem; onDone: Done }) {
  const candidates = problem.mistakes.filter((m) => m.code && m.bug_lines?.length);
  const m = candidates[hash(problem.id + new Date().toDateString()) % candidates.length];
  const lines = (m.code ?? "").trimEnd().split("\n");
  const [picks, setPicks] = useState<number[]>([]);
  const [revealed, setRevealed] = useState(false);
  const found = picks.some((p) => m.bug_lines!.includes(p));
  const finished = found || revealed;
  const grade: Grade = revealed ? 1 : picks.length <= 1 ? 3 : 2;
  return (
    <div className="flex flex-col gap-3">
      <Markdown text={problem.statement} className="text-sm" />
      <p className="text-sm font-semibold">{t("This solution has a bug. Tap the line where it goes wrong.")}</p>
      <div className="overflow-x-auto rounded-md border border-line bg-canvas py-1 font-mono text-[13px]">
        {lines.map((l, i) => {
          const n = i + 1;
          const isBug = m.bug_lines!.includes(n);
          const picked = picks.includes(n);
          return (
            <button key={i} disabled={finished || !l.trim()} onClick={() => setPicks([...picks, n])}
              className={cx("flex w-full gap-3 px-2 text-left whitespace-pre hover:bg-raised disabled:hover:bg-transparent",
                finished && isBug && "bg-bad/15", picked && !isBug && "bg-raised text-faint line-through")}>
              <span className="w-6 shrink-0 text-right text-faint">{n}</span><span>{l || " "}</span>
            </button>
          );
        })}
      </div>
      {!finished && picks.length > 0 && <p className="text-sm text-muted">{t("Not that one. Try again, or")} <button className="underline" onClick={() => setRevealed(true)}>{t("show the bug")}</button>.</p>}
      {finished && (
        <>
          <div className="rounded-lg border border-bad/40 bg-bad/5 p-3 text-sm">
            <Markdown text={m.message} className="text-sm" />
            <p className="mt-1 text-muted"><b>{t("Fix:")}</b> {m.fix_hint}</p>
          </div>
          <GradeNote grade={grade} onSave={() => onDone(grade)}>{revealed ? t("You revealed the bug.") : plural("Found in {n} tap.", "Found in {n} taps.", picks.length)}</GradeNote>
        </>
      )}
    </div>
  );
}

const COMPLEXITIES = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)", "O(2ⁿ)", "O(h)", "O(n · m)", "O(k)", "O(n · k)"];

function options(correct: string, seed: number): string[] {
  const pool = COMPLEXITIES.filter((c) => c !== correct);
  return shuffle([correct, ...shuffle(pool, seed).slice(0, 3)], seed + 1);
}

/** Complexity quiz: the optimal solution's time and space. */
export function ComplexityQuiz({ problem, onDone }: { problem: Problem; onDone: Done }) {
  const sol = problem.complexity.solution;
  const seed = hash(problem.id);
  const qs = [
    { label: t("Time complexity of the optimal solution"), answer: sol.time, opts: options(sol.time, seed) },
    { label: t("Extra space of the optimal solution"), answer: sol.space, opts: options(sol.space, seed + 7) },
  ];
  const [picked, setPicked] = useState<(string | undefined)[]>([undefined, undefined]);
  const right = qs.filter((q, i) => picked[i] === q.answer).length;
  const all = picked.every((p) => p !== undefined);
  const grade: Grade = right === 2 ? 3 : right === 1 ? 2 : 1;
  return (
    <div className="flex flex-col gap-3">
      <Markdown text={problem.statement} className="text-sm" />
      {qs.map((q, i) => (
        <fieldset key={i} className="rounded-lg border border-line bg-surface p-3">
          <legend className="px-1 text-sm font-semibold">{q.label}</legend>
          <div className="mt-1 flex flex-wrap gap-2">
            {q.opts.map((o) => {
              const chosen = picked[i] === o;
              const show = picked[i] !== undefined;
              return (
                <button key={o} disabled={show} onClick={() => setPicked(picked.map((p, j) => (j === i ? o : p)))}
                  className={cx("rounded-md border px-3 py-1.5 font-mono text-sm",
                    show && o === q.answer ? "border-ok bg-ok/10" : chosen ? "border-bad bg-bad/10" : "border-line hover:border-line-strong")}>
                  {o}
                </button>
              );
            })}
          </div>
        </fieldset>
      ))}
      {all && (
        <>
          <Markdown text={problem.lesson.complexity ?? ""} className="text-sm" />
          <GradeNote grade={grade} onSave={() => onDone(grade)}>{t("{r} of 2 right.", { r: right })}</GradeNote>
        </>
      )}
    </div>
  );
}

/** Visual recall: watch the first half of the visualization, then predict each remaining step. */
export function VisualRecall({ problem, onDone }: { problem: Problem; onDone: Done }) {
  const [[right, answered, total], setScore] = useState<[number, number, number]>([0, 0, 0]);
  const onScore = useCallback((r: number, a: number, n: number) => setScore([r, a, n]), []);
  const grade: Grade = total && right / total >= 0.8 ? 3 : total && right / total >= 0.5 ? 2 : 1;
  return (
    <div className="flex flex-col gap-3">
      <p className="text-sm text-muted">{t("Watch the first half of the run, then predict each remaining step before it happens.")}</p>
      <Player problem={problem} recall onScore={onScore} />
      {total > 0 && answered === total && (
        <GradeNote grade={grade} onSave={() => onDone(grade)}>{t("{r} of {n} predictions right.", { r: right, n: total })}</GradeNote>
      )}
    </div>
  );
}
