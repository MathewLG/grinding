import { useRef, useState } from "react";

const SIGNIN_MESSAGES: Record<string, { tone: "ok" | "bad"; text: string }> = {
  ok: { tone: "ok", text: "Signed in with GitHub. Your progress now syncs across devices." },
  denied: { tone: "bad", text: "That GitHub account isn't allowed to sign in here." },
  expired: { tone: "bad", text: "The sign-in took too long or was started elsewhere. Please try again." },
  failed: { tone: "bad", text: "GitHub sign-in failed. Please try again." },
};
import { db, exportData, importData } from "../lib/db";
import { deleteRemote, signIn, signOut, syncNow, takeSignInResult, useSyncState, type SyncState } from "../lib/sync";
import { TopBar } from "../components/Shell";
import { Button, Chip } from "../components/ui";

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
    setMsg({ tone: "ok", text: "Exported. Import this file on another device to continue there." });
  };

  const doImport = async (f: File) => {
    try {
      await importData(await f.text());
      setMsg({ tone: "ok", text: "Imported. Your progress on this device was replaced by the file's (sync then merges it with your account, newest wins)." });
    } catch (e) {
      setMsg({ tone: "bad", text: e instanceof Error ? e.message : String(e) });
    }
  };

  const reset = async () => {
    const synced = sync.kind === "ok" || sync.kind === "syncing";
    if (!confirm(synced
      ? "Delete all progress and saved code on this device AND in your account? Other devices keep their copy until you reset them too. This can't be undone."
      : "Delete all progress and saved code on this device? This can't be undone.")) return;
    if (synced && !(await deleteRemote())) {
      setMsg({ tone: "bad", text: "Couldn't delete the copy in your account, so nothing was deleted. Try again when online." });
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
        <h1 className="text-2xl font-semibold">Settings</h1>
        <SyncSection s={sync} notice={signin} />
        <section className="rounded-xl border border-line bg-surface p-5">
          <h2 className="font-semibold">Backup file</h2>
          <p className="mt-1 text-sm text-muted">Your progress is always kept in this browser, so the app works offline. You can also save it to a file, or restore from one.</p>
          <div className="mt-4 flex flex-wrap gap-2">
            <Button onClick={doExport}>Export progress</Button>
            <Button onClick={() => file.current?.click()}>Import progress…</Button>
            <input ref={file} type="file" accept="application/json" className="hidden" onChange={(e) => e.target.files?.[0] && doImport(e.target.files[0])} />
          </div>
          {msg && <div className="mt-3"><Chip tone={msg.tone}>{msg.text}</Chip></div>}
        </section>
        <section className="rounded-xl border border-bad/30 bg-surface p-5">
          <h2 className="font-semibold">Reset</h2>
          <p className="mt-1 text-sm text-muted">Delete all progress and saved code on this device{sync.kind === "ok" ? " and in your account" : ""}.</p>
          <Button className="mt-3" onClick={reset}>Delete everything</Button>
        </section>
      </main>
    </div>
  );
}

const ago = (t: number) => {
  const s = Math.round((Date.now() - t) / 1000);
  return s < 10 ? "just now" : s < 60 ? `${s} s ago` : s < 3600 ? `${Math.round(s / 60)} min ago` : new Date(t).toLocaleString();
};

function SyncSection({ s, notice }: { s: SyncState; notice: { tone: "ok" | "bad"; text: string } | null }) {
  const user = "user" in s ? s.user : undefined;
  return (
    <section className="rounded-xl border border-line bg-surface p-5" aria-labelledby="sync-h">
      <h2 id="sync-h" className="font-semibold">Account &amp; sync</h2>
      {s.kind === "unavailable" || s.kind === "idle" ? (
        <p className="mt-1 text-sm text-muted">
          Sync is off: {s.kind === "idle" ? "checking…" : s.why} Your progress stays in this browser.
        </p>
      ) : s.kind === "signed-out" ? (
        <>
          <p className="mt-1 text-sm text-muted">
            Sign in with GitHub to sync progress, saved code and attempts across your devices. Until then everything
            stays in this browser, and nothing is lost when you sign in: this device's progress is merged into your account.
          </p>
          <Button className="mt-3" variant="primary" onClick={signIn}>Sign in with GitHub</Button>
        </>
      ) : (
        <>
          <p className="mt-1 text-sm text-muted">
            Signed in as <span className="font-medium text-ink">{user ? `@${user}` : "…"}</span> (GitHub). Progress, saved
            code and attempts sync across your devices automatically; when two devices change the same problem, the newer
            change wins.
          </p>
          <div className="mt-3 flex flex-wrap items-center gap-2">
            {s.kind === "ok" && <Chip tone="ok">Synced {ago(s.lastSync)}</Chip>}
            {s.kind === "syncing" && <Chip tone="accent">Syncing…</Chip>}
            {s.kind === "error" && <Chip tone="bad">Sync failed: {s.message}</Chip>}
            <Button onClick={() => void syncNow()} disabled={s.kind === "syncing"}>Sync now</Button>
            <Button onClick={() => void signOut()}>Sign out</Button>
          </div>
        </>
      )}
      {notice && <div className="mt-3"><Chip tone={notice.tone}>{notice.text}</Chip></div>}
    </section>
  );
}
