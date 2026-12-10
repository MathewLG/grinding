import { useSyncState } from "../lib/sync";
import type { ReactNode } from "react";
import { href } from "../lib/router";

/** A small dot beside Settings: green synced, pulsing while syncing, red when it failed. */
function SyncDot() {
  const s = useSyncState();
  if (s.kind === "idle" || s.kind === "unavailable" || s.kind === "signed-out") return null;
  const [cls, label] =
    s.kind === "ok" ? ["bg-ok", `Synced as @${s.user}`]
    : s.kind === "syncing" ? ["bg-accent animate-pulse", "Syncing…"]
    : ["bg-bad", `Sync failed: ${s.message}`];
  return <span role="img" aria-label={label} title={label} className={`inline-block h-2 w-2 rounded-full ${cls}`} />;
}

export function TopBar({ children }: { children?: ReactNode }) {
  return (
    <header className="sticky top-0 z-20 border-b border-line bg-canvas/90 backdrop-blur">
      <div className="mx-auto flex h-12 max-w-6xl items-center gap-3 px-4">
        <a href={href.home()} className="flex items-center gap-2 font-semibold tracking-tight">
          <svg viewBox="0 0 32 32" className="h-6 w-6" aria-hidden="true"><rect width="32" height="32" rx="7" fill="#38bdf8" /><path d="M9 21l5-10 4 7 3-4 3 7" stroke="#0d1117" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
          Grinding
        </a>
        <div className="ml-auto flex items-center gap-1">{children}</div>
        <a href={href.today()} className="rounded-md px-2 py-1 text-sm text-muted hover:bg-raised hover:text-ink">Today</a>
        <a href={href.inbox()} className="hidden rounded-md px-2 py-1 text-sm text-muted hover:bg-raised hover:text-ink sm:inline">Inbox</a>
        <a href={href.settings()} className="flex items-center gap-1.5 rounded-md px-2 py-1 text-sm text-muted hover:bg-raised hover:text-ink">
          <SyncDot />
          Settings
        </a>
      </div>
    </header>
  );
}
