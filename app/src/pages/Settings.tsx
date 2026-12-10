import { useRef, useState } from "react";
import { db, exportData, importData } from "../lib/db";
import { TopBar } from "../components/Shell";
import { Button, Chip } from "../components/ui";

export function Settings() {
  const [msg, setMsg] = useState<{ tone: "ok" | "bad"; text: string } | null>(null);
  const file = useRef<HTMLInputElement>(null);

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
      setMsg({ tone: "ok", text: "Imported. Your progress on this device was replaced by the file's." });
    } catch (e) {
      setMsg({ tone: "bad", text: e instanceof Error ? e.message : String(e) });
    }
  };

  const reset = async () => {
    if (!confirm("Delete all progress and saved code on this device? This can't be undone.")) return;
    await Promise.all([db.progress.clear(), db.code.clear(), db.attempts.clear()]);
    location.hash = "#/";
    location.reload();
  };

  return (
    <div className="min-h-full">
      <TopBar />
      <main className="mx-auto flex max-w-2xl flex-col gap-6 px-4 py-6">
        <h1 className="text-2xl font-semibold">Settings</h1>
        <section className="rounded-xl border border-line bg-surface p-5">
          <h2 className="font-semibold">Your data</h2>
          <p className="mt-1 text-sm text-muted">Everything is stored only in this browser. There is no account and no server. To move between devices, export here and import on the other device.</p>
          <div className="mt-4 flex flex-wrap gap-2">
            <Button onClick={doExport}>Export progress</Button>
            <Button onClick={() => file.current?.click()}>Import progress…</Button>
            <input ref={file} type="file" accept="application/json" className="hidden" onChange={(e) => e.target.files?.[0] && doImport(e.target.files[0])} />
          </div>
          {msg && <div className="mt-3"><Chip tone={msg.tone}>{msg.text}</Chip></div>}
        </section>
        <section className="rounded-xl border border-bad/30 bg-surface p-5">
          <h2 className="font-semibold">Reset</h2>
          <p className="mt-1 text-sm text-muted">Delete all progress and saved code on this device.</p>
          <Button className="mt-3" onClick={reset}>Delete everything</Button>
        </section>
      </main>
    </div>
  );
}
