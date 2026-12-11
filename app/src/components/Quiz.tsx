import { t } from "../lib/i18n";
import { useState } from "react";
import type { QuizOption } from "../types";
import { getPattern } from "../content";
import { InlineMarkdown } from "./Markdown";
import { cx } from "./ui";

/** Multiple choice with an explanation for every option. */
export function Quiz({ question, options, initial, onAnswer }: {
  question: string;
  options: QuizOption[];
  initial?: number;
  onAnswer?: (index: number, correct: boolean) => void;
}) {
  const [picked, setPicked] = useState<number | undefined>(initial);
  const done = picked !== undefined && options[picked]?.correct;
  return (
    <fieldset className="rounded-lg border border-line bg-surface p-4">
      <legend className="px-1 text-sm font-semibold">{question}</legend>
      <div className="mt-1 flex flex-col gap-2">
        {options.map((o, i) => {
          const label = o.text ?? getPattern(o.pattern ?? "")?.title ?? o.pattern;
          const chosen = picked === i;
          return (
            <div key={i}>
              <button
                disabled={done && !chosen}
                onClick={() => { setPicked(i); onAnswer?.(i, !!o.correct); }}
                aria-pressed={chosen}
                className={cx(
                  "w-full rounded-md border px-3 py-2 text-left text-sm transition-colors",
                  chosen ? (o.correct ? "border-ok bg-ok/10" : "border-bad bg-bad/10") : "border-line hover:border-line-strong",
                  done && !chosen && "opacity-50",
                )}
              >
                {chosen && <span className={cx("mr-2 font-bold", o.correct ? "text-ok" : "text-bad")}>{o.correct ? "✓" : "✗"}</span>}
                {label}
              </button>
              {chosen && <p className={cx("mt-1 px-1 text-sm", o.correct ? "text-ink" : "text-muted")}><InlineMarkdown text={o.why} /></p>}
            </div>
          );
        })}
      </div>
      {picked !== undefined && !done && <p className="mt-2 text-xs text-faint">{t("Not quite. Try another option.")}</p>}
    </fieldset>
  );
}
