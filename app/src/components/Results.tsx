import { useMemo, useState } from "react";
import type { OwnTrace, Problem, RunResult, SmallFailure, TestResult } from "../types";
import { matchMistakes } from "../lib/mistakes";
import { InlineMarkdown } from "./Markdown";
import { Button, Chip, Spinner, cx } from "./ui";
import { Player } from "./viz/Player";
import { python } from "../py/client";
import { GrowthChart } from "./GrowthChart";
import { fmt } from "./viz/structures";

const STATUS: Record<RunResult["status"], { label: string; tone: string }> = {
  accepted: { label: "Accepted", tone: "text-ok" },
  wrong_answer: { label: "Wrong answer", tone: "text-bad" },
  runtime_error: { label: "Runtime error", tone: "text-bad" },
  compile_error: { label: "Syntax error", tone: "text-bad" },
  tle: { label: "Time limit exceeded", tone: "text-warn" },
};

export function Results({ problem, result, running, loadingPython, progress, onJumpToLine, small, onUseInput, children }: {
  problem: Problem;
  result: RunResult | null;
  running: boolean;
  loadingPython: boolean;
  progress?: string;
  onJumpToLine?: (line: number) => void;
  small?: SmallFailure | null | "searching";
  onUseInput?: (input: Record<string, unknown>) => void;
  children?: React.ReactNode; // debrief slot
}) {
  const mistakes = useMemo(() => (result ? matchMistakes(result, problem.mistakes) : []), [result, problem.mistakes]);

  if (running) {
    return (
      <div className="flex items-center gap-2 p-4 text-sm text-muted" role="status">
        <Spinner />
        {loadingPython ? "Starting Python in your browser (first run only, a few seconds)…" : `Running tests${progress ? ` · ${progress}` : "…"}`}
      </div>
    );
  }
  if (!result) {
    return (
      <div className="flex flex-col gap-3 p-4 text-sm text-muted">
        {children}
        <p><b className="text-ink">Run</b> checks the visible examples (and your custom input). <b className="text-ink">Submit</b> runs every test, including hidden edge cases and a performance test.</p>
      </div>
    );
  }

  const st = STATUS[result.status];
  const failedFirst = result.tests.find((t) => !t.passed);

  return (
    <div className="flex flex-col gap-3 p-4" aria-live="polite">
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
        <h2 className={cx("text-lg font-semibold", st.tone)}>{st.label}</h2>
        {result.total !== undefined && <span className="text-sm text-muted">{result.passed}/{result.total} tests passed{result.mode === "run" ? " (visible tests)" : ""}</span>}
      </div>

      {result.status === "compile_error" && result.error && <ErrorBox error={result.error} onJumpToLine={onJumpToLine} />}

      {result.status === "tle" && result.tests.length === 0 && (
        <div className="rounded-lg border border-warn/40 bg-warn/10 p-3 text-sm">
          Your code didn't finish{result.timedOutTest ? <> on test <b>{result.timedOutTest}</b></> : null}, so it was stopped.
          The most likely cause is an <b>infinite loop</b>: check that every loop moves towards its exit condition (a pointer that
          never advances, or a <code>while</code> whose condition never becomes false).
        </div>
      )}

      {mistakes.map(({ mistake }) => (
        <div key={mistake.id} className="rounded-lg border border-warn/40 bg-warn/5 p-3 text-sm">
          <div className="mb-1 text-xs font-semibold uppercase tracking-wider text-warn">Likely cause</div>
          <p><InlineMarkdown text={mistake.message} /></p>
          {mistake.fix_hint && <p className="mt-1.5 text-muted"><span className="text-ink">Try:</span> <InlineMarkdown text={mistake.fix_hint} /></p>}
        </div>
      ))}

      {small === "searching" && <div className="flex items-center gap-2 text-xs text-muted"><Spinner className="h-3 w-3" /> Looking for a smaller input that also fails…</div>}
      {small && small !== "searching" && <SmallestFailure problem={problem} f={small} onUse={onUseInput} onJumpToLine={onJumpToLine} />}

      {children}

      <div className="flex flex-col gap-2">
        {result.tests.map((t) => <TestRow key={t.id} t={t} defaultOpen={t === failedFirst} onJumpToLine={onJumpToLine} />)}
      </div>
    </div>
  );
}

function SmallestFailure({ problem, f, onUse, onJumpToLine }: { problem: Problem; f: SmallFailure; onUse?: (i: Record<string, unknown>) => void; onJumpToLine?: (l: number) => void }) {
  const [own, setOwn] = useState<OwnTrace | { error: string } | "loading" | null>(null);
  const traceable = !!f.code && !problem.spec.design;
  const visualize = async () => {
    setOwn("loading");
    setOwn(await python.traceOwn(problem, f.code!, f.input));
  };
  return (
    <div className="rounded-lg border border-accent/40 bg-accent/5 p-3 text-sm">
      <div className="mb-1 text-xs font-semibold uppercase tracking-wider text-accent">Smallest failing input found</div>
      <p className="mb-2 text-muted">Small cases are much easier to trace by hand. Walk through your code on this one.</p>
      <div className="flex flex-col gap-2">
        {Object.entries(f.input).map(([k, v]) => <Field key={k} label={k}><Value v={v} /></Field>)}
        <Field label="Expected"><Value v={f.expected} tone="ok" /></Field>
        {f.error ? <ErrorBox error={f.error} onJumpToLine={onJumpToLine} /> : <Field label="Your output"><Value v={f.actual} tone="bad" /></Field>}
      </div>
      <div className="mt-2 flex flex-wrap items-center gap-3">
        {traceable && own === null && <Button variant="secondary" onClick={visualize}>Visualize your run</Button>}
        {onUse && <button className="text-xs text-accent underline underline-offset-2" onClick={() => onUse(f.input)}>Add as custom input</button>}
      </div>
      {own === "loading" && <p className="mt-2 flex items-center gap-2 text-xs text-muted"><Spinner className="h-3 w-3" /> Tracing your code…</p>}
      {own && own !== "loading" && "error" in own && <p className="mt-2 text-xs text-muted">{own.error}</p>}
      {own && own !== "loading" && "frames" in own && (
        <section className="mt-3 border-t border-line pt-3" aria-label="Your run, step by step">
          <p className="mb-2 text-xs text-muted">Your code on this input, line by line. The drawing is automatic, so the narration only says what changed.</p>
          <Player problem={problem} own={own} active={false} />
        </section>
      )}
    </div>
  );
}

