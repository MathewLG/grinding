import { t } from "../lib/i18n";
import { useEffect, useState } from "react";
import { db } from "../lib/db";
import { href } from "../lib/router";
import { Button } from "./ui";

export const WELCOME_KEY = "welcome-dismissed";

const STEPS: { title: string; body: string }[] = [
  { title: t("30 minutes a day"), body: t("Today builds your session: a few quick reviews, one main problem (or a system design topic on design days), and a flashcard to wrap up.") },
  { title: t("Help comes in rungs"), body: t("Stuck? The Hints tab climbs a ladder from a small nudge to the full solution. Rungs 1–4 still count as solved; 5–6 count as learned, and the problem comes back for an unaided retry.") },
  { title: t("Spaced repetition"), body: t("Every solve is scheduled for review in fast formats (approach recall, Parsons, spot the bug…). A problem is mastered once you solve it unaided on a later day.") },
  { title: t("See it run"), body: t("Each problem has a step-by-step visualization and a lesson that derives the solution. They unlock as you climb or once you solve it, so they don't spoil the attempt.") },
];

/** First-run card on Home: what the method is and where to start. Dismissed for good, or until Settings brings it back. */
export function Welcome() {
  const [hidden, setHidden] = useState(() => localStorage.getItem(WELCOME_KEY) === "1");
  // Only for someone who hasn't started: checked once, so it doesn't flash while progress loads.
  const [fresh, setFresh] = useState(false);
  useEffect(() => { if (!hidden) void db.progress.count().then((n) => setFresh(n === 0)); }, [hidden]);
  if (hidden || !fresh) return null;
  const close = () => { localStorage.setItem(WELCOME_KEY, "1"); setHidden(true); };
  return (
    <section aria-labelledby="welcome-h" className="rounded-xl border border-line bg-surface p-5">
      <h2 id="welcome-h" className="text-lg font-semibold">{t("Welcome to Grinding")}</h2>
      <p className="mt-1 text-sm text-muted">{t("Learn the coding patterns behind interview problems, and keep them with short daily practice. Here's how it works.")}</p>
      <ol className="mt-4 grid gap-3 sm:grid-cols-2">
        {STEPS.map((s, i) => (
          <li key={s.title} className="flex gap-3">
            <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-raised font-mono text-xs text-accent">{i + 1}</span>
            <div><div className="text-sm font-semibold">{s.title}</div><p className="text-sm text-muted">{s.body}</p></div>
          </li>
        ))}
      </ol>
      <p className="mt-4 text-sm text-muted">
        {t("Tip: press")} <kbd className="rounded border border-line px-1 font-mono text-xs">Ctrl K</kbd> {t("to jump to any problem. Have an interview date? Set it in")}{" "}
        <a className="text-accent underline underline-offset-2" href={href.settings()}>{t("Settings")}</a> {t("and the plan adapts.")}
      </p>
      <div className="mt-4 flex flex-wrap gap-2">
        <Button variant="primary" onClick={() => { close(); location.hash = href.today(); }}>{t("Start today's session →")}</Button>
        <Button variant="ghost" onClick={close}>{t("Got it, hide this")}</Button>
      </div>
    </section>
  );
}
