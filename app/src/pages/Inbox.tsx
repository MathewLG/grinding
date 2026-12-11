import { t } from "../lib/i18n";
import { problems } from "../content";
import { updateQuestion, useQuestions, type Question } from "../lib/db";
import { href } from "../lib/router";
import { TopBar } from "../components/Shell";
import { Button, Chip, cx } from "../components/ui";

/** Markdown for a Claude Code session: answers get written into each problem's FAQ (SPEC §11.2). */
export function questionsMarkdown(qs: Question[]): string {
  const open = qs.filter((q) => !q.resolved);
  const byProblem = new Map<string, Question[]>();
  for (const q of open) byProblem.set(q.problemId, [...(byProblem.get(q.problemId) ?? []), q]);
  const parts = ["# Grinding: questions inbox", "",
    "Answer each question in the problem's FAQ (content/problems/<id>/problem.yaml), or improve the lesson.", ""];
  for (const [id, list] of byProblem) {
    parts.push(`## ${problems[id]?.title ?? id} (\`${id}\`)`, "");
    for (const q of list) parts.push(`- ${q.text.replace(/\n+/g, " ")} _(${new Date(q.createdAt).toISOString().slice(0, 10)})_`);
    parts.push("");
  }
  return parts.join("\n");
}

function download(name: string, text: string) {
  const url = URL.createObjectURL(new Blob([text], { type: "text/markdown" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  URL.revokeObjectURL(url);
}

export function Inbox() {
  const qs = useQuestions();
  const open = qs.filter((q) => !q.resolved);
  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-3xl flex-col gap-4 px-4 py-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h1 className="text-xl font-semibold">{t("Questions inbox")}</h1>
          <Button variant="primary" disabled={!open.length} onClick={() => download("grinding-questions.md", questionsMarkdown(qs))}>{t("Export open questions (.md)")}</Button>
        </div>
        <p className="text-sm text-muted">
          {t("Things you didn't get, saved from problem pages. Export them and bring the file to a Claude Code session: the answers are written into each problem's FAQ and deployed.")}
        </p>
        {qs.length === 0 && <p className="rounded-lg border border-line bg-surface p-4 text-sm text-muted">{t("No questions yet. Use \"I still don't get…\" on any problem.")}</p>}
        <ul className="flex flex-col gap-2">
          {qs.map((q) => (
            <li key={q.id} className={cx("flex flex-col gap-2 rounded-lg border border-line bg-surface p-3", q.resolved && "opacity-60")}>
              <div className="flex flex-wrap items-center gap-2 text-xs text-muted">
                <a className="font-semibold text-ink underline" href={href.problem(q.problemId)}>{problems[q.problemId]?.title ?? q.problemId}</a>
                <span>{new Date(q.createdAt).toLocaleDateString()}</span>
                {q.resolved && <Chip tone="ok">{t("answered")}</Chip>}
              </div>
              <p className="whitespace-pre-wrap text-sm">{q.text}</p>
              <div className="flex gap-2">
                <Button variant="ghost" onClick={() => updateQuestion(q.id, { resolved: !q.resolved })}>{q.resolved ? t("Reopen") : t("Mark answered")}</Button>
                <Button variant="ghost" onClick={() => updateQuestion(q.id, { deleted: true })}>{t("Delete")}</Button>
              </div>
            </li>
          ))}
        </ul>
      </main>
    </div>
  );
}
