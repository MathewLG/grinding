// Cross-device sync. The app stays offline-first: everything is read and written in IndexedDB, and this module
// exchanges the whole (small) dataset with the Worker's /api/sync when online. Login is handled by Cloudflare Access
// in front of the site, so a request either carries a valid session or is redirected to the login page.
import { useEffect, useState } from "react";
import { db, notify, onLocalWrite, type Attempt, type ProblemProgress, type SavedCode } from "./db";
import { attemptKey, cleanDoc, type SyncDoc } from "./merge";

export type SyncState =
  | { kind: "idle" } // not tried yet
  | { kind: "unavailable"; why: string } // no sync server (local dev, offline, or not configured)
  | { kind: "signed-out" } // the login session expired
  | { kind: "syncing"; email?: string; lastSync?: number }
  | { kind: "ok"; email: string; lastSync: number }
  | { kind: "error"; email?: string; message: string };

const API = "/api/sync";
let state: SyncState = { kind: "idle" };
const subs = new Set<(s: SyncState) => void>();
const set = (s: SyncState) => { state = s; subs.forEach((fn) => fn(s)); };
const emailOf = (s: SyncState) => ("email" in s ? s.email : undefined);

async function localDoc(): Promise<SyncDoc> {
  const [progress, code, attempts] = await Promise.all([db.progress.toArray(), db.code.toArray(), db.attempts.toArray()]);
  return cleanDoc({ progress, code, attempts });
}

/** Write the merged server document into IndexedDB wherever it is newer than (or missing from) the local copy. */
async function applyRemote(doc: SyncDoc) {
  let changed = false;
  await db.transaction("rw", db.progress, db.code, db.attempts, async () => {
    const [progress, code, attempts] = await Promise.all([db.progress.toArray(), db.code.toArray(), db.attempts.toArray()]);
    const newer = <T extends { id: string; updatedAt: number }>(local: T[], remote: T[]) => {
      const have = new Map(local.map((r) => [r.id, r.updatedAt]));
      return remote.filter((r) => (have.get(r.id) ?? -Infinity) < r.updatedAt);
    };
    const p = newer(progress, doc.progress as unknown as ProblemProgress[]);
    const c = newer(code, doc.code as unknown as SavedCode[]);
    const known = new Set(attempts.map((a) => attemptKey(a)));
    const a = (doc.attempts as unknown as Attempt[]).filter((r) => !known.has(attemptKey(r)));
    if (p.length) await db.progress.bulkPut(p);
    if (c.length) await db.code.bulkPut(c);
    if (a.length) await db.attempts.bulkAdd(a.map(({ id: _id, ...rest }) => rest));
    changed = p.length + c.length + a.length > 0;
  });
  if (changed) notify();
}

async function call(method: "PUT" | "DELETE", body?: string): Promise<{ email: string; doc: SyncDoc } | null> {
  let r: Response;
  try {
    r = await fetch(API, {
      method,
      body,
      headers: body ? { "content-type": "application/json" } : undefined,
      credentials: "same-origin",
      redirect: "manual", // an expired Access session answers with a redirect to the login page
      cache: "no-store",
    });
  } catch {
    set({ kind: "unavailable", why: navigator.onLine ? "The sync server could not be reached." : "You're offline." });
    return null;
  }
  if (r.type === "opaqueredirect" || r.status === 401 || r.status === 403) { set({ kind: "signed-out" }); return null; }
  const isJson = (r.headers.get("content-type") ?? "").includes("application/json");
  if (!isJson || r.status === 404 || r.status === 405) { set({ kind: "unavailable", why: "This copy of the app has no sync server." }); return null; }
  const data = (await r.json().catch(() => ({}))) as { email?: string; doc?: unknown; error?: string };
  if (r.status === 503) { set({ kind: "unavailable", why: data.error ?? "Sync is not configured." }); return null; }
  if (!r.ok || !data.email) { set({ kind: "error", email: emailOf(state), message: data.error ?? `HTTP ${r.status}` }); return null; }
  return { email: data.email, doc: cleanDoc(data.doc) };
}

let running: Promise<void> | null = null;
let again = false;

/** Upload everything local, receive the merged result, and apply what's new. Safe to call often. */
export function syncNow(): Promise<void> {
  if (running) { again = true; return running; }
  running = (async () => {
    do {
      again = false;
      set({ kind: "syncing", email: emailOf(state), lastSync: "lastSync" in state ? state.lastSync : undefined });
      const res = await call("PUT", JSON.stringify(await localDoc()));
      if (!res) break;
      await applyRemote(res.doc);
      set({ kind: "ok", email: res.email, lastSync: Date.now() });
    } while (again);
  })().finally(() => { running = null; });
  return running;
}

/** Delete the copy stored in the account (used by "Delete everything"). Returns false if it couldn't. */
export async function deleteRemote(): Promise<boolean> {
  if (state.kind === "unavailable" || state.kind === "idle") return true;
  const res = await call("DELETE");
  if (res) set({ kind: "ok", email: res.email, lastSync: Date.now() });
  return !!res;
}

let timer: ReturnType<typeof setTimeout> | undefined;
let pending = false;
const soon = (ms = 3000) => {
  clearTimeout(timer);
  pending = true;
  timer = setTimeout(() => { pending = false; void syncNow(); }, ms);
};
/** False when this copy of the app has no sync server at all (local dev, or not configured): don't keep trying. */
const hasServer = () => !(state.kind === "unavailable" && !state.why.startsWith("You're offline") && !state.why.includes("reached"));

/** Start background sync: at launch, a few seconds after local changes, when back online, and when the tab returns. */
export function startSync() {
  void syncNow();
  onLocalWrite(() => { if (hasServer()) soon(); });
  window.addEventListener("online", () => { if (hasServer()) soon(0); });
  document.addEventListener("visibilitychange", () => {
    if (!hasServer() || state.kind === "signed-out") return;
    if (document.visibilityState === "visible") soon(0); // pick up changes made on another device
    else if (pending) { clearTimeout(timer); pending = false; void syncNow(); } // flush before the tab sleeps
  });
}

export function useSyncState(): SyncState {
  const [s, setS] = useState(state);
  useEffect(() => { subs.add(setS); setS(state); return () => { subs.delete(setS); }; }, []);
  return s;
}
