import { t } from "../lib/i18n";
import { SearchButton } from "../components/Shell";
import { StuckNudge } from "../components/StuckNudge";
import { InterviewTimer } from "../components/InterviewTimer";
import { useCallback, useEffect, useRef, useState } from "react";
import { getProblem, getPattern } from "../content";
import { python, type PyState } from "../py/client";
import { climbTo, loadCode, recordAttempt, saveCode, startFresh, updateProgress, useProgress } from "../lib/db";
import { href } from "../lib/router";
import { matchMistakes } from "../lib/mistakes";
import type { Problem, RunResult, SmallFailure } from "../types";
import { CodeEditor, type CodeEditorHandle } from "../components/CodeEditor";
import { Debrief } from "../components/Debrief";
import { OverflowBanner } from "../components/OverflowBanner";
import { Ladder, LESSON_RUNG, RungMeter, VIZ_RUNG } from "../components/Ladder";
import { Lesson } from "../components/Lesson";
import { Markdown } from "../components/Markdown";
import { Quiz } from "../components/Quiz";
import { Results } from "../components/Results";
import { Player } from "../components/viz/Player";
import { fmt } from "../components/viz/structures";
import { Button, Chip, DifficultyBadge, Kbd, LockIcon, Spinner, Tabs, cx } from "../components/ui";
import { NotFound } from "./PatternPage";

type LeftTab = "problem" | "hints" | "lesson" | "visualize";
type MobileTab = LeftTab | "code" | "results";

function useIsDesktop() {
  const q = "(min-width: 1024px)";
  const [d, setD] = useState(() => matchMedia(q).matches);
  useEffect(() => {
    const m = matchMedia(q);
    const on = () => setD(m.matches);
    m.addEventListener("change", on);
    return () => m.removeEventListener("change", on);
  }, []);
  return d;
}

function usePyState(): PyState {
  const [s, setS] = useState<PyState>(python.state);
  useEffect(() => python.subscribe(setS), []);
  return s;
}

export function ProblemPage({ id }: { id: string }) {
  const problem = getProblem(id);
  if (!problem) return <NotFound />;
  return <ProblemView key={id} problem={problem} />;
}