function ErrorBox({ error, onJumpToLine }: { error: NonNullable<TestResult["error"]>; onJumpToLine?: (l: number) => void }) {
  return (
    <div className="rounded-lg border border-bad/40 bg-bad/10 p-3 text-sm">
      <div className="font-mono text-xs text-bad">
        {error.type}: {error.message}
        {error.line && (
          <button className="ml-2 underline underline-offset-2" onClick={() => onJumpToLine?.(error.line!)}>line {error.line}</button>
        )}
      </div>
      <p className="mt-1.5"><InlineMarkdown text={error.explain} /></p>
    </div>
  );
}

function Value({ v, tone }: { v: unknown; tone?: "ok" | "bad" }) {
  const text = typeof v === "string" && (v.endsWith("…") || v.startsWith("(")) ? v : fmt(v);
  return <code className={cx("block whitespace-pre-wrap break-all rounded-md border border-line bg-canvas px-2 py-1 font-mono text-[13px]", tone === "bad" && "border-bad/50 text-bad", tone === "ok" && "text-ok")}>{text}</code>;
}

function TestRow({ t, defaultOpen, onJumpToLine }: { t: TestResult; defaultOpen: boolean; onJumpToLine?: (l: number) => void }) {
  const [open, setOpen] = useState(defaultOpen);
  const perf = t.tags.includes("perf");
  return (
    <div className={cx("rounded-lg border", t.passed ? "border-line" : "border-bad/40")}>
      <button onClick={() => setOpen(!open)} aria-expanded={open} className="flex w-full items-center gap-2 px-3 py-2 text-left text-sm">
        <span className={cx("font-bold", t.passed ? "text-ok" : t.tle ? "text-warn" : "text-bad")} aria-hidden="true">{t.passed ? "✓" : t.tle ? "⏱" : "✗"}</span>
        <span className="sr-only">{t.passed ? "passed" : "failed"}</span>
        <span className="font-medium">{t.id.startsWith("custom") ? `Custom ${t.id.split("-")[1]}` : perf ? "Performance test" : `Test ${t.id.slice(1)}`}</span>
        {!t.visible && !perf && <Chip>hidden</Chip>}
        <span className="flex flex-wrap gap-1">{t.tags.filter((x) => x !== "custom").map((tag) => <Chip key={tag} tone={t.passed ? "default" : "bad"}>{tag}</Chip>)}</span>
        {t.ms !== undefined && <span className="ml-auto shrink-0 font-mono text-xs text-faint">{t.ms} ms</span>}
        <span className="text-faint" aria-hidden="true">{open ? "▾" : "▸"}</span>
      </button>
      {open && (
        <div className="flex flex-col gap-2 border-t border-line px-3 py-3 text-sm">
          {typeof t.input === "string" ? (
            <Field label="Input"><Value v={t.input} /></Field>
          ) : (
            Object.entries(t.input ?? {}).map(([k, v]) => <Field key={k} label={k}><Value v={v} /></Field>)
          )}
          {t.error ? (
            <ErrorBox error={t.error} onJumpToLine={onJumpToLine} />
          ) : (
            <>
              {t.expected !== null && t.expected !== undefined && <Field label="Expected"><Value v={t.expected} tone="ok" /></Field>}
              {t.actual !== undefined && <Field label="Your output"><Value v={t.actual} tone={t.passed ? undefined : "bad"} /></Field>}
            </>
          )}
          {t.tle && t.too_many_reads && (
            <p className="rounded-md border border-warn/40 bg-warn/10 p-2">
              Correct, but it reads too much of the input: <b>{t.reads?.toLocaleString()}</b> element reads against a limit of{" "}
              <b>{t.read_limit?.toLocaleString()}</b>{t.read_target ? <> ({t.read_target})</> : null}.
              A linear scan touches every element; this problem expects you to <b>discard half of the remaining range</b> with each look.
            </p>
          )}
          {t.tle && !t.too_many_reads && (
            <p className="rounded-md border border-warn/40 bg-warn/10 p-2">
              Correct, but too slow: <b>{t.ms} ms</b> against a budget of <b>{t.budget_ms} ms</b> (the reference took {t.ref_ms} ms on this device).
              The logic is probably right, but the <b>time complexity</b> is too high. Look for a nested loop or a repeated scan you could replace with a lookup.
            </p>
          )}
          {t.tle && !t.too_many_reads && t.growth && <GrowthChart g={t.growth} />}
          {t.stdout && <Field label="stdout"><pre className="max-h-40 overflow-auto rounded-md border border-line bg-canvas px-2 py-1 font-mono text-xs">{t.stdout}</pre></Field>}
        </div>
      )}
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <div className="mb-0.5 font-mono text-[11px] text-faint">{label}</div>
      {children}
    </div>
  );
}
