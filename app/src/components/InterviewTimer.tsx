import { t } from "../lib/i18n";
import { useEffect, useState } from "react";
import { cx } from "./ui";

const key = (id: string) => `timer:${id}`;
const fmt = (ms: number) => { const s = Math.max(0, Math.floor(ms / 1000)); return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; };

/** Optional interview timer (SPEC §10.1): counts up against 25 or 45 minutes. It survives a reload of the tab. */
export function InterviewTimer({ problemId }: { problemId: string }) {
  const [state, setState] = useState<{ start: number; target: number } | null>(() => {
    try { return JSON.parse(sessionStorage.getItem(key(problemId)) ?? "null"); } catch { return null; }
  });
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    if (!state) return;
    const t = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(t);
  }, [state]);
  const save = (v: typeof state) => { setState(v); setNow(Date.now()); if (v) sessionStorage.setItem(key(problemId), JSON.stringify(v)); else sessionStorage.removeItem(key(problemId)); };

  if (!state) {
    return (
      <div className="hidden items-center gap-1 text-xs sm:flex" role="group" aria-label={t("Interview timer")}>
        <span className="hidden text-muted md:inline">{t("Timer")}</span>
        {[25, 45].map((m) => (
          <button key={m} onClick={() => save({ start: Date.now(), target: m })} className="rounded-md border border-line px-1.5 py-0.5 text-muted hover:bg-raised hover:text-ink">{m}m</button>
        ))}
      </div>
    );
  }
  const elapsed = now - state.start;
  const over = elapsed > state.target * 60000;
  return (
    <div className="flex items-center gap-1.5 text-xs" role="group" aria-label={t("Interview timer")}>
      <span role="timer" className={cx("font-mono", over ? "text-warn" : "text-ink")}>{fmt(elapsed)} / {state.target}:00</span>
      <button onClick={() => save(null)} className="rounded-md px-1 text-muted hover:bg-raised hover:text-ink" aria-label={t("Stop timer")}>✕</button>
    </div>
  );
}
