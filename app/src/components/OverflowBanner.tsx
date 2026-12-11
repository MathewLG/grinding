import { t } from "../lib/i18n";
import { useEffect, useState } from "react";
import { park } from "../lib/db";
import { href } from "../lib/router";
import { peekSession } from "../lib/session";
import { Button } from "./ui";

/** The daily session's overflow rule (SPEC §9.2): past minute 25 on the session's main problem, offer a rung
 * climb or parking it until tomorrow. Stopping on time keeps the habit. */
export function OverflowBanner({ problemId, solved, onClimb }: { problemId: string; solved: boolean; onClimb: () => void }) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 30000); return () => clearInterval(t); }, []);
  const s = peekSession(now);
  if (solved || !s || s.mainId !== problemId || now - s.start < 25 * 60000) return null;
  return (
    <div className="flex flex-wrap items-center gap-2 rounded-lg border border-warn/40 bg-warn/10 p-3 text-sm">
      <span className="flex-1">{t("You're past minute 25 of today's session. Climb a rung for help, or park this problem: it comes back first tomorrow.")}</span>
      <Button onClick={onClimb}>{t("Open hints")}</Button>
      <Button onClick={async () => { await park(problemId); location.hash = href.today(); }}>{t("Park for tomorrow")}</Button>
    </div>
  );
}
