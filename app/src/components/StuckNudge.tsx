import { t } from "../lib/i18n";
import { useEffect, useRef, useState } from "react";
import { Button } from "./ui";

export const IDLE_MINUTES = 6;
export const SAME_TAG_FAILS = 3;
export const NUDGE_OFF_KEY = "nudge-off";

const meaningful = (code: string) => code.replace(/#.*$/gm, "").replace(/\s+/g, "");

/** Which reason, if any, says you're stuck: no meaningful edit for a while, or the same failing edge case run after run. */
export function stuckReason(idleMs: number, fails: string[][]): "idle" | "tag" | null {
  const counts = new Map<string, number>();
  for (const tags of fails) for (const t of new Set(tags)) counts.set(t, (counts.get(t) ?? 0) + 1);
  if ([...counts.values()].some((n) => n >= SAME_TAG_FAILS)) return "tag";
  if (idleMs >= IDLE_MINUTES * 60000) return "idle";
  return null;
}

/** The stuck nudge (SPEC §8): after a few idle minutes, or several failed runs on the same test tag, offer one hint.
 * It never climbs on its own; dismissing it resets the counters. */
export function StuckNudge({ code, fails, active, onNudge, onDismiss }: {
  code: string | null; fails: string[][]; active: boolean; onNudge: () => void; onDismiss: () => void;
}) {
  const lastEdit = useRef(Date.now());
  const lastCode = useRef<string | null>(null);
  const [now, setNow] = useState(Date.now());
  const [off] = useState(() => localStorage.getItem(NUDGE_OFF_KEY) === "1");

  useEffect(() => {
    if (code === null) return;
    const m = meaningful(code);
    if (lastCode.current !== null && m !== lastCode.current) lastEdit.current = Date.now();
    lastCode.current = m;
  }, [code]);
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 15000); return () => clearInterval(t); }, []);
  // The page can sit in a background tab: idle time there isn't being stuck.
  useEffect(() => {
    const on = () => { if (document.visibilityState === "visible") lastEdit.current = Math.max(lastEdit.current, Date.now() - 60000); };
    document.addEventListener("visibilitychange", on);
    return () => document.removeEventListener("visibilitychange", on);
  }, []);

  const reason = active && !off ? stuckReason(now - lastEdit.current, fails) : null;
  if (!reason) return null;
  const dismiss = () => { lastEdit.current = Date.now(); setNow(Date.now()); onDismiss(); };
  return (
    <div role="status" className="flex flex-wrap items-center gap-2 rounded-lg border border-accent/40 bg-accent/10 p-3 text-sm">
      <span className="flex-1">
        {reason === "tag" ? t("The same kind of test keeps failing. Want a nudge?") : t("No changes for {n} minutes. Want a nudge?", { n: IDLE_MINUTES })}
        <span className="text-muted"> {t("It opens the next hint; that counts as using help.")}</span>
      </span>
      <Button variant="primary" onClick={() => { dismiss(); onNudge(); }}>{t("Show the next hint")}</Button>
      <Button variant="ghost" onClick={dismiss}>{t("Not now")}</Button>
    </div>
  );
}
