import { t } from "../lib/i18n";
import { useSyncState } from "../lib/sync";
import { useEffect, useState, type ReactNode } from "react";
import { applyUpdate, onUpdateReady } from "../pwa/register";
import { href } from "../lib/router";
import { openPalette } from "./CommandPalette";

/** A small dot beside Settings: green synced, pulsing while syncing, red when it failed. */
function SyncDot() {
  const s = useSyncState();
  if (s.kind === "idle" || s.kind === "unavailable" || s.kind === "signed-out") return null;
  const [cls, label] =
    s.kind === "ok" ? ["bg-ok", t("Synced as @{user}", { user: s.user })]
    : s.kind === "syncing" ? ["bg-accent animate-pulse", t("Syncing…")]
    : ["bg-bad", t("Sync failed: {message}", { message: s.message })];
  return <span role="img" aria-label={label} title={label} className={`inline-block h-2 w-2 rounded-full ${cls}`} />;
}

/** Shown when a new deploy has been downloaded; reloading switches to it (the editor saves drafts as you type). */
function UpdateButton() {
  const [ready, setReady] = useState(false);
  useEffect(() => onUpdateReady(setReady), []);
  if (!ready) return null;
  return <button onClick={applyUpdate} className="rounded-md border border-accent/50 px-2 py-0.5 text-xs text-accent hover:bg-accent/10">{t("Update ready: reload")}</button>;
}

export function TopBar({ children }: { children?: ReactNode }) {
  return (
    <header className="sticky top-0 z-20 border-b border-line bg-canvas/90 backdrop-blur">
      <div className="mx-auto flex h-12 max-w-6xl items-center gap-3 px-4">
        <a href={href.home()} className="flex items-center gap-2 font-semibold tracking-tight">
          <svg viewBox="0 0 32 32" className="h-6 w-6" aria-hidden="true"><rect width="32" height="32" rx="7" fill="#38bdf8" /><path d="M9 21l5-10 4 7 3-4 3 7" stroke="#0d1117" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
          Grinding
        </a>
        <div className="ml-auto flex items-center gap-1">{children}<UpdateButton /></div>
        <SearchButton />
        <a href={href.today()} className="rounded-md px-2 py-1 text-sm text-muted transition-colors duration-150 hover:bg-raised hover:text-ink">{t("Today")}</a>
        <a href={href.stats()} className="hidden rounded-md px-2 py-1 text-sm text-muted transition-colors duration-150 hover:bg-raised hover:text-ink sm:inline">{t("Stats")}</a>
        <a href={href.inbox()} className="hidden rounded-md px-2 py-1 text-sm text-muted transition-colors duration-150 hover:bg-raised hover:text-ink sm:inline">{t("Inbox")}</a>
        <a href={href.settings()} className="flex items-center gap-1.5 rounded-md px-2 py-1 text-sm text-muted transition-colors duration-150 hover:bg-raised hover:text-ink">
          <SyncDot />
          {t("Settings")}
        </a>
      </div>
    </header>
  );
}

const isMac = typeof navigator !== "undefined" && /Mac|iPhone|iPad/.test(navigator.platform);

/** Opens the command palette; the shortcut is shown on wide screens. */
export function SearchButton() {
  return (
    <button onClick={openPalette} title={`${t("Search")} (${isMac ? "⌘" : "Ctrl+"}K)`}
      className="flex items-center gap-2 rounded-md px-2 py-1 text-sm text-muted transition-colors duration-150 hover:bg-raised hover:text-ink">
      <svg viewBox="0 0 16 16" className="h-4 w-4" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8"><circle cx="7" cy="7" r="4.5" /><path d="M10.5 10.5 14 14" strokeLinecap="round" /></svg>
      <span className="sr-only">{t("Search")}</span>
      <kbd className="hidden rounded border border-line px-1 font-mono text-[10px] text-faint md:inline">{isMac ? "⌘K" : "Ctrl K"}</kbd>
    </button>
  );
}
