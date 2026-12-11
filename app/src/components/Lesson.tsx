import { t } from "../lib/i18n";
import { AskBox } from "./AskBox";
import type { Problem } from "../types";
import { Markdown } from "./Markdown";

const SECTIONS: { key: keyof Problem["lesson"]; title: string }[] = [
  { key: "intuition", title: t("Intuition") },
  { key: "brute_force", title: t("Brute force") },
  { key: "bottleneck", title: t("The bottleneck") },
  { key: "key_insight", title: t("Key insight") },
  { key: "optimal", title: t("Optimal solution") },
  { key: "invariant", title: t("Why it works") },
  { key: "complexity", title: t("Complexity") },
  { key: "edge_cases", title: t("Edge cases") },
];

export function Lesson({ problem }: { problem: Problem }) {
  return (
    <article className="flex flex-col gap-6">
      <nav aria-label={t("Lesson sections")} className="flex flex-wrap gap-1.5">
        {SECTIONS.map((s) => (
          <a key={s.key} href={`#lesson-${s.key}`} onClick={(e) => { e.preventDefault(); document.getElementById(`lesson-${s.key}`)?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
            className="rounded-full border border-line px-2.5 py-0.5 text-xs text-muted hover:text-ink">{s.title}</a>
        ))}
      </nav>
      {SECTIONS.map((s, i) => (
        <section key={s.key} id={`lesson-${s.key}`} className="scroll-mt-4">
          <h3 className="mb-2 flex items-center gap-2 text-base font-semibold">
            <span className="font-mono text-xs text-faint">{String(i + 1).padStart(2, "0")}</span>{s.title}
          </h3>
          <Markdown text={problem.lesson[s.key]} />
        </section>
      ))}
      {problem.faq && problem.faq.length > 0 && (
        <section>
          <h3 className="mb-2 text-base font-semibold">{t("FAQ")}</h3>
          <div className="flex flex-col gap-2">
            {problem.faq.map((f) => (
              <details key={f.q} className="rounded-lg border border-line bg-surface px-4 py-2">
                <summary className="cursor-pointer text-sm font-medium">{f.q}</summary>
                <Markdown text={f.a} className="mt-2 text-sm" />
              </details>
            ))}
          </div>
        </section>
      )}
      {problem.follow_ups && problem.follow_ups.length > 0 && (
        <section>
          <h3 className="mb-2 text-base font-semibold">{t("Follow-ups interviewers ask")}</h3>
          <div className="flex flex-col gap-2">
            {problem.follow_ups.map((f) => (
              <details key={f.q} className="rounded-lg border border-line bg-surface px-4 py-2">
                <summary className="cursor-pointer text-sm font-medium">{f.q}</summary>
                <Markdown text={f.a} className="mt-2 text-sm" />
              </details>
            ))}
          </div>
        </section>
      )}
      <AskBox problemId={problem.id} />
    </article>
  );
}
