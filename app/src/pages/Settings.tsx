import { lang, plural, setLang, t } from "../lib/i18n";
import { useRef, useState } from "react";

const SIGNIN_MESSAGES: Record<string, { tone: "ok" | "bad"; text: string }> = {
  ok: { tone: "ok", text: t("Signed in with GitHub. Your progress now syncs across devices.") },
  denied: { tone: "bad", text: t("That GitHub account isn't allowed to sign in here.") },
  expired: { tone: "bad", text: t("The sign-in took too long or was started elsewhere. Please try again.") },
  failed: { tone: "bad", text: t("GitHub sign-in failed. Please try again.") },
};
import { db, exportData, importData } from "../lib/db";
import { deleteRemote, signIn, signOut, syncNow, takeSignInResult, useSyncState, type SyncState } from "../lib/sync";
import { TopBar } from "../components/Shell";
import { Button, Chip, cx } from "../components/ui";
import { CODING_ONLY_WEEK, DEFAULT_WEEK, setPlan, usePlan, type DayKind, type Week } from "../lib/plan";
import { pace } from "../lib/pace";
import { WELCOME_KEY } from "../components/Welcome";
import { IDLE_MINUTES, NUDGE_OFF_KEY, SAME_TAG_FAILS } from "../components/StuckNudge";
import { useAllProgress } from "../lib/db";

