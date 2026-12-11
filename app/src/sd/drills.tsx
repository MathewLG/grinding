// Auto-graded system design drills (SPEC §12.5), used by the review queue and the practice page.
import { t, plural } from "../lib/i18n";
import { useMemo, useState } from "react";
import { GradeNote, shuffle } from "../components/review/formats";
import { InlineMarkdown, Markdown } from "../components/Markdown";
import { Button, cx } from "../components/ui";
import { GRADES, type Grade } from "../lib/srs";
import { evaluate, formatValue } from "./expr";
import { estimateGrade, offBy, parseAmount } from "./grading";
import type { SdFormat, SdKind } from "./session";
import type { Case, QuizQ, SdContent } from "./types";

type Done = (grade: Grade) => void;
export interface DrillProps { sd: SdContent; kind: SdKind; id: string; seed: number; onDone: Done }

export function Drill({ format, ...p }: DrillProps & { format: SdFormat }) {
  switch (format) {
    case "decision": return <DecisionDrill {...p} />;
    case "flashcard": return <FlashcardDrill {...p} />;
    case "estimate": return <EstimateDrill {...p} />;
    case "order-flow": return <OrderFlowDrill {...p} />;
    case "what-if": return <WhatIfDrill {...p} />;
    case "match": return <MatchDrill {...p} />;
    case "bottleneck": return <BottleneckDrill {...p} />;
  }
}

const quizOf = (sd: SdContent, kind: SdKind, id: string): QuizQ[] => (kind === "concept" ? sd.concepts[id]?.quiz : sd.cases[id]?.quiz) ?? [];

/** A scenario question with an explanation for every option; right first time is Good, otherwise Again. */
export function DecisionDrill({ sd, kind, id, seed, onDone }: DrillProps) {
  const quiz = quizOf(sd, kind, id);
  const q = quiz[seed % quiz.length];
  const opts = useMemo(() => shuffle(q.options, seed), [q, seed]);
  const [picked, setPicked] = useState<number | null>(null);
  const ok = picked !== null && !!opts[picked].correct;
  return (
    <div className="flex flex-col gap-3">
      <p className="font-semibold"><InlineMarkdown text={q.question} /></p>
      <div className="flex flex-col gap-2">
        {opts.map((o, i) => (
          <div key={i}>
            <button disabled={picked !== null} onClick={() => setPicked(i)} aria-pressed={picked === i}
              className={cx("w-full rounded-md border px-3 py-2 text-left text-sm",
                picked !== null && o.correct ? "border-ok bg-ok/10" : picked === i ? "border-bad bg-bad/10" : "border-line hover:border-line-strong")}>
              {o.text}
            </button>
            {picked !== null && (picked === i || o.correct) && <p className="mt-1 px-1 text-sm text-muted"><InlineMarkdown text={o.why} /></p>}
          </div>
        ))}
      </div>
      {picked !== null && <GradeNote grade={ok ? 3 : 1} onSave={() => onDone(ok ? 3 : 1)}>{ok ? t("Right.") : t("Not this time.")}</GradeNote>}
    </div>
  );
}

/** An interview question: answer in your head, reveal the model answer, rate yourself. */
export function FlashcardDrill({ sd, kind, id, seed, onDone }: DrillProps) {
  const c = kind === "concept" ? sd.concepts[id] : undefined;
  const cards = c ? [...c.questions, { q: t("In one sentence: what is {name} and why does it exist?", { name: c.title.toLowerCase() }), a: `${c.summary}\n\n${c.why}` }] : sd.cases[id].follow_ups;
  const card = cards[seed % cards.length];
  const [shown, setShown] = useState(false);
  return (
    <div className="flex flex-col gap-3">
      <p className="font-semibold"><InlineMarkdown text={card.q} /></p>
      {!shown ? <Button variant="primary" className="self-start" onClick={() => setShown(true)}>{t("Show the answer")}</Button> : (
        <>
          <div className="rounded-lg border border-line bg-surface p-3 text-sm"><Markdown text={card.a} /></div>
          <div className="flex flex-wrap gap-2" role="group" aria-label={t("How well did you know it?")}>
            {GRADES.map((g) => <Button key={g.grade} onClick={() => onDone(g.grade)} title={g.hint}>{g.label}</Button>)}
          </div>
        </>
      )}
    </div>
  );
}

