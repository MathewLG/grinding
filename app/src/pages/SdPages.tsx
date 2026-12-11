import { t, plural } from "../lib/i18n";
import { useMemo, useState } from "react";
import { Markdown, InlineMarkdown } from "../components/Markdown";
import { Quiz } from "../components/Quiz";
import { TopBar } from "../components/Shell";
import { Button, Chip, SectionTitle, Spinner, cx } from "../components/ui";
import { href } from "../lib/router";
import { AREA_TITLES, useSd } from "../sd/data";
import { DiagramPlayer } from "../sd/DiagramPlayer";
import { Estimator } from "../sd/Estimator";
import { Simulation } from "../sd/sims/Sims";
import { failureFrames, flowFrames, stageFrames } from "../sd/frames";
import type { Case, Concept, SdContent } from "../sd/types";
import { recordReview, useAllProgress, useAttempts, useProgress } from "../lib/db";
import { GRADES, describeDue, type Grade } from "../lib/srs";
import { sdId, sdMastery, type SdKind } from "../sd/session";

const LEVEL_TONE = { starter: "ok", core: "accent", advanced: "warn" } as const;

function Loading() {
  return <div className="flex items-center gap-2 p-6 text-sm text-muted"><Spinner /> {t("Loading system design…")}</div>;
}

/** The "System design" tab of the home page: concepts by area, then case studies. */
/** System design heatmap (SPEC §12.6): concept mastery by area and case-study mastery with the best rubric score. */
function SdHeatmap({ sd }: { sd: SdContent }) {
  const progress = useAllProgress();
  const attempts = useAttempts((a) => a.problemId.startsWith("sd:case:") && (a.format === "worksheet" || a.format === "mock"));
  const best: Record<string, number> = {};
  for (const a of attempts) { const v = a.passed / Math.max(1, a.total); best[a.problemId] = Math.max(best[a.problemId] ?? 0, v); }
  const tone = (lvl: number) => ({ backgroundColor: `color-mix(in srgb, var(--color-ok) ${Math.round((lvl / 5) * 70)}%, var(--color-surface))` });
  const areas = sd.areas.map((a) => ({ a, ids: sd.concept_order.filter((k) => sd.concepts[k].area === a) })).filter((x) => x.ids.length);
  return (
    <section className="flex flex-col gap-2" aria-label={t("System design mastery")}>
      <div className="flex flex-col gap-0.5 sm:flex-row sm:items-baseline sm:justify-between sm:gap-4">
        <h2 className="text-lg font-semibold">{t("Mastery")}</h2>
        <span className="text-xs text-faint sm:text-right">{t("0 not studied · 5 remembered for weeks · rubric = best worksheet or mock")}</span>
      </div>
      <div className="grid grid-cols-2 gap-1.5 sm:grid-cols-5">
        {areas.map(({ a, ids }) => {
          const avg = ids.reduce((s, k) => s + sdMastery(progress[sdId("concept", k)]), 0) / ids.length;
          return (
            <div key={a} style={tone(avg)} className="rounded-md border border-line p-2" title={t("{area}: {v} of 5 over {n} concepts", { area: AREA_TITLES[a] ?? a, v: avg.toFixed(1), n: ids.length })}>
              <div className="truncate text-[11px] font-medium">{AREA_TITLES[a] ?? a}</div>
              <div className="font-mono text-[10px] text-muted">{avg.toFixed(1)} · {plural("{n} concept", "{n} concepts", ids.length)}</div>
            </div>
          );
        })}
      </div>
      <div className="grid grid-cols-2 gap-1.5 sm:grid-cols-5">
        {sd.case_order.map((k) => {
          const lvl = sdMastery(progress[sdId("case", k)]);
          const r = best[sdId("case", k)];
          return (
            <a key={k} href={href.caseStudy(k)} style={tone(lvl)} className="rounded-md border border-line p-2 hover:border-line-strong">
              <div className="truncate text-[11px] font-medium">{sd.cases[k].title}</div>
              <div className="font-mono text-[10px] text-muted"><span className="sr-only">{t("mastery")} </span>{lvl}<span className="sr-only"> {t("of 5")}</span>{r !== undefined ? ` · ${t("rubric {n}%", { n: Math.round(r * 100) })}` : ""}</div>
            </a>
          );
        })}
      </div>
    </section>
  );
}