export function Settings() {
  const [msg, setMsg] = useState<{ tone: "ok" | "bad"; text: string } | null>(null);
  const [signin] = useState(() => { const r = takeSignInResult(); return r ? SIGNIN_MESSAGES[r] ?? null : null; });
  const file = useRef<HTMLInputElement>(null);
  const sync = useSyncState();

  const doExport = async () => {
    const blob = new Blob([await exportData()], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `grinding-progress-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
    setMsg({ tone: "ok", text: t("Exported. Import this file on another device to continue there.") });
  };

  const doImport = async (f: File) => {
    try {
      await importData(await f.text());
      setMsg({ tone: "ok", text: t("Imported. Your progress on this device was replaced by the file's (sync then merges it with your account, newest wins).") });
    } catch (e) {
      setMsg({ tone: "bad", text: e instanceof Error ? e.message : String(e) });
    }
  };

  const reset = async () => {
    const synced = sync.kind === "ok" || sync.kind === "syncing";
    if (!confirm(synced
      ? t("Delete all progress and saved code on this device AND in your account? Other devices keep their copy until you reset them too. This can't be undone.")
      : t("Delete all progress and saved code on this device? This can't be undone."))) return;
    if (synced && !(await deleteRemote())) {
      setMsg({ tone: "bad", text: t("Couldn't delete the copy in your account, so nothing was deleted. Try again when online.") });
      return;
    }
    await Promise.all([db.progress.clear(), db.code.clear(), db.attempts.clear()]);
    location.hash = "#/";
    location.reload();
  };

  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-2xl flex-col gap-6 px-4 py-6">
        <h1 className="text-2xl font-semibold">{t("Settings")}</h1>
        <section className="rounded-xl border border-line bg-surface p-5" aria-labelledby="lang-h">
          <h2 id="lang-h" className="font-semibold">{t("Language")}</h2>
          <p className="mt-1 text-sm text-muted">{t("The interface language. Problem statements, lessons and system design content stay in English, like the interviews.")}</p>
          <div className="mt-3 flex gap-2" role="group" aria-label={t("Language")}>
            <Button aria-pressed={lang === "es"} variant={lang === "es" ? "primary" : "secondary"} onClick={() => lang !== "es" && setLang("es")}>Español</Button>
            <Button aria-pressed={lang === "en"} variant={lang === "en" ? "primary" : "secondary"} onClick={() => lang !== "en" && setLang("en")}>English</Button>
          </div>
        </section>
        <PlanSection />
        <SyncSection s={sync} notice={signin} />
        <section className="rounded-xl border border-line bg-surface p-5">
          <h2 className="font-semibold">{t("Backup file")}</h2>
          <p className="mt-1 text-sm text-muted">{t("Your progress is always kept in this browser, so the app works offline. You can also save it to a file, or restore from one.")}</p>
          <div className="mt-4 flex flex-wrap gap-2">
            <Button onClick={doExport}>{t("Export progress")}</Button>
            <Button onClick={() => file.current?.click()}>{t("Import progress…")}</Button>
            <a href="#/cheatsheet"><Button>{t("Cheat sheet & solutions export")}</Button></a>
            <input ref={file} type="file" accept="application/json" className="hidden" onChange={(e) => e.target.files?.[0] && doImport(e.target.files[0])} />
          </div>
          {msg && <div className="mt-3"><Chip tone={msg.tone}>{msg.text}</Chip></div>}
        </section>
        <section className="rounded-xl border border-line bg-surface p-5">
          <h2 className="font-semibold">{t("Welcome guide")}</h2>
          <p className="mt-1 text-sm text-muted">{t("The short \"how it works\" card shown on Home before you start.")}</p>
          <Button className="mt-3" onClick={() => { localStorage.removeItem(WELCOME_KEY); location.hash = "#/"; }}>{t("Show it again")}</Button>
        </section>
        <section className="rounded-xl border border-bad/30 bg-surface p-5">
          <h2 className="font-semibold">{t("Reset")}</h2>
          <p className="mt-1 text-sm text-muted">{sync.kind === "ok" ? t("Delete all progress and saved code on this device and in your account.") : t("Delete all progress and saved code on this device.")}</p>
          <Button className="mt-3" onClick={reset}>{t("Delete everything")}</Button>
        </section>
      </main>
    </div>
  );
}

const ago = (at: number) => {
  const s = Math.round((Date.now() - at) / 1000);
  return s < 10 ? t("just now") : s < 60 ? t("{n} s ago", { n: s }) : s < 3600 ? t("{n} min ago", { n: Math.round(s / 60) }) : new Date(at).toLocaleString();
};

function SyncSection({ s, notice }: { s: SyncState; notice: { tone: "ok" | "bad"; text: string } | null }) {
  const user = "user" in s ? s.user : undefined;
  return (
    <section className="rounded-xl border border-line bg-surface p-5" aria-labelledby="sync-h">
      <h2 id="sync-h" className="font-semibold">{t("Account & sync")}</h2>
      {s.kind === "unavailable" || s.kind === "idle" ? (
        <p className="mt-1 text-sm text-muted">
          {t("Sync is off:")} {s.kind === "idle" ? t("checking…") : t(s.why)} {t("Your progress stays in this browser.")}
        </p>
      ) : s.kind === "signed-out" ? (
        <>
          <p className="mt-1 text-sm text-muted">
            {t("Sign in with GitHub to sync progress, saved code and attempts across your devices. Until then everything stays in this browser, and nothing is lost when you sign in: this device's progress is merged into your account.")}
          </p>
          <Button className="mt-3" variant="primary" onClick={signIn}>{t("Sign in with GitHub")}</Button>
        </>
      ) : (
        <>
          <p className="mt-1 text-sm text-muted">
            {t("Signed in as")} <span className="font-medium text-ink">{user ? `@${user}` : "…"}</span> (GitHub). {t("Progress, saved code and attempts sync across your devices automatically; when two devices change the same problem, the newer change wins.")}
          </p>
          <div className="mt-3 flex flex-wrap items-center gap-2">
            {s.kind === "ok" && <Chip tone="ok">{t("Synced {when}", { when: ago(s.lastSync) })}</Chip>}
            {s.kind === "syncing" && <Chip tone="accent">{t("Syncing…")}</Chip>}
            {s.kind === "error" && <Chip tone="bad">{t("Sync failed: {message}", { message: s.message })}</Chip>}
            <Button onClick={() => void syncNow()} disabled={s.kind === "syncing"}>{t("Sync now")}</Button>
            <Button onClick={() => void signOut()}>{t("Sign out")}</Button>
          </div>
        </>
      )}
      {notice && <div className="mt-3"><Chip tone={notice.tone}>{notice.text}</Chip></div>}
    </section>
  );
}

const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((d) => t(d));
const ORDER = [1, 2, 3, 4, 5, 6, 0];
const KIND_LABEL: Record<DayKind, string> = { coding: t("Coding"), design: t("Design"), light: t("Light") };
const NEXT: Record<DayKind, DayKind> = { coding: "design", design: "light", light: "coding" };
const same = (a: Week, b: Week) => a.every((k, i) => k === b[i]);

/** The weekly mix and the interview date (SPEC §9.2, §12.6). */
function PlanSection() {
  const plan = usePlan();
  const progress = useAllProgress();
  const p = pace(progress, plan);
  const [nudge, setNudge] = useState(() => localStorage.getItem(NUDGE_OFF_KEY) !== "1");
  const count = (k: DayKind) => plan.week.filter((x) => x === k).length;
  const setWeek = (week: Week) => setPlan({ ...plan, week });
  return (
    <section className="rounded-xl border border-line bg-surface p-5" aria-labelledby="plan-h">
      <h2 id="plan-h" className="font-semibold">{t("Study plan")}</h2>
      <p className="mt-1 text-sm text-muted">
        {t("Which kind of session each day brings. Tap a day to switch it between coding, system design and light (reviews and drills only).")}{" "}
        {t("Now: {c} coding, {d} design and {l} {light} a week.", { c: count("coding"), d: count("design"), l: count("light"), light: plural("light day", "light days", count("light")) })}
      </p>
      <div className="mt-3 grid grid-cols-7 gap-1.5" role="group" aria-label={t("Weekly mix")}>
        {ORDER.map((d) => {
          const k = plan.week[d];
          return (
            <button key={d} onClick={() => { const w = [...plan.week] as Week; w[d] = NEXT[k]; setWeek(w); }}
              className={cx("flex flex-col items-center gap-1 rounded-lg border px-1 py-2 text-xs",
                k === "coding" ? "border-line bg-raised" : k === "design" ? "border-accent/50 bg-accent/10 text-accent" : "border-ok/40 bg-ok/10 text-ok")}>
              <span className="font-semibold text-ink">{DAYS[d]}</span>
              <span>{KIND_LABEL[k]}</span>
            </button>
          );
        })}
      </div>
      <div className="mt-3 flex flex-wrap gap-2">
        <Button onClick={() => setWeek([...DEFAULT_WEEK] as Week)} disabled={same(plan.week, DEFAULT_WEEK)}>{t("Default mix")}</Button>
        <Button onClick={() => setWeek([...CODING_ONLY_WEEK] as Week)} disabled={same(plan.week, CODING_ONLY_WEEK)}>{t("Coding only")}</Button>
      </div>

      <h3 className="mt-6 text-sm font-semibold">{t("Interview date")}</h3>
      <p className="mt-1 text-sm text-muted">
        {t("Optional. With a date, Today shows how many new problems a coding day needs, reviews from your weakest patterns come first, and if the core list can't fit, new problems come from the Blind 75.")}
      </p>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <input type="date" aria-label={t("Interview date")} value={plan.interviewDate ?? ""}
          min={new Date().toISOString().slice(0, 10)}
          onChange={(e) => setPlan({ ...plan, interviewDate: e.target.value || undefined })}
          className="rounded-md border border-line bg-canvas px-2 py-1.5 text-sm [color-scheme:dark]" />
        {plan.interviewDate && <Button variant="ghost" onClick={() => setPlan({ week: plan.week })}>{t("Clear")}</Button>}
      </div>
      {p && <p className="mt-3 text-sm" role="status"><PaceText p={p} /></p>}

      <h3 className="mt-6 text-sm font-semibold">{t("Stuck nudge")}</h3>
      <label className="mt-2 flex items-start gap-2 text-sm text-muted">
        <input type="checkbox" className="mt-1" checked={nudge} onChange={(e) => { setNudge(e.target.checked); if (e.target.checked) localStorage.removeItem(NUDGE_OFF_KEY); else localStorage.setItem(NUDGE_OFF_KEY, "1"); }} />
        <span>{t("Offer a hint after {m} minutes without changes, or after {n} failed runs on the same kind of test.", { m: IDLE_MINUTES, n: SAME_TAG_FAILS })}</span>
      </label>
    </section>
  );
}

export function PaceText({ p }: { p: NonNullable<ReturnType<typeof pace>> }) {
  if (p.remaining === 0) return <>{t("{n} days to go, and every core problem is solved: keep reviewing.", { n: p.daysLeft })}</>;
  return (
    <>
      {t("{n} days to go ({c} coding days).", { n: p.daysLeft, c: p.codingDays })}{" "}
      {t(p.focus === "blind75" ? "{n} new Blind 75 problems left:" : "{n} new core problems left:", { n: p.remaining })}
      {" "}<strong>{t("{n} per coding day", { n: p.perDay })}</strong>.
      {p.focus === "blind75" && " " + t("The full NeetCode 150 won't fit, so the plan focuses on the Blind 75.")}
      {p.perDay > 2 && " " + t("That's more than a 30-minute session holds; consider longer sessions or more coding days.")}
    </>
  );
}