/** Estimate one of a case study's outputs from its inputs; within 2× counts, within 10× is the right order of magnitude. */
export function EstimateDrill({ sd, id, seed, onDone }: DrillProps) {
  const c: Case = sd.cases[id];
  const outs = c.estimation.outputs.filter((o) => o.id !== "code_length");
  const target = outs[seed % outs.length];
  const [text, setText] = useState("");
  const [result, setResult] = useState<{ factor: number; guess: number } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const chain = useMemo(() => {
    const env: Record<string, number> = Object.fromEntries(Object.entries(c.estimation.inputs).map(([k, v]) => [k, v.value]));
    const steps: { label: string; formula: string; value: string }[] = [];
    for (const o of c.estimation.outputs) {
      env[o.id] = evaluate(o.formula, env);
      steps.push({ label: o.label, formula: `${o.id} = ${o.formula}`, value: formatValue(env[o.id], o.unit) });
      if (o.id === target.id) break;
    }
    return { steps, truth: env[target.id] };
  }, [c, target]);
  const check = () => {
    const g = parseAmount(text, target.unit);
    if (g === null) { setError(target.unit.startsWith("bytes") ? t('Try a number like "90 TB" or "9e13".') : t('Try a number like "120K" or "1.2e5".')); return; }
    setError(null);
    setResult({ guess: g, factor: offBy(g, chain.truth) });
  };
  const grade = result ? estimateGrade(result.factor) : 1;
  return (
    <div className="flex flex-col gap-3">
      <p className="text-sm text-muted">{c.title}: {t("estimate on a whiteboard, with round numbers.")}</p>
      <ul className="grid gap-1 rounded-lg border border-line bg-surface p-3 text-sm sm:grid-cols-2">
        {Object.entries(c.estimation.inputs).map(([k, v]) => <li key={k}><span className="text-muted">{v.label}:</span> <b className="font-mono">{v.value.toLocaleString()}</b></li>)}
      </ul>
      <label className="flex flex-col gap-1 text-sm font-semibold">
        {target.label}?
        <span className="flex gap-2">
          <input value={text} onChange={(e) => setText(e.target.value)} disabled={!!result} onKeyDown={(e) => { if (e.key === "Enter") check(); }}
            placeholder={target.unit.startsWith("bytes") ? t("e.g. 90 TB") : t("e.g. 120K")} aria-label={target.label}
            className="w-48 rounded-md border border-line bg-canvas px-2 py-1.5 font-mono font-normal" />
          {!result && <Button variant="primary" onClick={check}>{t("Check")}</Button>}
        </span>
      </label>
      {error && <p className="text-sm text-bad">{error}</p>}
      {result && (
        <>
          <p className={cx("text-sm", result.factor <= 2 ? "text-ok" : result.factor <= 10 ? "text-warn" : "text-bad")}>
            {t("The worked answer is")} <b className="font-mono">{formatValue(chain.truth, target.unit)}</b>; {result.factor < 1.005 ? t("yours was spot on") : t("yours was off by {x}×", { x: result.factor.toFixed(1) })}.{" "}
            {result.factor <= 2 ? t("That's a good whiteboard estimate.") : result.factor <= 10 ? t("Right order of magnitude, but check a step.") : t("More than 10× off: look at the chain below.")}
          </p>
          <ol className="flex flex-col gap-1 rounded-lg border border-line bg-surface p-3 text-sm">
            {chain.steps.map((s) => <li key={s.formula} className="flex flex-wrap justify-between gap-2"><span>{s.label}: <code className="text-xs text-muted">{s.formula}</code></span><b className="font-mono text-ptr">{s.value}</b></li>)}
          </ol>
          <GradeNote grade={grade} onSave={() => onDone(grade)} />
        </>
      )}
    </div>
  );
}

