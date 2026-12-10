import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { Problem, VizFrame } from "../../types";
import { python } from "../../py/client";
import { Button, Chip, Kbd, Spinner, cx } from "../ui";
import { StructView, fmt } from "./structures";

const SPEEDS = [0.5, 1, 2];

export function Player({ problem, active = true }: { problem: Problem; active?: boolean }) {
  const runs = problem.viz;
  const [sel, setSel] = useState<number | "custom">(0);
  const [custom, setCustom] = useState<{ frames: VizFrame[]; result: unknown } | null>(null);
  const frames = sel === "custom" ? custom?.frames ?? [] : runs[sel]?.frames ?? [];
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const frame = frames[Math.min(step, frames.length - 1)];
  const last = frames.length - 1;

  const go = useCallback((n: number) => setStep(() => Math.max(0, Math.min(last, n))), [last]);
  useEffect(() => { setStep(0); setPlaying(false); }, [sel, custom]);

  useEffect(() => {
    if (!playing) return;
    if (step >= last) { setPlaying(false); return; }
    const t = setTimeout(() => setStep((s) => s + 1), 1300 / speed);
    return () => clearTimeout(t);
  }, [playing, step, last, speed]);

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

  if (runs.length === 0) {
    return <p className="text-sm text-muted">A visualization for this problem hasn't been written yet.</p>;
  }

  const arrays = frame?.structs.filter((s) => s.kind === "array") ?? [];
  const side = frame?.structs.filter((s) => s.kind !== "array") ?? [];
  const resultValue = sel === "custom" ? custom?.result : runs[sel as number]?.result;

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-1.5" role="radiogroup" aria-label="Visualization input">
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
      </div>

      {sel === "custom" && <CustomInput problem={problem} onFrames={setCustom} />}

      {frame && (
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
              {arrays.map((s) => <StructView key={s.name} s={s} />)}
              {side.length > 0 && <div className="flex flex-wrap items-start gap-6">{side.map((s) => <StructView key={s.name} s={s} />)}</div>}
            </div>
          </div>

          <div aria-live="polite" className="min-h-[3.5rem] rounded-lg border border-accent/30 bg-accent/5 px-4 py-3 text-[0.95rem] leading-relaxed">
            <span className="mr-2 font-mono text-xs text-accent">{step + 1}/{frames.length}</span>
            {frame.say}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Button variant="ghost" aria-label="First step" onClick={() => { setPlaying(false); go(0); }}>⏮</Button>
            <Button variant="secondary" aria-label="Previous step" onClick={() => { setPlaying(false); go(step - 1); }} disabled={step === 0}>◀ Prev</Button>
            <Button variant="primary" className="min-w-[5.5rem]" onClick={() => { if (step >= last) setStep(0); setPlaying((p) => !p); }}>
              {playing ? "❚❚ Pause" : step >= last ? "↺ Replay" : "▶ Play"}
            </Button>
            <Button variant="secondary" aria-label="Next step" onClick={() => { setPlaying(false); go(step + 1); }} disabled={step >= last}>Next ▶</Button>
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
            <CodePanel code={problem.solution} line={frame.line} />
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
