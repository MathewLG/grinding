import { useState } from "react";
import type { Problem } from "../types";
import { regradeSolve, type ProblemProgress } from "../lib/db";
import { GRADES, describeDue } from "../lib/srs";
import { AskBox } from "./AskBox";
import { href } from "../lib/router";
import { nextProblem } from "../content";
import { Markdown } from "./Markdown";
import { Button, Chip, cx } from "./ui";

export function Debrief({ problem, progress, onOpen, code }: { problem: Problem; progress: ProblemProgress; onOpen: (tab: "lesson" | "visualize") => void; code: string }) {
  const [ticked, setTicked] = useState<boolean[]>(() => problem.key_points.map(() => false));
  const [text, setText] = useState("");
  const next = nextProblem(problem.id);
  const opt = problem.complexity.solution;
  const helped = progress.rung > 0;

  return (
    <section className="flex flex-col gap-3 rounded-lg border border-ok/40 bg-ok/5 p-4">
      <div className="text-sm">
        {progress.status === "mastered" ? <><b className="text-ok">Mastered.</b> Solved unaided on a later day.</>
          : progress.rung >= 5 ? <><b className="text-accent">Learned.</b> You used the walkthrough or the solution, so this comes back for an unaided retry.</>
          : helped ? <><b className="text-ok">Solved</b> with {progress.rung} rung{progress.rung > 1 ? "s" : ""} of help. An unaided solve on another day marks it mastered.</>
          : <><b className="text-ok">Solved unaided.</b> Solve it unaided again on another day to master it.</>}
      </div>
      {progress.card && (
        <div className="flex flex-col gap-2 rounded-lg border border-line bg-surface p-3">
          <div className="text-sm"><b>How did it go?</b> <span className="text-muted">The highlighted rating is suggested from the help you used, failed submits and time. Change it if it felt different.</span></div>
          <div className="flex flex-wrap gap-2" role="group" aria-label="Self-rating">
            {GRADES.map((g) => (
              <button key={g.grade} title={g.hint} aria-pressed={progress.lastGrade === g.grade} onClick={() => regradeSolve(problem.id, g.grade)}
                className={cx("rounded-md border px-3 py-1.5 text-sm", progress.lastGrade === g.grade ? "border-accent bg-accent/15 text-ink" : "border-line text-muted hover:border-line-strong")}>
                {g.label}
              </button>
            ))}
          </div>
          <p className="text-sm text-muted">Next review: <b className="text-ink">{describeDue(progress.card.due)}</b>.</p>
        </div>
      )}
      {opt && <p className="text-sm">Optimal: <Chip tone="ok">time {opt.time}</Chip> <Chip tone="ok">space {opt.space}</Chip>. Does yours match?</p>}
      <div className="flex flex-wrap gap-2">
        <Button onClick={() => onOpen("lesson")}>Read the lesson</Button>
        <Button onClick={() => onOpen("visualize")}>Watch the visualization</Button>
        {next && <a href={href.problem(next)}><Button variant="primary">Next problem →</Button></a>}
      </div>
      <details className="rounded-lg border border-line bg-surface p-3">
        <summary className="cursor-pointer text-sm font-semibold">Compare with the reference solution</summary>
        <div className="mt-2 grid gap-2 xl:grid-cols-2">
          <div><div className="mb-1 text-xs text-muted">Yours</div><Markdown text={"```python\n" + code.trimEnd() + "\n```"} /></div>
          <div><div className="mb-1 text-xs text-muted">Reference</div><Markdown text={"```python\n" + problem.solution.trimEnd() + "\n```"} /></div>
        </div>
      </details>
      <details className="rounded-lg border border-line bg-surface p-3">
        <summary className="cursor-pointer text-sm font-semibold">Explain it back (2 minutes)</summary>
        <p className="mt-2 text-sm text-muted">Write the solution in your own words, then tick each key point you covered. Missing points are what to review.</p>
        <textarea value={text} onChange={(e) => setText(e.target.value)} rows={4} placeholder="The idea is…"
          className="mt-2 w-full rounded-md border border-line bg-canvas p-2 text-sm" />
        <ul className="mt-2 flex flex-col gap-1.5">
          {problem.key_points.map((k, i) => (
            <li key={i}>
              <label className="flex items-start gap-2 text-sm">
                <input type="checkbox" className="mt-1 accent-emerald-500" checked={ticked[i]} onChange={() => setTicked(ticked.map((t, j) => (j === i ? !t : t)))} />
                <Markdown text={k} className="text-sm" />
              </label>
            </li>
          ))}
        </ul>
      </details>
      <AskBox problemId={problem.id} />
    </section>
  );
}