function ProblemView({ problem }: { problem: Problem }) {
  const progress = useProgress(problem.id);
  const desktop = useIsDesktop();
  const pyState = usePyState();
  const [left, setLeft] = useState<LeftTab>("problem");
  const [mobile, setMobile] = useState<MobileTab>("problem");
  const [code, setCode] = useState<string | null>(null);
  const [result, setResult] = useState<RunResult | null>(null);
  const [running, setRunning] = useState(false);
  const [testProgress, setTestProgress] = useState<string>();
  const [customOn, setCustomOn] = useState(false);
  const [custom, setCustom] = useState<Record<string, string>>(() =>
    Object.fromEntries(problem.spec.params.map((p) => [p.name, JSON.stringify(problem.examples[0]?.input[p.name] ?? null)])));
  const [notice, setNotice] = useState<string | null>(null);
  const [small, setSmall] = useState<SmallFailure | null | "searching">(null);
  const [fails, setFails] = useState<string[][]>([]);
  const [vim, setVim] = useState(() => localStorage.getItem("editor-vim") === "1");
  const toggleVim = () => { const v = !vim; setVim(v); localStorage.setItem("editor-vim", v ? "1" : "0"); };
  const [focus, setFocus] = useState(false);
  const [wide, setWide] = useState(false);
  useEffect(() => {
    if (!wide) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") setWide(false); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [wide]);
  const editor = useRef<CodeEditorHandle | null>(null);

  const everSolved = progress.firstSolvedAt !== undefined;
  const vizOpen = progress.rung >= VIZ_RUNG || everSolved;
  const lessonOpen = progress.rung >= LESSON_RUNG || everSolved;
  const blockPaste = progress.rung >= 6 && !everSolved;

  useEffect(() => { void python.warmUp().catch(() => undefined); }, []);
  useEffect(() => { loadCode(problem.id).then((c) => setCode(c ?? problem.starter)); }, [problem]);
  useEffect(() => {
    if (code === null) return;
    const t = setTimeout(() => saveCode(problem.id, code), 400);
    return () => clearTimeout(t);
  }, [code, problem.id]);
  useEffect(() => {
    if (!notice) return;
    const t = setTimeout(() => setNotice(null), 3500);
    return () => clearTimeout(t);
  }, [notice]);

  const errorLine = result?.status === "compile_error" ? result.error?.line ?? null
    : result?.tests.find((t) => t.error?.line)?.error?.line ?? null;

  const execute = useCallback(async (mode: "run" | "submit") => {
    if (running || code === null) return;
    let customInputs: Record<string, unknown>[] = [];
    if (customOn && mode === "run") {
      try { customInputs = [Object.fromEntries(problem.spec.params.map((p) => [p.name, JSON.parse(custom[p.name])]))]; }
      catch { setNotice(t("Custom input isn't valid JSON. Strings need double quotes.")); return; }
    }
    setRunning(true);
    setResult(null);
    setSmall(null);
    setTestProgress(undefined);
    if (!desktop) setMobile("results");
    try {
      const res = await python.run(problem, code, mode, customInputs);
      setResult(res);
      const failedCorrectness = res.tests.some((t) => !t.passed && !t.tle && !t.invalid_input && !t.id.startsWith("custom"));
      if ((res.status === "wrong_answer" || res.status === "runtime_error") && failedCorrectness) {
        setSmall("searching");
        python.shrink(problem, code).then(setSmall);
      }
      const failedTags = res.status === "accepted" ? undefined : res.failed_tags?.length ? res.failed_tags : undefined;
      if (failedTags && failedCorrectness) setFails((f) => [...f, failedTags]);
      const mistake = res.status === "accepted" ? undefined : matchMistakes(res, problem.mistakes)[0]?.mistake.id;
      await recordAttempt({ problemId: problem.id, at: Date.now(), mode, status: res.status, passed: res.passed ?? 0, total: res.total ?? 0, rung: progress.rung,
        ...(failedTags ? { failedTags } : {}), ...(mistake ? { mistake } : {}) }, mode === "submit" && res.status === "accepted");
    } catch (e) {
      setNotice(t("Couldn't run your code: {e}", { e: e instanceof Error ? e.message : String(e) }));
    } finally {
      setRunning(false);
    }
  }, [running, code, customOn, custom, desktop, problem, progress.rung]);

  const openTab = (t: LeftTab) => (desktop ? setLeft(t) : setMobile(t));
  // Ctrl+H / ⌘H: open the hints and climb one rung (SPEC §10.1).
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!(e.ctrlKey || e.metaKey) || e.shiftKey || e.altKey || e.key.toLowerCase() !== "h") return;
      e.preventDefault();
      if (desktop) setLeft("hints"); else setMobile("hints");
      if (progress.rung < 6) void climbTo(problem.id, progress.rung + 1);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [desktop, progress.rung, problem.id]);
  const loadScaffold = (s: string) => { setCode(s); if (!desktop) setMobile("code"); };
  const resetCode = () => { if (confirm(t("Replace your code with the empty starter?"))) setCode(problem.starter); };
  const retryFresh = async () => {
    if (!confirm(t("Start a fresh, unaided attempt? Your code is replaced with the starter and the help counter resets."))) return;
    await startFresh(problem.id);
    setCode(problem.starter);
    setResult(null);
    openTab("problem");
  };

  const tabs: { id: LeftTab; label: string; locked?: boolean }[] = [
    { id: "problem", label: t("Problem") },
    { id: "hints", label: progress.rung ? t("Hints · {n}", { n: progress.rung }) : t("Hints") },
    { id: "lesson", label: t("Lesson"), locked: !lessonOpen },
    { id: "visualize", label: t("Visualize"), locked: !vizOpen },
  ];

  const leftContent = (tab: LeftTab) => {
    switch (tab) {
      case "problem": return <ProblemTab problem={problem} guess={progress.patternGuess} everSolved={everSolved} onRetry={retryFresh} />;
      case "hints": return <Ladder problem={problem} rung={progress.rung} onLoadScaffold={loadScaffold} />;
      case "lesson": return lessonOpen ? <Lesson problem={problem} /> : <Locked what={t("The lesson")} rung={LESSON_RUNG} problem={problem} />;
      case "visualize": return !vizOpen ? <Locked what={t("The visualization")} rung={VIZ_RUNG} problem={problem} />
        : wide ? <p className="text-sm text-muted">{t("Showing in the wide view.")} <button className="underline" onClick={() => setWide(false)}>{t("Bring it back")}</button></p>
        : (
          <div className="flex flex-col gap-2">
            {desktop && <Button variant="ghost" className="self-end px-2 text-xs" onClick={() => setWide(true)}>{t("Wide view ⤢")}</Button>}
            <Player problem={problem} active={desktop ? left === "visualize" : mobile === "visualize"} />
          </div>
        );
    }
  };

  const accepted = result?.mode === "submit" && result.status === "accepted";
  const results = (
    <Results problem={problem} result={result} running={running} loadingPython={pyState !== "ready"} progress={testProgress}
      small={small} onUseInput={(input) => {
        setCustom(Object.fromEntries(problem.spec.params.map((p) => [p.name, JSON.stringify(input[p.name])])));
        setCustomOn(true);
        if (!desktop) setMobile("code");
        setNotice(t("Added as a custom input. Press Run to try it."));
      }}
      onJumpToLine={() => { if (!desktop) setMobile("code"); editor.current?.focus(); }}>
      <OverflowBanner problemId={problem.id} solved={accepted} onClimb={() => openTab("hints")} />
      <StuckNudge code={code} fails={fails} active={!accepted && !everSolved && progress.rung < 6}
        onDismiss={() => setFails([])}
        onNudge={() => { openTab("hints"); void climbTo(problem.id, progress.rung + 1); }} />
      {accepted && <Debrief problem={problem} progress={progress} onOpen={openTab} code={code ?? ""} />}
    </Results>
  );

  const editorBlock = code === null ? <div className="p-4"><Spinner /></div> : (
    <CodeEditor value={code} onChange={setCode} onRun={() => execute("run")} onSubmit={() => execute("submit")}
      errorLine={errorLine} handleRef={(h) => { editor.current = h; }} blockPaste={blockPaste} vim={vim}
      onPasteBlocked={() => setNotice(t("Paste is off for this rung: typing the solution yourself is what makes it stick."))} />
  );

  const toolbar = desktop ? (
    <div className="flex flex-wrap items-center gap-2 whitespace-nowrap border-b border-line px-3 py-2">
      <span className="font-mono text-xs text-muted">Python 3</span>
      <PyBadge state={pyState} />
      <Button variant="ghost" className={cx("ml-auto px-2 text-xs", vim && "text-accent")} onClick={toggleVim} aria-pressed={vim} title={t("Vim keybindings")}>Vim</Button>
      <Button variant="ghost" className="px-2 text-xs" onClick={resetCode}>{t("Reset")}</Button>
      <Button variant="ghost" className={cx("px-2 text-xs", customOn && "text-accent")} onClick={() => setCustomOn(!customOn)} aria-pressed={customOn}>{t("Custom input")}</Button>
      <Button onClick={() => execute("run")} disabled={running} title={t("Run visible tests (Ctrl/Cmd + Enter)")}>{t("Run")}</Button>
      <Button variant="ok" onClick={() => execute("submit")} disabled={running} title={t("Run all tests (Ctrl/Cmd + Shift + Enter)")}>{t("Submit")}</Button>
    </div>
  ) : (
    // Phones: only what you tap often stays in the row; Vim, Reset and custom input move into a small menu.
    <div className="flex items-center gap-2 whitespace-nowrap border-b border-line px-3 py-2">
      <PyBadge state={pyState} />
      {customOn && <span className="truncate text-[11px] text-accent">{t("Custom input")}</span>}
      <Button className="ml-auto" onClick={() => execute("run")} disabled={running}>{t("Run")}</Button>
      <Button variant="ok" onClick={() => execute("submit")} disabled={running}>{t("Submit")}</Button>
      <EditorMenu items={[
        { label: t("Custom input"), on: customOn, onClick: () => setCustomOn(!customOn) },
        { label: t("Vim keybindings"), on: vim, onClick: toggleVim },
        { label: t("Reset"), onClick: resetCode },
      ]} />
    </div>
  );

  const customBlock = customOn && (
    <div className="flex flex-col gap-1.5 border-t border-line bg-surface px-3 py-2">
      <span className="text-xs text-muted">{t("Custom input, added to")} <b>{t("Run")}</b>. {t("The expected output comes from the reference solution.")}</span>
      {problem.spec.params.map((p) => (
        <label key={p.name} className="flex items-center gap-2">
          <span className="w-16 shrink-0 font-mono text-xs text-muted">{p.name}</span>
          <input value={custom[p.name]} onChange={(e) => setCustom({ ...custom, [p.name]: e.target.value })} spellCheck={false} autoCapitalize="off"
            className="flex-1 rounded-md border border-line bg-canvas px-2 py-1 font-mono text-sm" />
        </label>
      ))}
    </div>
  );

  const header = (
    <header className="flex items-center gap-3 border-b border-line bg-canvas px-3 py-2">
      <a href={href.home()} className="rounded-md px-1.5 py-1 text-muted hover:bg-raised hover:text-ink" aria-label={t("Back to all patterns")}>←</a>
      <div className="flex min-w-0 flex-1 items-center gap-2">
        <h1 className="truncate font-semibold">{problem.title}</h1>
        <DifficultyBadge d={problem.difficulty} />
        {problem.lists.includes("blind75") && <span className="hidden sm:inline"><Chip>Blind 75</Chip></span>}
      </div>
      <InterviewTimer problemId={problem.id} />
      {!focus && <RungMeter rung={progress.rung} />}
      {desktop && <Button variant="ghost" className={cx("px-2 text-xs", focus && "text-accent")} onClick={() => { setFocus(!focus); setLeft("problem"); }} aria-pressed={focus}>{focus ? t("Exit focus") : t("Focus")}</Button>}
      {!focus && <SearchButton />}
      {!focus && <a href={problem.leetcode_url} target="_blank" rel="noreferrer" className="hidden text-xs text-muted underline-offset-2 hover:text-ink hover:underline sm:block">Original ↗</a>}
    </header>
  );

  const toast = notice && (
    <div role="status" className="fixed bottom-20 left-1/2 z-50 -translate-x-1/2 rounded-lg border border-line bg-raised px-4 py-2 text-sm shadow-xl lg:bottom-6">{notice}</div>
  );

  if (desktop) {
    return (
      <div className="flex h-full flex-col">
        {header}
        <SplitPane
          left={
            <div className="flex h-full min-h-0 flex-col">
              {!focus && <Tabs tabs={tabs} value={left} onChange={setLeft} className="border-b border-line px-2 py-1.5" />}
              <div className="min-h-0 flex-1 overflow-y-auto p-5 scrollbar-thin">{leftContent(focus ? "problem" : left)}</div>
            </div>
          }
          right={
            <div className="flex h-full min-h-0 flex-col">
              {toolbar}
              <div className="min-h-0 flex-1">{editorBlock}</div>
              {customBlock}
              <div className="h-[42%] min-h-[8rem] overflow-y-auto border-t border-line scrollbar-thin">{results}</div>
            </div>
          }
        />
        {wide && vizOpen && (
          <div className="anim-fade fixed inset-0 z-40 flex flex-col bg-canvas/95 p-4 backdrop-blur" role="dialog" aria-modal="true" aria-label={t("Wide visualization")}>
            <div className="mb-2 flex items-center gap-2">
              <h2 className="font-semibold">{problem.title}: visualization</h2>
              <Button variant="ghost" className="ml-auto px-2 text-xs" onClick={() => setWide(false)}>{t("Close (Esc)")}</Button>
            </div>
            <div className="min-h-0 flex-1 overflow-y-auto"><Player problem={problem} active /></div>
          </div>
        )}
        {toast}
      </div>
    );
  }

  const mobileTabs: { id: MobileTab; label: string; locked?: boolean }[] = [
    { id: "problem", label: t("Problem") },
    { id: "hints", label: t("Hints") },
    { id: "lesson", label: t("Lesson"), locked: !lessonOpen },
    { id: "visualize", label: t("Visualize"), locked: !vizOpen },
    { id: "code", label: t("Code") },
    { id: "results", label: t("Results") },
  ];

  return (
    <div className="flex h-full flex-col">
      {header}
      <div className="min-h-0 flex-1 overflow-y-auto">
        {mobile === "code" ? (
          <div className="flex h-full flex-col">
            {toolbar}
            <div className="min-h-0 flex-1">{editorBlock}</div>
            {customBlock}
            <SymbolBar onInsert={(t) => editor.current?.insert(t)} onUndo={() => editor.current?.undo()} />
          </div>
        ) : mobile === "results" ? results : (
          <div className="p-4">{leftContent(mobile)}</div>
        )}
      </div>
      <nav className="grid grid-cols-6 border-t border-line bg-surface pb-[env(safe-area-inset-bottom)]" aria-label={t("Problem sections")}>
        {mobileTabs.map((t) => (
          <button key={t.id} onClick={() => setMobile(t.id)} aria-current={mobile === t.id}
            className={cx("flex flex-col items-center gap-0.5 py-2 text-[11px]", mobile === t.id ? "text-accent" : "text-muted")}>
            <span className="flex items-center gap-0.5">{t.locked && <LockIcon className="h-2.5 w-2.5" />}{t.label}</span>
            {t.id === "results" && result && <span className={cx("h-1 w-1 rounded-full", result.status === "accepted" ? "bg-ok" : "bg-bad")} />}
          </button>
        ))}
      </nav>
      {toast}
    </div>
  );
}

