import { useEffect, useState } from "react";
import { db } from "../lib/db";
import { href } from "../lib/router";
import { Button } from "./ui";

export const WELCOME_KEY = "welcome-dismissed";

const STEPS: { title: string; body: string }[] = [
  { title: "30 minutes a day", body: "Today builds your session: a few quick reviews, one main problem (or a system design topic on design days), and a flashcard to wrap up." },
  { title: "Help comes in rungs", body: "Stuck? The Hints tab climbs a ladder from a small nudge to the full solution. Rungs 1–4 still count as solved; 5–6 count as learned, and the problem comes back for an unaided retry." },
  { title: "Spaced repetition", body: "Every solve is scheduled for review in fast formats (approach recall, Parsons, spot the bug…). A problem is mastered once you solve it unaided on a later day." },
  { title: "See it run", body: "Each problem has a step-by-step visualization and a lesson that derives the solution. They unlock as you climb or once you solve it, so they don't spoil the attempt." },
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
      <h2 id="welcome-h" className="text-lg font-semibold">Welcome to Grinding</h2>
      <p className="mt-1 text-sm text-muted">Learn the coding patterns behind interview problems, and keep them with short daily practice. Here's how it works.</p>
      <ol className="mt-4 grid gap-3 sm:grid-cols-2">
        {STEPS.map((s, i) => (
          <li key={s.title} className="flex gap-3">
            <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-raised font-mono text-xs text-accent">{i + 1}</span>
            <div><div className="text-sm font-semibold">{s.title}</div><p className="text-sm text-muted">{s.body}</p></div>
          </li>
        ))}
      </ol>
      <p className="mt-4 text-sm text-muted">
        Tip: press <kbd className="rounded border border-line px-1 font-mono text-xs">Ctrl K</kbd> to jump to any problem. Have an interview
        date? Set it in <a className="text-accent underline underline-offset-2" href={href.settings()}>Settings</a> and the plan adapts.
      </p>
      <div className="mt-4 flex flex-wrap gap-2">
        <Button variant="primary" onClick={() => { close(); location.hash = href.today(); }}>Start today's session →</Button>
        <Button variant="ghost" onClick={close}>Got it, hide this</Button>
      </div>
    </section>
  );
}
