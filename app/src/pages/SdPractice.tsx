// Desktop practice for system design (SPEC §12.5): the timed design worksheet with a diagram builder, and the mock
// interview script. Both end in a comparison with the reference design and a rubric self-grade that feeds FSRS.
import { t } from "../lib/i18n";
import { useEffect, useMemo, useRef, useState } from "react";
import { InlineMarkdown, Markdown } from "../components/Markdown";
import { TopBar } from "../components/Shell";
import { Button, Chip, SectionTitle, Spinner, cx } from "../components/ui";
import { loadCode, recordReview, saveCode } from "../lib/db";
import { href } from "../lib/router";
import { GRADES, type Grade } from "../lib/srs";
import { Builder, compareSketch, emptySketch, type Sketch } from "../sd/Builder";
import { Diagram } from "../sd/Diagram";
import { useSd } from "../sd/data";
import { formatValue } from "../sd/expr";
import { sdId } from "../sd/session";
import type { Case, SdContent } from "../sd/types";

function Shell({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-6">{children}</main>
    </div>
  );
}

function useCase(id: string): { sd: SdContent; c: Case } | null | undefined {
  const sd = useSd();
  if (!sd) return undefined;
  const c = sd.cases[id];
  return c ? { sd, c } : null;
}

function Gate({ id, render }: { id: string; render: (sd: SdContent, c: Case) => React.ReactNode }) {
  const x = useCase(id);
  if (x === undefined) return <Shell><p className="flex items-center gap-2 text-sm text-muted"><Spinner /> {t("Loading system design…")}</p></Shell>;
  if (x === null) return <Shell><p>{t("No case study called “{id}”.", { id })} <a className="underline" href={href.design()}>{t("Back")}</a></p></Shell>;
  return <>{render(x.sd, x.c)}</>;
}

/** Components left on the diagram after every stage. */
export function finalComponents(c: Case) {
  const shown = new Set<string>();
  for (const s of c.stages) { for (const x of s.add ?? []) shown.add(x); for (const x of s.remove ?? []) shown.delete(x); }
  return c.components.filter((x) => shown.has(x.id));
}