function ProblemTab({ problem, guess, everSolved, onRetry }: { problem: Problem; guess?: string; everSolved: boolean; onRetry: () => void }) {
  const pattern = getPattern(problem.pattern);
  const revealed = !!guess || !problem.pattern_quiz;
  return (
    <div className="flex flex-col gap-5">
      {everSolved && (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-line bg-surface px-3 py-2 text-sm">
          <span className="text-muted">{t("You've solved this before. Practising? Start a clean, unaided attempt.")}</span>
          <Button onClick={onRetry}>{t("Retry from scratch")}</Button>
        </div>
      )}
      <Markdown text={problem.statement} />
      <div className="flex flex-col gap-3">
        {problem.examples.map((ex, i) => (
          <div key={i} className="rounded-lg border border-line bg-surface p-3 text-sm">
            <div className="mb-1 text-xs font-semibold text-muted">{t("Example {n}", { n: i + 1 })}</div>
            <div className="font-mono text-[13px]">
              <div><span className="text-faint">{t("Input:")} </span>{Object.entries(ex.input).map(([k, v]) => `${k} = ${fmt(v)}`).join(", ")}</div>
              <div><span className="text-faint">{t("Output:")} </span>{fmt(ex.output)}</div>
            </div>
            {ex.explanation && <div className="mt-1 text-muted"><Markdown text={ex.explanation} className="text-sm" /></div>}
          </div>
        ))}
      </div>
      <div>
        <div className="mb-1 text-xs font-semibold uppercase tracking-wider text-muted">{t("Constraints")}</div>
        <ul className="flex flex-col gap-0.5 font-mono text-[13px] text-muted">{problem.constraints.map((c) => <li key={c}>• {c}</li>)}</ul>
      </div>

      {problem.pattern_quiz && (
        <Quiz question={t("Before coding: which pattern fits?")} options={problem.pattern_quiz}
          initial={guess ? problem.pattern_quiz.findIndex((o) => o.pattern === guess) : undefined}
          onAnswer={(i, correct) => { if (correct) updateProgress(problem.id, () => ({ patternGuess: problem.pattern_quiz![i].pattern })); }} />
      )}
      {revealed && pattern && (
        <p className="text-sm text-muted">{t("Pattern:")} <a href={href.pattern(pattern.id)} className="text-accent underline underline-offset-2">{pattern.title}</a>{problem.subpattern ? ` · ${problem.subpattern}` : ""}</p>
      )}
      {revealed && problem.approach_quiz && problem.approach_quiz.length > 0 && (
        <details className="rounded-lg border border-line p-3">
          <summary className="cursor-pointer text-sm font-semibold">{t("Plan your approach (optional)")}</summary>
          <div className="mt-3 flex flex-col gap-3">
            {problem.approach_quiz.map((q) => <Quiz key={q.question} question={q.question} options={q.options} />)}
          </div>
        </details>
      )}
      <p className="text-xs text-faint"><Kbd>Ctrl</Kbd>/<Kbd>⌘</Kbd> + <Kbd>Enter</Kbd> {t("run · add")} <Kbd>Shift</Kbd> {t("to submit")}</p>
    </div>
  );
}