/** Order the hops of a request (the system design Parsons puzzle). */
export function OrderFlowDrill({ sd, id, seed, onDone }: DrillProps) {
  const c: Case = sd.cases[id];
  const flows = c.flows.filter((f) => f.steps.length >= 3);
  const flow = flows[seed % flows.length];
  const label = (x: string) => { const k = c.components.find((k) => k.id === x)!; return k.label ?? sd.components[k.type].label; };
  const [order, setOrder] = useState<number[]>(() => {
    const idx = flow.steps.map((_, i) => i);
    const s = shuffle(idx, seed + 7);
    return s.every((v, i) => v === i) ? [...idx].reverse() : s;
  });
  const [result, setResult] = useState<boolean[] | null>(null);
  const [checks, setChecks] = useState(0);
  const key = (i: number) => `${flow.steps[i].from}>${flow.steps[i].to}`;
  const solved = result?.every(Boolean) ?? false;
  const move = (i: number, d: number) => {
    const j = i + d;
    if (j < 0 || j >= order.length) return;
    const o = [...order]; [o[i], o[j]] = [o[j], o[i]]; setOrder(o); setResult(null);
  };
  // Identical hops (e.g. two app → cache steps) are interchangeable, so compare hops, not step numbers.
  const check = () => { setChecks(checks + 1); setResult(order.map((v, i) => key(v) === key(i))); };
  const grade: Grade = checks <= 1 ? 3 : checks <= 3 ? 2 : 1;
  return (
    <div className="flex flex-col gap-3">
      <p className="text-sm text-muted">{c.title} · <b className="text-ink">{flow.title}</b>: {t("put the hops in the order the request takes them.")}</p>
      <ol className="flex flex-col gap-1">
        {order.map((v, i) => (
          <li key={v} className={cx("flex items-center gap-2 rounded-md border bg-canvas pr-3", result ? (result[i] ? "border-ok/60" : "border-bad/60") : "border-line")}>
            <div className="flex flex-col">
              <button aria-label={t("Move hop {n} up", { n: i + 1 })} onClick={() => move(i, -1)} disabled={i === 0 || solved} className="px-2 text-xs text-muted hover:text-ink disabled:opacity-30">▲</button>
              <button aria-label={t("Move hop {n} down", { n: i + 1 })} onClick={() => move(i, 1)} disabled={i === order.length - 1 || solved} className="px-2 text-xs text-muted hover:text-ink disabled:opacity-30">▼</button>
            </div>
            <span className="text-sm">{label(flow.steps[v].from)} → {label(flow.steps[v].to)}{flow.steps[v].async && <span className="ml-2 text-xs text-accent">{t("async")}</span>}</span>
            {solved && <span className="ml-auto text-xs text-muted">{flow.steps[v].say}</span>}
          </li>
        ))}
      </ol>
      {!solved && <Button variant="primary" className="self-start" onClick={check}>{t("Check")}</Button>}
      {result && !solved && <p className="text-sm text-bad">{result.filter((r) => !r).length} hop(s) are out of place (red).</p>}
      {solved && <GradeNote grade={grade} onSave={() => onDone(grade)}>{plural("Solved after {n} check.", "Solved after {n} checks.", checks)}</GradeNote>}
    </div>
  );
}

const firstSentences = (text: string, n = 2) => (text.match(/[^.!?]+[.!?]+(\s|$)/g) ?? [text]).slice(0, n).join("").trim();

/** A component fails: pick what happens. The wrong options are what happens when other parts fail. */
export function WhatIfDrill({ sd, id, seed, onDone }: DrillProps) {
  const c: Case = sd.cases[id];
  const f = c.failures[seed % c.failures.length];
  const opts = useMemo(() => {
    const others = [...c.failures.filter((x) => x !== f), ...sd.case_order.filter((k) => k !== id).flatMap((k) => sd.cases[k].failures)];
    const wrong = shuffle(others, seed + 3).slice(0, 2).map((x) => ({ text: firstSentences(x.say), correct: false }));
    return shuffle([{ text: firstSentences(f.say), correct: true }, ...wrong], seed);
  }, [c, f, sd, id, seed]);
  const [picked, setPicked] = useState<number | null>(null);
  const ok = picked !== null && opts[picked].correct;
  return (
    <div className="flex flex-col gap-3">
      <p className="text-sm text-muted">{c.title}</p>
      <p className="font-semibold">{t("What happens if…")} {f.title.charAt(0).toLowerCase() + f.title.slice(1)}?</p>
      <div className="flex flex-col gap-2">
        {opts.map((o, i) => (
          <button key={i} disabled={picked !== null} onClick={() => setPicked(i)} aria-pressed={picked === i}
            className={cx("w-full rounded-md border px-3 py-2 text-left text-sm",
              picked !== null && o.correct ? "border-ok bg-ok/10" : picked === i ? "border-bad bg-bad/10" : "border-line hover:border-line-strong")}>
            {o.text}
          </button>
        ))}
      </div>
      {picked !== null && (
        <>
          <div className="rounded-lg border border-line bg-surface p-3 text-sm"><Markdown text={f.say} /></div>
          <GradeNote grade={ok ? 3 : 1} onSave={() => onDone(ok ? 3 : 1)}>{ok ? t("Right.") : t("Not this one.")}</GradeNote>
        </>
      )}
    </div>
  );
}