function useClock(minutes: number) {
  const [start, setStart] = useState<number | null>(null);
  const [now, setNow] = useState(Date.now());
  useEffect(() => { if (start === null) return; const t = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(t); }, [start]);
  const elapsed = start === null ? 0 : Math.max(0, now - start);
  const left = minutes * 60000 - elapsed;
  const mmss = (ms: number) => { const s = Math.max(0, Math.round(Math.abs(ms) / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
  return { started: start !== null, begin: () => setStart(Date.now()), elapsedMin: elapsed / 60000, label: left >= 0 ? t("{t} left", { t: mmss(left) }) : t("{t} over", { t: mmss(left) }), over: left < 0 };
}

function RubricGrade({ c, format, intro }: { c: Case; format: string; intro: string }) {
  const [ticked, setTicked] = useState<Set<number>>(new Set());
  const [saved, setSaved] = useState<Grade | null>(null);
  const share = ticked.size / Math.max(1, c.rubric.length);
  const suggested: Grade = share >= 0.999 ? 4 : share >= 0.7 ? 3 : share >= 0.4 ? 2 : 1;
  return (
    <section className="rounded-xl border border-accent/40 bg-accent/5 p-4" aria-label={t("Rubric")}>
      <h2 className="font-semibold">{t("Rubric")}</h2>
      <p className="mt-1 text-sm text-muted">{intro}</p>
      <ul className="mt-2 flex flex-col gap-1.5">
        {c.rubric.map((r, i) => (
          <li key={r}><label className="flex cursor-pointer gap-2 text-sm">
            <input type="checkbox" checked={ticked.has(i)} onChange={() => { const n = new Set(ticked); if (n.has(i)) n.delete(i); else n.add(i); setTicked(n); }} className="mt-0.5 accent-sky-400" />
            <span>{r}</span>
          </label></li>
        ))}
      </ul>
      {saved ? <p className="mt-3 text-sm text-ok">{t("Saved as {g}. This case study is in your review queue.", { g: GRADES[saved - 1].label })}</p> : (
        <div className="mt-3 flex flex-wrap items-center gap-2" role="group" aria-label={t("Grade this attempt")}>
          <span className="text-sm text-muted">{t("{n} of {m}; suggested", { n: ticked.size, m: c.rubric.length })} <b className="text-ink">{GRADES[suggested - 1].label}</b>:</span>
          {GRADES.map((g) => (
            <Button key={g.grade} variant={g.grade === suggested ? "primary" : "secondary"} title={g.hint}
              onClick={async () => { await recordReview(sdId("case", c.id), format, g.grade, true, { passed: ticked.size, total: c.rubric.length }); setSaved(g.grade); }}>{g.label}</Button>
          ))}
        </div>
      )}
    </section>
  );
}

// ---------- Design worksheet ----------

const SECTIONS = [
  { key: "requirements", title: t("1. Requirements"), hint: t("Functional, non-functional, and what's out of scope.") },
  { key: "estimates", title: t("2. Estimates"), hint: t("QPS (average and peak), storage, bandwidth, cache size, servers.") },
  { key: "api", title: t("3. API"), hint: t("Endpoints with methods, inputs and outputs.") },
  { key: "data", title: t("4. Data model"), hint: t("Entities, keys, access patterns, and which store.") },
  { key: "design", title: t("5. High-level design"), hint: t("Sketch it below, and say how the main requests flow.") },
  { key: "deep", title: t("6. Deep dive"), hint: t("The hardest part: alternatives, trade-offs, what fails and what happens then.") },
] as const;
type SectionKey = (typeof SECTIONS)[number]["key"];
interface Sheet { text: Partial<Record<SectionKey, string>>; sketch: Sketch }

function useSaved<T>(key: string, empty: () => T): [T, (v: T) => void, boolean] {
  const [v, setV] = useState<T>(empty);
  const [loaded, setLoaded] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  useEffect(() => { loadCode(key).then((s) => { if (s) { try { setV(JSON.parse(s)); } catch { /* keep empty */ } } setLoaded(true); }); }, [key]);
  const set = (x: T) => { setV(x); clearTimeout(timer.current); timer.current = setTimeout(() => saveCode(key, JSON.stringify(x)), 400); };
  return [v, set, loaded];
}

export function SdWorksheetPage({ id }: { id: string }) {
  return <Gate id={id} render={(sd, c) => <Worksheet sd={sd} c={c} />} />;
}

function Worksheet({ sd, c }: { sd: SdContent; c: Case }) {
  const [sheet, setSheet] = useSaved<Sheet>(`sd-worksheet:${c.id}`, () => ({ text: {}, sketch: emptySketch() }));
  const clock = useClock(40);
  const [compare, setCompare] = useState(false);
  const setText = (k: SectionKey, v: string) => setSheet({ ...sheet, text: { ...sheet.text, [k]: v } });
  const final = useMemo(() => finalComponents(c), [c]);
  const cmp = compareSketch(sheet.sketch, final);
  const label = (key: string) => sd.components[key]?.label ?? key;

  return (
    <Shell>
      <a href={href.caseStudy(c.id)} className="text-sm text-muted hover:text-ink">← {c.title}</a>
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">{t("Design worksheet: {title}", { title: c.title })}</h1>
          <p className="mt-1 text-muted">{c.summary}</p>
        </div>
        <div className="flex items-center gap-2">
          {clock.started ? <span className={cx("font-mono text-sm", clock.over ? "text-warn" : "text-muted")} role="timer">{clock.label}</span>
            : <Button variant="primary" onClick={clock.begin}>{t("Start the 40-minute timer")}</Button>}
          {!compare && <Button onClick={() => setCompare(true)}>{t("Compare with the reference")}</Button>}
        </div>
      </header>
      <p className="text-sm text-muted">{t("Work through the framework on your own first. Your answers are saved on this device as you type.")}</p>

      {SECTIONS.map((s) => (
        <section key={s.key} className={cx("grid grid-cols-1 gap-4", compare && "lg:grid-cols-2")}>
          <div className="flex flex-col gap-2">
            <SectionTitle hint={s.hint}>{s.title}</SectionTitle>
            <textarea value={sheet.text[s.key] ?? ""} onChange={(e) => setText(s.key, e.target.value)} aria-label={s.title} rows={s.key === "design" ? 4 : 6}
              className="w-full rounded-md border border-line bg-canvas p-2 font-mono text-sm" />
            {s.key === "design" && <Builder sketch={sheet.sketch} onChange={(sk) => setSheet({ ...sheet, sketch: sk })} catalog={sd.components} />}
          </div>
          {compare && (
            <div className="flex flex-col gap-2 rounded-lg border border-line bg-surface p-3 text-sm" aria-label={t("Reference: {title}", { title: s.title })} role="region">
              <h3 className="font-semibold text-accent">{t("Reference")}</h3>
              <Reference c={c} sd={sd} k={s.key} />
              {s.key === "design" && (
                <div className="flex flex-col gap-1 text-xs">
                  {cmp.both.length > 0 && <p><span className="text-ok">{t("In both:")}</span> {cmp.both.map(label).join(", ")}</p>}
                  {cmp.missing.length > 0 && <p><span className="text-warn">{t("Only in the reference:")}</span> {cmp.missing.map(label).join(", ")}</p>}
                  {cmp.extra.length > 0 && <p><span className="text-muted">{t("Only in yours:")}</span> {cmp.extra.map(label).join(", ")}</p>}
                </div>
              )}
            </div>
          )}
        </section>
      ))}
      {compare && <RubricGrade c={c} format="worksheet" intro={t("Tick what your worksheet covered. The share you tick suggests a grade; the grade schedules the next review.")} />}
    </Shell>
  );
}

function Reference({ c, sd, k }: { c: Case; sd: SdContent; k: SectionKey }) {
  switch (k) {
    case "requirements":
      return <div className="flex flex-col gap-1">
        {c.requirements.functional.map((x) => <p key={x}>• <InlineMarkdown text={x} /></p>)}
        {c.requirements.non_functional.map((x) => <p key={x} className="text-muted">• <InlineMarkdown text={x} /></p>)}
        <p className="text-xs text-faint">Out of scope: {c.requirements.out_of_scope.join(" · ")}</p>
      </div>;
    case "estimates":
      return <ul className="flex flex-col gap-0.5">{c.estimation.outputs.map((o) => <li key={o.id} className="flex justify-between gap-2"><span>{o.label}</span><b className="font-mono text-ptr">{formatValue(o.value, o.unit)}</b></li>)}</ul>;
    case "api":
      return <ul className="flex flex-col gap-1">{c.api.map((a) => <li key={a.method + a.path}><code className="text-xs">{a.method} {a.path}</code>{a.notes && <span className="block text-xs text-muted">{a.notes}</span>}</li>)}</ul>;
    case "data":
      return <div className="flex flex-col gap-1">
        {c.data_model.entities.map((e) => <p key={e.name}><b>{e.name}</b> <span className="text-xs text-muted">key {e.key}: {e.fields.map((f) => f[0]).join(", ")}</span></p>)}
        <p className="text-muted">{c.data_model.why}</p>
      </div>;
    case "design": {
      const final = finalComponents(c);
      return <div className="overflow-x-auto"><Diagram components={final} edges={c.edges} catalog={sd.components} state={{ visible: new Set(final.map((x) => x.id)) }} label={t("{title} reference design", { title: c.title })} /></div>;
    }
    case "deep":
      return <div className="flex flex-col gap-2">{c.deep_dives.map((d) => <details key={d.title}><summary className="cursor-pointer font-medium">{d.title}</summary><Markdown text={d.body} className="mt-1 text-muted" /></details>)}</div>;
  }
}

// ---------- Mock interview ----------

export interface MockPrompt { at: number; kind: "start" | "follow-up" | "failure"; q: string; model?: string }

/** The interviewer's script: the brief, then follow-ups and failures alternating every few minutes. */
export function mockScript(c: Case, minutes = 45): MockPrompt[] {
  const extra: MockPrompt[] = [];
  const fs = c.follow_ups, fl = c.failures;
  for (let i = 0; i < Math.max(fs.length, fl.length); i++) {
    if (fs[i]) extra.push({ at: 0, kind: "follow-up", q: fs[i].q, model: fs[i].a });
    if (fl[i]) extra.push({ at: 0, kind: "failure", q: t("{title}. What happens, and what do you do about it?", { title: fl[i].title }), model: fl[i].say });
  }
  const picked = extra.slice(0, 4);
  const first = Math.round(minutes * 0.4), step = Math.max(3, Math.floor((minutes - 5 - first) / Math.max(1, picked.length - 1)));
  return [
    { at: 0, kind: "start", q: t("Design {name}. {summary} Start with requirements and estimates, then the high-level design.", { name: c.title.toLowerCase(), summary: c.summary }) },
    ...picked.map((p, i) => ({ ...p, at: first + i * step })),
  ];
}

export function SdMockPage({ id }: { id: string }) {
  return <Gate id={id} render={(sd, c) => <Mock sd={sd} c={c} />} />;
}

function Mock({ c }: { sd: SdContent; c: Case }) {
  const script = useMemo(() => mockScript(c), [c]);
  const clock = useClock(45);
  const [forced, setForced] = useState(0);
  const [answers, setAnswers] = useState<string[]>(() => script.map(() => ""));
  const [done, setDone] = useState(false);
  const due = script.filter((p) => p.at <= clock.elapsedMin).length;
  const shown = done ? script.length : Math.max(clock.started ? due : 0, forced);
  const next = script[shown];

  return (
    <Shell>
      <a href={href.caseStudy(c.id)} className="text-sm text-muted hover:text-ink">← {c.title}</a>
      <header className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">{t("Mock interview: {title}", { title: c.title })}</h1>
        {clock.started && <span className={cx("font-mono text-sm", clock.over ? "text-warn" : "text-muted")} role="timer">{clock.label}</span>}
      </header>
      {!clock.started && !forced ? (
        <div className="flex flex-col gap-2 rounded-xl border border-line bg-surface p-4">
          <p className="text-sm">{t("45 minutes. The interviewer's questions appear as time passes, the way they would in a real interview. Answer each in writing; the model answers appear at the end.")}</p>
          <Button variant="primary" className="self-start" onClick={() => { clock.begin(); setForced(1); }}>{t("Start the interview")}</Button>
        </div>
      ) : (
        <ol className="flex flex-col gap-4">
          {script.slice(0, shown).map((p, i) => (
            <li key={i} className="flex flex-col gap-2 rounded-xl border border-line bg-surface p-4">
              <div className="flex items-center gap-2">
                <Chip tone={p.kind === "failure" ? "warn" : p.kind === "start" ? "accent" : undefined}>{p.kind === "start" ? t("brief") : t(p.kind)}</Chip>
                <span className="font-mono text-xs text-faint">minute {p.at}</span>
              </div>
              <p className="font-medium"><InlineMarkdown text={p.q} /></p>
              <textarea value={answers[i]} onChange={(e) => setAnswers(answers.map((a, j) => (j === i ? e.target.value : a)))} disabled={done}
                aria-label={t("Your answer to question {n}", { n: i + 1 })} rows={i === 0 ? 10 : 4} className="w-full rounded-md border border-line bg-canvas p-2 font-mono text-sm" />
              {done && p.model && <div className="rounded-lg border border-ok/40 bg-ok/5 p-3 text-sm"><div className="mb-1 text-xs font-semibold text-ok">{t("Model answer")}</div><Markdown text={p.model} /></div>}
            </li>
          ))}
        </ol>
      )}
      {(clock.started || forced > 0) && !done && (
        <div className="flex flex-wrap items-center gap-2">
          {next && <Button onClick={() => setForced(shown + 1)}>{t("Next question now")}</Button>}
          {next && <span className="text-xs text-muted">{t("Next question at minute {n}.", { n: next.at })}</span>}
          {!next && <Button variant="primary" onClick={() => setDone(true)}>{t("Finish and compare")}</Button>}
        </div>
      )}
      {done && <RubricGrade c={c} format="mock" intro={t("Tick what your answers covered, as an interviewer would.")} />}
    </Shell>
  );
}