function Locked({ what, rung, problem }: { what: string; rung: number; problem: Problem }) {
  return (
    <div className="flex flex-col items-start gap-3 rounded-xl border border-line bg-surface p-6">
      <LockIcon className="h-5 w-5 text-muted" />
      <h2 className="font-semibold">{t("{what} unlocks at rung {rung}, or when you solve the problem", { what, rung })}</h2>
      <p className="text-sm text-muted">{t("Struggling first is how it sticks. Try the earlier hints, or unlock now. It counts as help, and the problem will come back for an unaided retry.")}</p>
      <div className="flex flex-wrap gap-2">
        <Button onClick={() => climbTo(problem.id, rung)}>{t("Unlock (rung {n})", { n: rung })}</Button>
        <Button variant="ghost" onClick={() => climbTo(problem.id, 6)}>{t("Study mode: open everything")}</Button>
      </div>
    </div>
  );
}

function PyBadge({ state }: { state: PyState }) {
  if (state === "ready") return <span className="flex items-center gap-1 text-[11px] text-faint"><span className="h-1.5 w-1.5 rounded-full bg-ok" />{t("ready")}</span>;
  if (state === "error") return <span className="text-[11px] text-bad">{t("Python failed to load")}</span>;
  return <span className="flex items-center gap-1 text-[11px] text-faint"><Spinner className="h-3 w-3" />{t("loading Python")}</span>;
}

