import { t } from "../lib/i18n";
import { useState } from "react";
import { addQuestion } from "../lib/db";
import { href } from "../lib/router";
import { Button } from "./ui";

/** "I still don't get…" (SPEC §11.2): saved locally to the questions inbox. */
export function AskBox({ problemId }: { problemId: string }) {
  const [text, setText] = useState("");
  const [saved, setSaved] = useState(false);
  return (
    <details className="rounded-lg border border-line bg-surface p-3">
      <summary className="cursor-pointer text-sm font-semibold">{t("I still don't get…")}</summary>
      <p className="mt-2 text-sm text-muted">{t("Write what's unclear. It goes to your")} <a className="underline" href={href.inbox()}>{t("questions inbox")}</a>{t("; the answer gets written into this problem's FAQ.")}</p>
      <textarea value={text} onChange={(e) => { setText(e.target.value); setSaved(false); }} rows={3} aria-label={t("Your question")}
        placeholder={t("Why does … ?")} className="mt-2 w-full rounded-md border border-line bg-canvas p-2 text-sm" />
      <div className="mt-2 flex items-center gap-2">
        <Button disabled={!text.trim()} onClick={async () => { await addQuestion(problemId, text.trim()); setText(""); setSaved(true); }}>{t("Save question")}</Button>
        {saved && <span className="text-sm text-ok">{t("Saved to the inbox.")}</span>}
      </div>
    </details>
  );
}
