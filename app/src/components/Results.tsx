import { t } from "../lib/i18n";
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
  accepted: { label: t("Accepted"), tone: "text-ok" },
  wrong_answer: { label: t("Wrong answer"), tone: "text-bad" },
  runtime_error: { label: t("Runtime error"), tone: "text-bad" },
  compile_error: { label: t("Syntax error"), tone: "text-bad" },
  tle: { label: t("Time limit exceeded"), tone: "text-warn" },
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
        {loadingPython ? t("Starting Python in your browser (first run only, a few seconds)…") : progress ? t("Running tests · {p}", { p: progress }) : t("Running tests…")}
      </div>
    );
  }
  if (!result) {
    return (
      <div className="flex flex-col gap-3 p-4 text-sm text-muted">
        {children}
        <p><b className="text-ink">{t("Run")}</b> {t("checks the visible examples (and your custom input).")} <b className="text-ink">{t("Submit")}</b> {t("runs every test, including hidden edge cases and a performance test.")}</p>
      </div>
    );
  }

  const st = STATUS[result.status];
  const failedFirst = result.tests.find((t) => !t.passed);

  return (
    <div className="flex flex-col gap-3 p-4" aria-live="polite">
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
        <h2 className={cx("text-lg font-semibold", st.tone)}>{st.label}</h2>
        {result.total !== undefined && <span className="text-sm text-muted">{t("{p}/{n} tests passed", { p: result.passed ?? 0, n: result.total })}{result.mode === "run" ? t(" (visible tests)") : ""}</span>}
      </div>

      {result.status === "compile_error" && result.error && <ErrorBox error={result.error} onJumpToLine={onJumpToLine} />}

      {result.status === "tle" && result.tests.length === 0 && (
        <div className="rounded-lg border border-warn/40 bg-warn/10 p-3 text-sm">
          {t("Your code didn't finish")}{result.timedOutTest ? <> {t("on test")} <b>{result.timedOutTest}</b></> : null}{t(", so it was stopped.")}{" "}
          {t("The most likely cause is an")} <b>{t("infinite loop")}</b>{t(": check that every loop moves towards its exit condition (a pointer that never advances, or a")}{" "}
          <code>while</code> {t("whose condition never becomes false).")}
        </div>
      )}

      {mistakes.map(({ mistake }) => (
        <div key={mistake.id} className="rounded-lg border border-warn/40 bg-warn/5 p-3 text-sm">
          <div className="mb-1 text-xs font-semibold uppercase tracking-wider text-warn">{t("Likely cause")}</div>
          <p><InlineMarkdown text={mistake.message} /></p>
          {mistake.fix_hint && <p className="mt-1.5 text-muted"><span className="text-ink">{t("Try:")}</span> <InlineMarkdown text={mistake.fix_hint} /></p>}
        </div>
      ))}

      {small === "searching" && <div className="flex items-center gap-2 text-xs text-muted"><Spinner className="h-3 w-3" /> {t("Looking for a smaller input that also fails…")}</div>}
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
      <div className="mb-1 text-xs font-semibold uppercase tracking-wider text-accent">{t("Smallest failing input found")}</div>
      <p className="mb-2 text-muted">{t("Small cases are much easier to trace by hand. Walk through your code on this one.")}</p>
      <div className="flex flex-col gap-2">
        {Object.entries(f.input).map(([k, v]) => <Field key={k} label={k}><Value v={v} /></Field>)}
        <Field label={t("Expected")}><Value v={f.expected} tone="ok" /></Field>
        {f.error ? <ErrorBox error={f.error} onJumpToLine={onJumpToLine} /> : <Field label={t("Your output")}><Value v={f.actual} tone="bad" /></Field>}
      </div>
      <div className="mt-2 flex flex-wrap items-center gap-3">
        {traceable && own === null && <Button variant="secondary" onClick={visualize}>{t("Visualize your run")}</Button>}
        {onUse && <button className="text-xs text-accent underline underline-offset-2" onClick={() => onUse(f.input)}>{t("Add as custom input")}</button>}
      </div>
      {own === "loading" && <p className="mt-2 flex items-center gap-2 text-xs text-muted"><Spinner className="h-3 w-3" /> {t("Tracing your code…")}</p>}
      {own && own !== "loading" && "error" in own && <p className="mt-2 text-xs text-muted">{own.error}</p>}
      {own && own !== "loading" && "frames" in own && (
        <section className="mt-3 border-t border-line pt-3" aria-label={t("Your run, step by step")}>
          <p className="mb-2 text-xs text-muted">{t("Your code on this input, line by line. The drawing is automatic, so the narration only says what changed.")}</p>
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
          <button className="ml-2 underline underline-offset-2" onClick={() => onJumpToLine?.(error.line!)}>{t("line {n}", { n: error.line })}</button>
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

function TestRow({ t: tr, defaultOpen, onJumpToLine }: { t: TestResult; defaultOpen: boolean; onJumpToLine?: (l: number) => void }) {
  const [open, setOpen] = useState(defaultOpen);
  const perf = tr.tags.includes("perf");
  return (
    <div className={cx("rounded-lg border", tr.passed ? "border-line" : "border-bad/40")}>
      <button onClick={() => setOpen(!open)} aria-expanded={open} className="flex w-full items-center gap-2 px-3 py-2 text-left text-sm">
        <span className={cx("font-bold", tr.passed ? "text-ok" : tr.tle ? "text-warn" : "text-bad")} aria-hidden="true">{tr.passed ? "✓" : tr.tle ? "⏱" : "✗"}</span>
        <span className="sr-only">{tr.passed ? t("passed") : t("failed")}</span>
        <span className="font-medium">{tr.id.startsWith("custom") ? t("Custom {n}", { n: tr.id.split("-")[1] }) : perf ? t("Performance test") : t("Test {n}", { n: tr.id.slice(1) })}</span>
        {!tr.visible && !perf && <Chip>{t("hidden")}</Chip>}
        <span className="flex flex-wrap gap-1">{tr.tags.filter((x) => x !== "custom").map((tag) => <Chip key={tag} tone={tr.passed ? "default" : "bad"}>{tag}</Chip>)}</span>
        {tr.ms !== undefined && <span className="ml-auto shrink-0 font-mono text-xs text-faint">{tr.ms} ms</span>}
        <span className="text-faint" aria-hidden="true">{open ? "▾" : "▸"}</span>
      </button>
      {open && (
        <div className="anim-rise flex flex-col gap-2 border-t border-line px-3 py-3 text-sm">
          {typeof tr.input === "string" ? (
            <Field label={t("Input")}><Value v={tr.input} /></Field>
          ) : (
            Object.entries(tr.input ?? {}).map(([k, v]) => <Field key={k} label={k}><Value v={v} /></Field>)
          )}
          {tr.error ? (
            <ErrorBox error={tr.error} onJumpToLine={onJumpToLine} />
          ) : (
            <>
              {tr.expected !== null && tr.expected !== undefined && <Field label={t("Expected")}><Value v={tr.expected} tone="ok" /></Field>}
              {tr.actual !== undefined && <Field label={t("Your output")}><Value v={tr.actual} tone={tr.passed ? undefined : "bad"} /></Field>}
            </>
          )}
          {tr.tle && tr.too_many_reads && (
            <p className="rounded-md border border-warn/40 bg-warn/10 p-2">
              {t("Correct, but it reads too much of the input:")} <b>{tr.reads?.toLocaleString()}</b> {t("element reads against a limit of")}{" "}
              <b>{tr.read_limit?.toLocaleString()}</b>{tr.read_target ? <> ({tr.read_target})</> : null}.{" "}
              {t("A linear scan touches every element; this problem expects you to")} <b>{t("discard half of the remaining range")}</b> {t("with each look.")}
            </p>
          )}
          {tr.tle && !tr.too_many_reads && (
            <p className="rounded-md border border-warn/40 bg-warn/10 p-2">
              {t("Correct, but too slow:")} <b>{tr.ms} ms</b> {t("against a budget of")} <b>{tr.budget_ms} ms</b> {t("(the reference took {n} ms on this device).", { n: tr.ref_ms ?? 0 })}{" "}
              {t("The logic is probably right, but the")} <b>{t("time complexity")}</b> {t("is too high. Look for a nested loop or a repeated scan you could replace with a lookup.")}
            </p>
          )}
          {tr.tle && !tr.too_many_reads && tr.growth && <GrowthChart g={tr.growth} />}
          {tr.stdout && <Field label="stdout"><pre className="max-h-40 overflow-auto rounded-md border border-line bg-canvas px-2 py-1 font-mono text-xs">{tr.stdout}</pre></Field>}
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