function EditorMenu({ items }: { items: { label: string; on?: boolean; onClick: () => void }[] }) {
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const close = (e: Event) => { if (!box.current?.contains(e.target as Node)) setOpen(false); };
    const esc = (e: KeyboardEvent) => { if (e.key === "Escape") setOpen(false); };
    document.addEventListener("pointerdown", close);
    document.addEventListener("keydown", esc);
    return () => { document.removeEventListener("pointerdown", close); document.removeEventListener("keydown", esc); };
  }, [open]);
  return (
    <div ref={box} className="relative">
      <Button variant="ghost" className="px-2" onClick={() => setOpen(!open)} aria-expanded={open} aria-haspopup="menu" aria-label={t("More editor options")}>⋯</Button>
      {open && (
        <div role="menu" className="anim-pop absolute right-0 top-full z-30 mt-1 flex min-w-[12rem] flex-col rounded-lg border border-line bg-raised p-1 shadow-xl">
          {items.map((it) => (
            <button key={it.label} role={it.on === undefined ? "menuitem" : "menuitemcheckbox"} aria-checked={it.on}
              className={cx("flex items-center justify-between gap-3 rounded-md px-3 py-2 text-left text-sm transition-colors duration-100 hover:bg-surface", it.on && "text-accent")}
              onClick={() => { setOpen(false); it.onClick(); }}>
              {it.label}{it.on && <span aria-hidden>✓</span>}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

// Two rows that always fit the screen width, so no key hides past the right edge.
const SYMBOLS = ["(", ")", "[", "]", "{", "}", ":", "=", ",", "<", ">", "\"", "'", "_", "+", "-"];
function SymbolBar({ onInsert, onUndo }: { onInsert: (t: string) => void; onUndo: () => void }) {
  const key = "rounded-md bg-raised py-1.5 text-center text-sm active:bg-line";
  return (
    <div className="grid grid-cols-9 gap-1 border-t border-line bg-surface px-2 py-1.5" aria-label={t("Symbol keys")}>
      <button className={cx(key, "font-mono")} onMouseDown={(e) => e.preventDefault()} onClick={() => onInsert("\t")}>tab</button>
      {SYMBOLS.map((s) => (
        <button key={s} className={cx(key, "font-mono")} onMouseDown={(e) => e.preventDefault()} onClick={() => onInsert(s)}>{s}</button>
      ))}
      <button className={key} onMouseDown={(e) => e.preventDefault()} onClick={onUndo} aria-label={t("Undo")}>↶</button>
    </div>
  );
}

function SplitPane({ left, right }: { left: React.ReactNode; right: React.ReactNode }) {
  const [pct, setPct] = useState(() => Number(localStorage.getItem("split")) || 46);
  const box = useRef<HTMLDivElement>(null);
  const drag = (e: React.PointerEvent) => {
    const el = box.current;
    if (!el) return;
    (e.target as HTMLElement).setPointerCapture(e.pointerId);
    const move = (ev: PointerEvent) => {
      const r = el.getBoundingClientRect();
      const v = Math.min(70, Math.max(28, ((ev.clientX - r.left) / r.width) * 100));
      setPct(v);
      localStorage.setItem("split", String(Math.round(v)));
    };
    const up = () => { window.removeEventListener("pointermove", move); window.removeEventListener("pointerup", up); };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", up);
  };
  return (
    <div ref={box} className="flex min-h-0 flex-1">
      <div style={{ width: `${pct}%` }} className="min-w-0">{left}</div>
      <div role="separator" aria-orientation="vertical" aria-label={t("Resize panes")} aria-valuenow={Math.round(pct)} aria-valuemin={28} aria-valuemax={70} tabIndex={0} onPointerDown={drag}
        onKeyDown={(e) => { if (e.key === "ArrowLeft") setPct((p) => Math.max(28, p - 2)); if (e.key === "ArrowRight") setPct((p) => Math.min(70, p + 2)); }}
        className="w-1.5 shrink-0 cursor-col-resize bg-line/60 transition-colors hover:bg-accent/60" />
      <div className="min-w-0 flex-1">{right}</div>
    </div>
  );
}