/** Match problems to techniques: four concept summaries, each to be paired with its concept. */
export function MatchDrill({ sd, id, seed, onDone }: DrillProps) {
  const set = useMemo(() => {
    const others = shuffle(sd.concept_order.filter((k) => k !== id), seed).slice(0, 3);
    return shuffle([id, ...others], seed + 1);
  }, [sd, id, seed]);
  const names = useMemo(() => shuffle(set, seed + 2), [set, seed]);
  const [pick, setPick] = useState<Record<string, string>>({});
  const [checked, setChecked] = useState(0);
  const [result, setResult] = useState<Record<string, boolean> | null>(null);
  const solved = result !== null && set.every((k) => result[k]);
  const check = () => { setChecked(checked + 1); setResult(Object.fromEntries(set.map((k) => [k, pick[k] === k]))); };
  const grade: Grade = checked <= 1 ? 3 : checked === 2 ? 2 : 1;
  return (
    <div className="flex flex-col gap-3">
      <p className="text-sm text-muted">{t("Match each description to the concept it describes.")}</p>
      <ul className="flex flex-col gap-2">
        {set.map((k, i) => (
          <li key={k} className={cx("flex flex-col gap-1.5 rounded-md border p-3 sm:flex-row sm:items-center sm:justify-between", result ? (result[k] ? "border-ok/60" : "border-bad/60") : "border-line")}>
            <span className="text-sm"><InlineMarkdown text={sd.concepts[k].summary} /></span>
            <select value={pick[k] ?? ""} disabled={solved} aria-label={t("Concept for description {n}", { n: i + 1 })} onChange={(e) => { setPick({ ...pick, [k]: e.target.value }); setResult(null); }}
              className="shrink-0 rounded-md border border-line bg-canvas px-2 py-1 text-sm">
              <option value="">{t("Choose…")}</option>
              {names.map((n) => <option key={n} value={n}>{sd.concepts[n].title}</option>)}
            </select>
          </li>
        ))}
      </ul>
      {!solved && <Button variant="primary" className="self-start" disabled={set.some((k) => !pick[k])} onClick={check}>{t("Check")}</Button>}
      {result && !solved && <p className="text-sm text-bad">{set.filter((k) => !result[k]).length} wrong (red). Change them and check again.</p>}
      {solved && <GradeNote grade={grade} onSave={() => onDone(grade)}>{plural("All matched after {n} check.", "All matched after {n} checks.", checked)}</GradeNote>}
    </div>
  );
}

/** Spot the bottleneck: a traffic scenario and each component's capacity; work out the demand on each and pick the
 * one that saturates first. The reveal shows demand ÷ capacity for every component. */
export function BottleneckDrill({ sd, id, onDone }: DrillProps) {
  const c: Case = sd.cases[id];
  const b = c.bottleneck!;
  const rows = useMemo(() => Object.entries(b.load).map(([k, [demand, cap]]) => {
    const comp = c.components.find((x) => x.id === k)!;
    return { id: k, name: comp.label ?? sd.components[comp.type]?.label ?? k, demand, cap, ratio: demand / cap };
  }), [b, c, sd]);
  const answer = rows.reduce((a, r) => (r.ratio > a.ratio ? r : a), rows[0]).id;
  const [picked, setPicked] = useState<string | null>(null);
  const ok = picked === answer;
  const n = (x: number) => x.toLocaleString("en-US");
  return (
    <div className="flex flex-col gap-3">
      <p className="text-sm text-muted">{c.title}</p>
      <p className="font-semibold">{t("Which component saturates first?")}</p>
      <div className="rounded-lg border border-line bg-surface p-3 text-sm"><Markdown text={b.scenario} /></div>
      <ul className="flex flex-col gap-2" aria-label={t("Components and their capacity")}>
        {rows.map((r) => (
          <li key={r.id}>
            <button disabled={picked !== null} onClick={() => setPicked(r.id)} aria-pressed={picked === r.id}
              className={cx("flex w-full flex-wrap items-center justify-between gap-2 rounded-md border px-3 py-2 text-left text-sm",
                picked !== null && r.id === answer ? "border-ok bg-ok/10" : picked === r.id ? "border-bad bg-bad/10" : "border-line hover:border-line-strong")}>
              <span>{r.name}</span>
              <span className="font-mono text-xs text-muted">
                {picked !== null ? <>{n(r.demand)} / {n(r.cap)} {b.unit} = <b className={r.ratio >= 1 ? "text-bad" : "text-ok"}>{Math.round(r.ratio * 100)}%</b></> : <>{t("capacity")} {n(r.cap)} {b.unit}</>}
              </span>
            </button>
          </li>
        ))}
      </ul>
      {picked !== null && (
        <>
          <div className="flex flex-col gap-2 rounded-lg border border-line bg-surface p-3 text-sm">
            <Markdown text={b.why} />
            <p><b>{t("Fix:")}</b> <InlineMarkdown text={b.fix} /></p>
          </div>
          <GradeNote grade={ok ? 3 : 1} onSave={() => onDone(ok ? 3 : 1)}>{ok ? t("Right: that one runs out first.") : t("Not this one.")}</GradeNote>
        </>
      )}
    </div>
  );
}