export function SdOverview() {
  const sd = useSd();
  if (!sd) return <Loading />;
  const byArea = sd.areas.map((a) => ({ a, list: sd.concept_order.filter((id) => sd.concepts[id].area === a) })).filter((x) => x.list.length);
  return (
    <div className="flex flex-col gap-8">
      <SdHeatmap sd={sd} />
      <a href={href.sdPractice()} className="flex items-center justify-between gap-3 rounded-xl border border-line bg-surface px-4 py-3 hover:border-line-strong">
        <span><span className="font-semibold">{t("Practice drills")}</span><span className="block text-sm text-muted">{t("Decisions, estimates, request flows and interview questions, mixed. Doesn't touch your schedule.")}</span></span>
        <span aria-hidden="true">→</span>
      </a>
      <section>
        <h2 className="text-lg font-semibold">{t("Case studies")}</h2>
        <p className="mt-1 text-sm text-muted">{t("Each one follows the interview framework: requirements, estimates, API, data, a design that grows in stages, request flows, deep dives and failures.")}</p>
        <div className="mt-3 grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {sd.case_order.map((id) => {
            const c = sd.cases[id];
            return (
              <a key={id} href={href.caseStudy(id)} className="flex flex-col gap-1.5 rounded-xl border border-line bg-surface p-4 hover:border-line-strong">
                <span className="flex items-center justify-between gap-2"><span className="font-semibold">{c.title}</span><Chip tone={LEVEL_TONE[c.level]}>{t(c.level)}</Chip></span>
                <span className="text-sm text-muted">{c.summary}</span>
              </a>
            );
          })}
        </div>
      </section>
      <section>
        <h2 className="text-lg font-semibold">{t("Concepts")}</h2>
        <div className="mt-3 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {byArea.map(({ a, list }) => (
            <section key={a} className="rounded-xl border border-line bg-surface">
              <h3 className="border-b border-line px-4 py-2.5 text-sm font-semibold">{AREA_TITLES[a] ?? a}</h3>
              <ul className="flex flex-col py-1">
                {list.map((id) => (
                  <li key={id}><a href={href.concept(id)} className="block px-4 py-1.5 text-sm hover:bg-raised/50">
                    {sd.concepts[id].title}<span className="block text-xs text-faint">{sd.concepts[id].summary}</span>
                  </a></li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      </section>
    </div>
  );
}

function Page({ back, children }: { back?: boolean; children: React.ReactNode }) {
  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-4xl flex-col gap-8 px-4 py-6">
        {back !== false && <a href={href.design()} className="text-sm text-muted hover:text-ink">{t("← System design")}</a>}
        {children}
      </main>
    </div>
  );
}

function Bullets({ items, mark = "→", tone = "text-accent" }: { items: string[]; mark?: string; tone?: string }) {
  return <ul className="flex flex-col gap-1.5">{items.map((s) => <li key={s} className="flex gap-2 text-sm"><span className={tone} aria-hidden="true">{mark}</span><span><InlineMarkdown text={s} /></span></li>)}</ul>;
}

function QAList({ items }: { items: { q: string; a: string }[] }) {
  return (
    <div className="flex flex-col gap-2">
      {items.map((x) => (
        <details key={x.q} className="rounded-lg border border-line bg-surface px-4 py-2.5">
          <summary className="cursor-pointer text-sm font-medium"><InlineMarkdown text={x.q} /></summary>
          <div className="mt-2 text-sm text-muted"><Markdown text={x.a} /></div>
        </details>
      ))}
    </div>
  );
}

