import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { Divergence, OwnTrace, Problem, VizFrame } from "../../types";
import { python } from "../../py/client";
import { Button, Chip, Kbd, Spinner, cx } from "../ui";
import { InlineMarkdown } from "../Markdown";
import { StructView, fmt } from "./structures";
import { predictions, type Prediction } from "./predict";
import { Compare } from "./Compare";

const SPEEDS = [0.5, 1, 2];

type Answer = { ok: boolean; pick: string | number };

/**
 * The step player (SPEC §6). In Predict mode it stops before steps it can ask about ("where does r go next?") until
 * you answer. `recall` is the visual-recall review: the first half plays freely, the rest is all predictions, and
 * `onScore` reports how it's going.
 */
export function Player({ problem, active = true, recall = false, onScore, own }: {
  problem: Problem; active?: boolean; recall?: boolean; onScore?: (right: number, answered: number, total: number) => void;
  /** Play the learner's own traced run instead of the reference visualizations. */
  own?: OwnTrace;
}) {
  const runs = useMemo(() => (own ? [{ label: "Your code", input: {}, frames: own.frames, result: own.result }] : problem.viz), [own, problem.viz]);
  const bare = recall || !!own;
  const [sel, setSel] = useState<number | "custom">(0);
  const [custom, setCustom] = useState<{ frames: VizFrame[]; result: unknown } | null>(null);
  const frames = sel === "custom" ? custom?.frames ?? [] : runs[sel]?.frames ?? [];
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const frame = frames[Math.min(step, frames.length - 1)];
  const last = frames.length - 1;
  const [mode, setMode] = useState<"watch" | "predict" | "compare">(recall ? "predict" : "watch");
  const [answers, setAnswers] = useState<Record<number, Answer>>({});
  const preds = useMemo(() => predictions(frames, recall ? Math.floor(frames.length / 2) : 0), [frames, recall]);
  const asks = useMemo(() => (mode === "predict" ? new Map(preds.map((p) => [p.at, p])) : new Map<number, Prediction>()), [preds, mode]);
  const answersRef = useRef(answers);
  answersRef.current = answers;
  const question = asks.get(step);
  const blocked = !!question && !(step in answers);

  // Moving forward stops at the first question that hasn't been answered yet.
  const go = useCallback((n: number) => setStep((cur) => {
    const target = Math.max(0, Math.min(last, n));
    for (let k = cur; k < target; k++) if (asks.has(k) && !(k in answersRef.current)) return k;
    return target;
  }), [last, asks]);
  useEffect(() => { setStep(0); setPlaying(false); setAnswers({}); }, [sel, custom, mode]);

  useEffect(() => {
    if (!playing) return;
    if (step >= last || blocked) { setPlaying(false); return; }
    const t = setTimeout(() => go(step + 1), 1300 / speed);
    return () => clearTimeout(t);
  }, [playing, step, last, speed, blocked, go]);

  const right = Object.values(answers).filter((a) => a.ok).length;
  const answered = Object.keys(answers).length;
  useEffect(() => { onScore?.(right, answered, preds.length); }, [onScore, right, answered, preds.length]);
  const answer = (pick: string | number) => {
    if (!question || step in answers) return;
    const ok = pick === question.answer;
    setAnswers((a) => ({ ...a, [step]: { ok, pick } }));
  };

  useEffect(() => {
    if (!active) return;
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement;
      if (t.closest("input, textarea, select, [contenteditable=true], .cm-editor")) return;
      if (e.key === "ArrowRight") { e.preventDefault(); setPlaying(false); go(step + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); setPlaying(false); go(step - 1); }
      else if (e.key === " ") { e.preventDefault(); if (step >= last) setStep(0); setPlaying((p) => !p); }
      else if (e.key === "Home") { go(0); }
      else if (e.key === "End") { go(last); }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [active, go, step, last]);

  const touch = useRef<number | null>(null);

  if (own && own.frames.length === 0) {
    return <p className="text-sm text-muted">Your code didn't run any lines on this input.</p>;
  }
  if (runs.length === 0) {
    return <p className="text-sm text-muted">A visualization for this problem hasn't been written yet.</p>;
  }

  const arrays = frame?.structs.filter((s) => s.kind === "array") ?? [];
  const side = frame?.structs.filter((s) => s.kind !== "array") ?? [];
  const resultValue = sel === "custom" ? custom?.result : runs[sel as number]?.result;

  const mine = question && answers[step];
  const pickFor = (name: string) =>
    question?.kind === "pointer" && question.struct === name
      ? { onPick: mine ? undefined : (i: number) => answer(i), right: mine ? question.answer : undefined, wrong: mine && !mine.ok ? (mine.pick as number) : undefined }
      : undefined;

  return (
    <div className="flex flex-col gap-3">
      {!bare && (
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex overflow-hidden rounded-lg border border-line" role="radiogroup" aria-label="Mode">
            {(problem.brute ? ["watch", "predict", "compare"] as const : ["watch", "predict"] as const).map((m) => (
              <button key={m} role="radio" aria-checked={mode === m} onClick={() => setMode(m)}
                className={cx("px-3 py-1 text-xs capitalize", mode === m ? "bg-raised text-ink" : "text-muted hover:text-ink")}>{m}</button>
            ))}
          </div>
          {mode === "predict" && (preds.length > 0
            ? <Chip tone={answered && right === answered ? "ok" : "default"}>Predictions {right}/{answered} · {preds.length} in this run</Chip>
            : <span className="text-xs text-faint">No prediction stops in this run; it plays like Watch.</span>)}
        </div>
      )}
      {mode === "compare" && <Compare problem={problem} />}
      {!bare && mode !== "compare" && <div className="flex flex-wrap items-center gap-1.5" role="radiogroup" aria-label="Visualization input">
        {runs.map((r, i) => (
          <button key={r.label} role="radio" aria-checked={sel === i} onClick={() => setSel(i)}
            className={cx("rounded-full border px-2.5 py-1 text-xs transition-colors", sel === i ? "border-accent bg-accent/15 text-accent" : "border-line text-muted hover:text-ink")}>
            {r.label}
          </button>
        ))}
        <button role="radio" aria-checked={sel === "custom"} onClick={() => setSel("custom")}
          className={cx("rounded-full border px-2.5 py-1 text-xs transition-colors", sel === "custom" ? "border-accent bg-accent/15 text-accent" : "border-dashed border-line text-muted hover:text-ink")}>
          Your input…
        </button>
      </div>}

      {mode !== "compare" && sel === "custom" && <CustomInput problem={problem} onFrames={setCustom} />}

      {mode !== "compare" && frame && (
        <>
          <div
            className="rounded-xl border border-line bg-surface p-4"
            onTouchStart={(e) => { touch.current = e.touches[0].clientX; }}
            onTouchEnd={(e) => {
              if (touch.current === null) return;
              const dx = e.changedTouches[0].clientX - touch.current;
              if (Math.abs(dx) > 40) { setPlaying(false); go(step + (dx < 0 ? 1 : -1)); }
              touch.current = null;
            }}
          >
            <div className="flex flex-col gap-4">
              {arrays.map((s) => <StructView key={s.name} s={s} pick={pickFor(s.name)} />)}
              {side.length > 0 && <div className="flex flex-wrap items-start gap-6">{side.map((s) => <StructView key={s.name} s={s} />)}</div>}
            </div>
          </div>

          <div aria-live="polite" className="min-h-[3.5rem] rounded-lg border border-accent/30 bg-accent/5 px-4 py-3 text-[0.95rem] leading-relaxed">
            <span className="mr-2 font-mono text-xs text-accent">{step + 1}/{frames.length}</span>
            {own ? <InlineMarkdown text={frame.say} /> : frame.say}
          </div>

          {own?.divergence && <DivergenceNote d={own.divergence} at={step} errored={!!own.error_at} onJump={(n) => { setPlaying(false); go(n); }} />}
          {own?.truncated && step === last && <p className="text-xs text-faint">The drawing stops after {frames.length} steps. A smaller input shows the whole run.</p>}

          {question && <PredictCard q={question} mine={mine || undefined} onAnswer={answer} />}

          <div className="flex flex-wrap items-center gap-2">
            <Button variant="ghost" aria-label="First step" onClick={() => { setPlaying(false); go(0); }}>⏮</Button>
            <Button variant="secondary" onClick={() => { setPlaying(false); go(step - 1); }} disabled={step === 0}><span aria-hidden="true">◀ </span>Prev<span className="sr-only">ious step</span></Button>
            <Button variant="primary" className="min-w-[5.5rem]" onClick={() => { if (step >= last) setStep(0); setPlaying((p) => !p); }}>
              {playing ? "❚❚ Pause" : step >= last ? "↺ Replay" : "▶ Play"}
            </Button>
            <Button variant="secondary" onClick={() => { setPlaying(false); go(step + 1); }} disabled={step >= last || blocked}>Next<span className="sr-only"> step</span><span aria-hidden="true"> ▶</span></Button>
            <input type="range" min={0} max={last} value={step} aria-label="Scrub steps"
              onChange={(e) => { setPlaying(false); go(Number(e.target.value)); }} className="mx-1 min-w-24 flex-1 accent-sky-400" />
            <div className="flex overflow-hidden rounded-lg border border-line" role="group" aria-label="Speed">
              {SPEEDS.map((s) => (
                <button key={s} onClick={() => setSpeed(s)} className={cx("px-2 py-1 text-xs", speed === s ? "bg-raised text-ink" : "text-muted")}>{s}×</button>
              ))}
            </div>
          </div>
          <p className="hidden text-xs text-faint md:block"><Kbd>←</Kbd> <Kbd>→</Kbd> step · <Kbd>Space</Kbd> play/pause · swipe on touch screens</p>

          <div className="grid gap-3 lg:grid-cols-[1fr_auto]">
            <CodePanel code={own?.code ?? problem.solution} line={frame.line} />
            <div className="min-w-[10rem] rounded-lg border border-line bg-surface p-3">
              <div className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-faint">Variables</div>
              {Object.keys(frame.vars).length === 0 && <span className="text-xs italic text-faint">none yet</span>}
              <div className="flex flex-col gap-1">
                {Object.entries(frame.vars).map(([k, v]) => (
                  <div key={k} className="flex justify-between gap-3 font-mono text-sm"><span className="text-muted">{k}</span><span>{fmt(v)}</span></div>
                ))}
              </div>
              {step === last && resultValue !== undefined && (
                <div className="mt-3 border-t border-line pt-2 font-mono text-sm"><span className="text-muted">returns </span><span className="text-ok">{fmt(resultValue)}</span></div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}

function DivergenceNote({ d, at, errored, onJump }: { d: Divergence; at: number; errored: boolean; onJump: (n: number) => void }) {
  if (d.index === null) return null;
  const show = (v: unknown) => <code className="font-mono">{fmt(v)}</code>;
  const did = (what: string | undefined, v: unknown) => (what ? <code className="font-mono">{what}</code> : show(v));
  const matched = d.same_before === 0 ? "" : ` The ${d.same_before} value${d.same_before === 1 ? "" : "s"} produced before that matched.`;
  const here = d.frame !== undefined && at === d.frame;
  let text;
  if (d.mine_final && d.reference_final) {
    text = <>Every value along the way matched the reference; the difference is the answer itself: yours is {show(d.mine)}, the reference's is {show(d.reference)}.</>;
  } else if (d.mine_final) {
    text = <>Your code returned {show(d.mine)} here, but the reference wasn't done: next it did {did(d.reference_what, d.reference)}.{matched}</>;
  } else if (d.reference_final) {
    text = <>The reference would return {show(d.reference)} at this point, but your code kept going and did {did(d.mine_what, d.mine)}.{matched}</>;
  } else if (d.mine === null || d.mine === undefined) {
    text = <>Your code {errored ? "raised an error" : "stopped"} where the reference went on to do {did(d.reference_what, d.reference)}.{matched}</>;
  } else if (d.reference === null || d.reference === undefined) {
    text = <>Your code did {did(d.mine_what, d.mine)} after the reference had finished.{matched}</>;
  } else {
    text = <>First difference{d.line ? ` (line ${d.line})` : ""}: your code did {did(d.mine_what, d.mine)} where the reference did {did(d.reference_what, d.reference)}.{matched}</>;
  }
  return (
    <div role="note" aria-label="First difference from the reference"
      className={cx("flex flex-wrap items-center gap-2 rounded-lg border px-4 py-2 text-sm", here ? "border-bad bg-bad/10" : "border-bad/40 bg-bad/5")}>
      <span className="font-semibold text-bad">{here ? "This step" : "Divergence"}</span>
      <span className="flex-1">{text}</span>
      {d.frame !== undefined && !here && <Button variant="secondary" onClick={() => onJump(d.frame!)}>Jump to step {d.frame + 1}</Button>}
    </div>
  );
}

function PredictCard({ q, mine, onAnswer }: { q: Prediction; mine?: Answer; onAnswer: (pick: string | number) => void }) {
  const shown = (v: string | number) => (typeof v === "number" ? `index ${v}` : v);
  return (
    <div className="flex flex-col gap-2 rounded-lg border border-ptr/40 bg-ptr/5 px-4 py-3" role="group" aria-label="Predict the next step">
      <div className="text-sm font-semibold"><span className="mr-2 text-ptr">Predict</span><InlineMarkdown text={q.prompt} /></div>
      {q.kind === "choice" && (
        <div className="flex flex-wrap gap-2">
          {q.options.map((o) => (
            <button key={o} disabled={!!mine} onClick={() => onAnswer(o)}
              className={cx("rounded-md border px-3 py-1 font-mono text-sm transition-colors",
                mine && o === q.answer ? "border-ok bg-ok/15 text-ink" : mine && o === mine.pick ? "border-bad bg-bad/15 text-ink" : "border-line-strong bg-raised hover:border-accent",
                mine && o !== q.answer && o !== mine.pick && "opacity-50")}>
              {o}
            </button>
          ))}
        </div>
      )}
      {q.kind === "pointer" && !mine && <span className="text-xs text-muted">Tap the cell in {q.struct} where <code>{q.label}</code> will be.</span>}
      {mine && (
        <p aria-live="polite" className={cx("text-sm", mine.ok ? "text-ok" : "text-bad")}>
          {mine.ok ? "✓ Right." : `✗ Not quite: it's ${shown(q.answer)}, not ${shown(mine.pick)}.`}
          <span className="ml-2 text-muted">Press Next to see it happen.</span>
        </p>
      )}
    </div>
  );
}

function CodePanel({ code, line }: { code: string; line: number }) {
  const lines = useMemo(() => code.replace(/\n$/, "").split("\n"), [code]);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = box.current?.querySelector<HTMLElement>(`[data-line="${line}"]`);
    const c = box.current;
    if (el && c && (el.offsetTop < c.scrollTop || el.offsetTop > c.scrollTop + c.clientHeight - 24)) c.scrollTop = el.offsetTop - 40;
  }, [line]);
  return (
    <div ref={box} className="relative max-h-72 overflow-auto rounded-lg border border-line bg-[#0a0e14] py-2 font-mono text-[13px] leading-6 scrollbar-thin">
      {lines.map((l, i) => (
        <div key={i} data-line={i + 1} className={cx("flex whitespace-pre pr-4", i + 1 === line && "bg-ptr/15")}>
          <span className={cx("w-9 shrink-0 select-none pr-3 text-right", i + 1 === line ? "text-ptr" : "text-faint")}>{i + 1}</span>
          <span className={cx(i + 1 === line ? "text-ink" : "text-muted")}>{l || " "}</span>
          {i + 1 === line && <span className="sr-only"> (current line)</span>}
        </div>
      ))}
    </div>
  );
}

function CustomInput({ problem, onFrames }: { problem: Problem; onFrames: (f: { frames: VizFrame[]; result: unknown } | null) => void }) {
  const params = problem.spec.params;
  const first = problem.examples[0]?.input ?? {};
  const [fields, setFields] = useState<Record<string, string>>(() => Object.fromEntries(params.map((p) => [p.name, JSON.stringify(first[p.name] ?? null)])));
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setError(null);
    const input: Record<string, unknown> = {};
    for (const p of params) {
      try { input[p.name] = JSON.parse(fields[p.name]); }
      catch { setError(`${p.name}: not valid JSON (strings need double quotes, e.g. "abc").`); return; }
    }
    setBusy(true);
    const res = await python.visualize(problem, input);
    setBusy(false);
    if ("error" in res) { setError(res.error); onFrames(null); } else onFrames(res);
  };

  return (
    <form className="flex flex-col gap-2 rounded-lg border border-line bg-surface p-3" onSubmit={(e) => { e.preventDefault(); submit(); }}>
      {params.map((p) => (
        <label key={p.name} className="flex flex-col gap-1 text-xs text-muted sm:flex-row sm:items-center">
          <span className="w-20 shrink-0 font-mono">{p.name}</span>
          <input value={fields[p.name]} onChange={(e) => setFields({ ...fields, [p.name]: e.target.value })}
            className="flex-1 rounded-md border border-line bg-canvas px-2 py-1.5 font-mono text-sm text-ink" spellCheck={false} autoCapitalize="off" />
        </label>
      ))}
      <div className="flex items-center gap-2">
        <Button type="submit" variant="primary" disabled={busy}>{busy ? <><Spinner /> Running…</> : "Visualize"}</Button>
        <span className="text-xs text-faint">Runs the annotated reference solution on your input, in your browser.</span>
      </div>
      {error && <Chip tone="bad">{error}</Chip>}
    </form>
  );
}