/** The page's quiz; `onFirst` gets each question's first answer (right or wrong), which feeds the study grade. */
function Check({ quiz, onFirst }: { quiz: Case["quiz"]; onFirst: (i: number, correct: boolean) => void }) {
  return <div className="flex flex-col gap-3">{quiz.map((q, i) => <Quiz key={q.question} question={q.question} options={q.options} onAnswer={(_, ok) => onFirst(i, ok)} />)}</div>;
}

function useFirstTries() {
  const [first, setFirst] = useState<Record<number, boolean>>({});
  const record = (i: number, ok: boolean) => setFirst((f) => (i in f ? f : { ...f, [i]: ok }));
  return [first, record] as const;
}

function gradeFromScore(score: number): Grade { return score >= 0.999 ? 4 : score >= 0.75 ? 3 : score >= 0.5 ? 2 : 1; }

/** Finish studying: schedule the concept or case study for review in the shared queue (SPEC §12.6). */
function StudyDone({ kind, id, score, ready, what }: { kind: SdKind; id: string; score: number; ready: boolean; what: string }) {
  const p = useProgress(sdId(kind, id));
  const [saved, setSaved] = useState(false);
  const due = p.card?.due;
  const suggested = gradeFromScore(score);
  return (
    <section className="rounded-xl border border-accent/40 bg-accent/5 p-4" aria-label={t("Finish studying")}>
      <h2 className="font-semibold">{p.card ? t("Studied") : t("Finish and schedule")}</h2>
      {due !== undefined && <p className="mt-1 text-sm text-muted">{t("Next review {when}", { when: describeDue(due) })}{saved ? t(". Saved.") : "."}</p>}
      {!p.card && !ready && <p className="mt-1 text-sm text-muted">{what}</p>}
      {!p.card && ready && (
        <>
          <p className="mt-1 text-sm text-muted">{t("Suggested grade from your first tries:")} <b className="text-ink">{GRADES[suggested - 1].label}</b>. {t("Pick one to put it in your review queue.")}</p>
          <div className="mt-2 flex flex-wrap gap-2" role="group" aria-label={t("Grade this study session")}>
            {GRADES.map((g) => (
              <Button key={g.grade} variant={g.grade === suggested ? "primary" : "secondary"} title={g.hint}
                onClick={async () => { await recordReview(sdId(kind, id), "study", g.grade); setSaved(true); }}>{g.label}</Button>
            ))}
          </div>
        </>
      )}
    </section>
  );
}

export function SdConceptPage({ id }: { id: string }) {
  const sd = useSd();
  if (!sd) return <Page><Loading /></Page>;
  const c = sd.concepts[id];
  if (!c) return <Page><p className="text-muted">No concept called “{id}”.</p></Page>;
  return <ConceptBody sd={sd} c={c} id={id} />;
}

function ConceptBody({ sd, c, id }: { sd: SdContent; c: Concept; id: string }) {
  const [first, record] = useFirstTries();
  const answered = Object.keys(first).length;
  const right = Object.values(first).filter(Boolean).length;
  return (
    <Page>
      <header>
        <Chip>{AREA_TITLES[c.area] ?? c.area}</Chip>
        <h1 className="mt-2 text-2xl font-semibold tracking-tight">{c.title}</h1>
        <p className="mt-2 text-lg text-muted">{c.summary}</p>
      </header>
      <section><SectionTitle>{t("Why it exists")}</SectionTitle><Markdown text={c.why} /></section>
      {c.sim && <section><SectionTitle>{t("Try it")}</SectionTitle>{c.sim.intro && <p className="mb-2 text-sm text-muted">{String(c.sim.intro)}</p>}<Simulation sim={c.sim} /></section>}
      <section><SectionTitle>{t("How it works")}</SectionTitle><Markdown text={c.how} /></section>
      <section>
        <SectionTitle>{t("Trade-offs")}</SectionTitle>
        <div className="grid gap-4 sm:grid-cols-2">
          <div><h3 className="mb-1.5 text-sm font-semibold text-ok">{t("Use it when")}</h3><Bullets items={c.tradeoffs.use_when} mark="✓" tone="text-ok" /></div>
          <div><h3 className="mb-1.5 text-sm font-semibold text-bad">{t("Avoid it when")}</h3><Bullets items={c.tradeoffs.avoid_when} mark="✗" tone="text-bad" /></div>
        </div>
        {c.tradeoffs.alternatives.length > 0 && (
          <div className="mt-3"><h3 className="mb-1.5 text-sm font-semibold">{t("Alternatives")}</h3>
            <Bullets items={c.tradeoffs.alternatives.map((a) => `**${a.name}**: ${a.note}`)} /></div>
        )}
      </section>
      <section><SectionTitle>{t("Where you'd see it")}</SectionTitle><Bullets items={c.anchors} /></section>
      <section><SectionTitle>{t("Interview questions")}</SectionTitle><QAList items={c.questions} /></section>
      <section><SectionTitle>{t("Pitfalls")}</SectionTitle><Bullets items={c.pitfalls} mark="!" tone="text-warn" /></section>
      <section><SectionTitle>{t("Check")}</SectionTitle><Check quiz={c.quiz} onFirst={record} /></section>
      <StudyDone kind="concept" id={id} score={right / Math.max(1, c.quiz.length)} ready={answered === c.quiz.length}
        what={t("Answer the check ({a}/{n}) to schedule this concept for review.", { a: answered, n: c.quiz.length })} />
      <Links sd={sd} cases={c.cases} concepts={c.related ?? []} />
    </Page>
  );
}

function Links({ sd, cases, concepts }: { sd: SdContent; cases: string[]; concepts: string[] }) {
  if (!cases.length && !concepts.length) return null;
  return (
    <section className="flex flex-col gap-2 border-t border-line pt-4 text-sm">
      {cases.length > 0 && <div><span className="mr-2 text-faint">{t("Used in")}</span>{cases.map((x) => <a key={x} href={href.caseStudy(x)} className="mr-3 text-accent underline-offset-2 hover:underline">{sd.cases[x]?.title ?? x}</a>)}</div>}
      {concepts.length > 0 && <div><span className="mr-2 text-faint">{t("Related")}</span>{concepts.filter((x) => sd.concepts[x]).map((x) => <a key={x} href={href.concept(x)} className="mr-3 text-accent underline-offset-2 hover:underline">{sd.concepts[x].title}</a>)}</div>}
    </section>
  );
}

const SECTIONS = ["Requirements", "Estimation", "API", "Data model", "Architecture", "Request flows", "Deep dives", "Failures", "Follow-ups", "Rubric", "Check"] as const;

export function SdCasePage({ id }: { id: string }) {
  const sd = useSd();
  if (!sd) return <Page><Loading /></Page>;
  const c = sd.cases[id];
  if (!c) return <Page><p className="text-muted">No case study called “{id}”.</p></Page>;
  return <CaseBody sd={sd} c={c} />;
}

function CaseBody({ sd, c }: { sd: SdContent; c: Case }) {
  const stages = useMemo(() => stageFrames(c), [c]);
  const [flow, setFlow] = useState(0);
  const [failure, setFailure] = useState(0);
  const flowF = useMemo(() => flowFrames(c, c.flows[flow]), [c, flow]);
  const failF = useMemo(() => failureFrames(c, c.failures[failure]), [c, failure]);
  const [ticked, setTicked] = useState<Set<number>>(new Set());
  const [first, record] = useFirstTries();
  const answered = Object.keys(first).length;
  const quizScore = Object.values(first).filter(Boolean).length / Math.max(1, c.quiz.length);
  const anchor = (s: string) => s.toLowerCase().replace(/\W+/g, "-");

  return (
    <Page>
      <header>
        <Chip tone={LEVEL_TONE[c.level]}>{t(c.level)}</Chip>
        <h1 className="mt-2 text-2xl font-semibold tracking-tight">{c.title}</h1>
        <p className="mt-2 text-lg text-muted">{c.summary}</p>
        <div className="mt-3 flex flex-wrap gap-2 text-sm">
          <a href={href.worksheet(c.id)} className="rounded-md border border-line px-3 py-1.5 hover:border-line-strong">{t("Design it yourself (worksheet, desktop) →")}</a>
          <a href={href.mock(c.id)} className="rounded-md border border-line px-3 py-1.5 hover:border-line-strong">{t("Mock interview →")}</a>
        </div>
        <nav className="mt-3 flex flex-wrap gap-1.5" aria-label={t("Sections")}>
          {SECTIONS.map((s, i) => <a key={s} href={`#/design/case/${c.id}`} onClick={(e) => { e.preventDefault(); document.getElementById(anchor(s))?.scrollIntoView({ behavior: "smooth" }); }}
            className="rounded-full border border-line px-2.5 py-0.5 text-xs text-muted hover:text-ink">{i + 1}. {t(s)}</a>)}
        </nav>
      </header>

      <section id={anchor("Requirements")}>
        <SectionTitle>{t("1. Requirements")}</SectionTitle>
        <div className="grid gap-4 sm:grid-cols-2">
          <div><h3 className="mb-1.5 text-sm font-semibold">{t("Functional")}</h3><Bullets items={c.requirements.functional} /></div>
          <div><h3 className="mb-1.5 text-sm font-semibold">{t("Non-functional")}</h3><Bullets items={c.requirements.non_functional} /></div>
        </div>
        <div className="mt-3"><h3 className="mb-1.5 text-sm font-semibold text-muted">{t("Out of scope")}</h3><Bullets items={c.requirements.out_of_scope} mark="–" tone="text-faint" /></div>
        <p className="mt-3 rounded-lg border border-line bg-surface px-4 py-3 text-sm"><span className="font-semibold">{t("Why these matter:")} </span>{c.requirements.why}</p>
      </section>

      <section id={anchor("Estimation")}><SectionTitle>{t("2. Estimation")}</SectionTitle><Estimator est={c.estimation} /></section>

      <section id={anchor("API")}>
        <SectionTitle>{t("3. API")}</SectionTitle>
        <div className="flex flex-col gap-2">
          {c.api.map((a) => (
            <div key={a.method + a.path} className="rounded-lg border border-line bg-surface p-3 text-sm">
              <div className="font-mono"><span className="mr-2 font-bold text-accent">{a.method}</span>{a.path}</div>
              {a.request && <pre className="mt-2 overflow-x-auto rounded bg-canvas p-2 font-mono text-xs text-muted">{a.request}</pre>}
              <pre className="mt-2 overflow-x-auto rounded bg-canvas p-2 font-mono text-xs text-ok">{a.response}</pre>
              {a.notes && <p className="mt-2 text-muted">{a.notes}</p>}
            </div>
          ))}
        </div>
      </section>

      <section id={anchor("Data model")}>
        <SectionTitle>{t("4. Data model")}</SectionTitle>
        <div className="grid gap-3 sm:grid-cols-2">
          {c.data_model.entities.map((e) => (
            <table key={e.name} className="w-full rounded-lg border border-line bg-surface text-left text-sm">
              <caption className="px-3 pt-2 text-left font-mono font-semibold">{e.name} <span className="font-normal text-faint">{t("key:")} {e.key}</span></caption>
              <tbody>{e.fields.map(([n, t, note]) => (
                <tr key={n} className="border-t border-line"><td className="px-3 py-1 font-mono">{n}</td><td className="font-mono text-xs text-muted">{t}</td><td className="pr-3 text-xs text-faint">{note}</td></tr>
              ))}</tbody>
            </table>
          ))}
        </div>
        <p className="mt-3 text-sm text-muted">{c.data_model.why}</p>
      </section>

      <section id={anchor("Architecture")}>
        <SectionTitle>{t("5. Architecture, in stages")}</SectionTitle>
        <DiagramPlayer c={c} catalog={sd.components} frames={stages} label={t("{title} architecture", { title: c.title })} />
      </section>

      <section id={anchor("Request flows")}>
        <SectionTitle>{t("6. Request flows")}</SectionTitle>
        <Picker items={c.flows.map((f) => f.title)} value={flow} onChange={setFlow} label={t("Flow")} />
        <DiagramPlayer c={c} catalog={sd.components} frames={flowF} label={t("{title} request flow", { title: c.title })} />
      </section>

      <section id={anchor("Deep dives")}>
        <SectionTitle>{t("7. Deep dives")}</SectionTitle>
        <div className="flex flex-col gap-4">
          {c.deep_dives.map((d) => (
            <article key={d.title} className="rounded-lg border border-line bg-surface p-4">
              <h3 className="mb-2 font-semibold">{d.title}</h3>
              <Markdown text={d.body} />
              {d.options && (
                <table className="mt-3 w-full text-left text-sm">
                  <thead className="text-xs text-faint"><tr><th className="font-normal">{t("Option")}</th><th className="font-normal">{t("Pros")}</th><th className="font-normal">{t("Cons")}</th></tr></thead>
                  <tbody>{d.options.map((o) => <tr key={o.name} className="border-t border-line align-top"><td className="py-1.5 pr-3 font-medium">{o.name}</td><td className="pr-3 text-ok">{o.pros}</td><td className="text-bad">{o.cons}</td></tr>)}</tbody>
                </table>
              )}
            </article>
          ))}
        </div>
      </section>

      <section id={anchor("Failures")}>
        <SectionTitle>{t("8. Failures")}</SectionTitle>
        <Picker items={c.failures.map((f) => f.title)} value={failure} onChange={setFailure} label={t("Failure")} />
        <DiagramPlayer c={c} catalog={sd.components} frames={failF} label={t("{title} failure", { title: c.title })} />
      </section>

      <section id={anchor("Follow-ups")}><SectionTitle>{t("9. Follow-up questions")}</SectionTitle><QAList items={c.follow_ups} /></section>

      <section id={anchor("Rubric")}>
        <SectionTitle hint={`${ticked.size}/${c.rubric.length}`}>{t("10. Rubric: what an interviewer expects")}</SectionTitle>
        <ul className="flex flex-col gap-1.5">
          {c.rubric.map((r, i) => (
            <li key={r}><label className="flex cursor-pointer gap-2 text-sm">
              <input type="checkbox" checked={ticked.has(i)} onChange={() => { const n = new Set(ticked); if (n.has(i)) n.delete(i); else n.add(i); setTicked(n); }} className="mt-0.5 accent-sky-400" />
              <span className={cx(ticked.has(i) && "text-muted line-through")}>{r}</span>
            </label></li>
          ))}
        </ul>
      </section>

      <section id={anchor("Check")}><SectionTitle>{t("Check")}</SectionTitle><Check quiz={c.quiz} onFirst={record} /></section>
      <StudyDone kind="case" id={c.id} score={(ticked.size / Math.max(1, c.rubric.length) + quizScore) / 2} ready={answered === c.quiz.length}
        what={t("Tick what your own design covered in the rubric, then answer the check ({a}/{n}) to schedule this case study.", { a: answered, n: c.quiz.length })} />
      <Links sd={sd} cases={[]} concepts={c.concepts} />
    </Page>
  );
}

function Picker({ items, value, onChange, label }: { items: string[]; value: number; onChange: (i: number) => void; label: string }) {
  if (items.length < 2) return null;
  return (
    <div className="mb-3 flex flex-wrap gap-1.5" role="radiogroup" aria-label={label}>
      {items.map((t, i) => (
        <button key={t} role="radio" aria-checked={value === i} onClick={() => onChange(i)}
          className={cx("rounded-full border px-2.5 py-1 text-xs", value === i ? "border-accent bg-accent/15 text-accent" : "border-line text-muted hover:text-ink")}>{t}</button>
      ))}
    </div>
  );
}
