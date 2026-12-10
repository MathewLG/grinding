// Cross-device sync. The app stays offline-first: everything is read and written in IndexedDB, and this module
// exchanges the whole (small) dataset with the Worker's /api/sync when online. You sign in
// with GitHub (the Worker's /api/login), which leaves an HttpOnly session cookie that these requests carry.
import { useEffect, useState } from "react";
import { db, notify, onLocalWrite, type Attempt, type ProblemProgress, type Question, type SavedCode } from "./db";
import { attemptKey, cleanDoc, type SyncDoc } from "./merge";

export type SyncState =
  | { kind: "idle" } // not tried yet
  | { kind: "unavailable"; why: string } // no sync server (local dev, offline, or not configured)
  | { kind: "signed-out" } // sync is available on this site but this device isn't signed in (or the session expired)
  | { kind: "syncing"; user?: string; lastSync?: number }
  | { kind: "ok"; user: string; lastSync: number }
  | { kind: "error"; user?: string; message: string };

const API = "/api/sync";
let state: SyncState = { kind: "idle" };
const subs = new Set<(s: SyncState) => void>();
const set = (s: SyncState) => { state = s; subs.forEach((fn) => fn(s)); };
const userOf = (s: SyncState) => ("user" in s ? s.user : undefined);

async function localDoc(): Promise<SyncDoc> {
  const [progress, code, attempts, questions] = await Promise.all([
    db.progress.toArray(), db.code.toArray(), db.attempts.toArray(), db.questions.toArray()]);
  return cleanDoc({ progress, code, attempts, questions });
}

/** Write the merged server document into IndexedDB wherever it is newer than (or missing from) the local copy. */
async function applyRemote(doc: SyncDoc) {
  let changed = false;
  await db.transaction("rw", [db.progress, db.code, db.attempts, db.questions], async () => {
    const [progress, code, attempts, questions] = await Promise.all([
      db.progress.toArray(), db.code.toArray(), db.attempts.toArray(), db.questions.toArray()]);
    const newer = <T extends { id: string; updatedAt: number }>(local: T[], remote: T[]) => {
      const have = new Map(local.map((r) => [r.id, r.updatedAt]));
      return remote.filter((r) => (have.get(r.id) ?? -Infinity) < r.updatedAt);
    };
    const p = newer(progress, doc.progress as unknown as ProblemProgress[]);
    const c = newer(code, doc.code as unknown as SavedCode[]);
    const q = newer(questions, doc.questions as unknown as Question[]);
    const known = new Set(attempts.map((a) => attemptKey(a)));
    const a = (doc.attempts as unknown as Attempt[]).filter((r) => !known.has(attemptKey(r)));
    if (p.length) await db.progress.bulkPut(p);
    if (c.length) await db.code.bulkPut(c);
    if (q.length) await db.questions.bulkPut(q);
    if (a.length) await db.attempts.bulkAdd(a.map(({ id: _id, ...rest }) => rest));
    changed = p.length + c.length + a.length + q.length > 0;
  });
  if (changed) notify();
}

async function call(method: "PUT" | "DELETE", body?: string): Promise<{ user: string; doc: SyncDoc } | null> {
  let r: Response;
  try {
    r = await fetch(API, {
      method,
      body,
      headers: body ? { "content-type": "application/json" } : undefined,
      credentials: "same-origin",
      cache: "no-store",
    });
  } catch {
    set({ kind: "unavailable", why: navigator.onLine ? "The sync server could not be reached." : "You're offline." });
    return null;
  }
  if (r.status === 401) { set({ kind: "signed-out" }); return null; }
  const isJson = (r.headers.get("content-type") ?? "").includes("application/json");
  if (!isJson || r.status === 404 || r.status === 405) { set({ kind: "unavailable", why: "This copy of the app has no sync server." }); return null; }
  const data = (await r.json().catch(() => ({}))) as { user?: string; doc?: unknown; error?: string };
  if (r.status === 503) { set({ kind: "unavailable", why: data.error ?? "Sync is not configured." }); return null; }
  if (!r.ok || !data.user) { set({ kind: "error", user: userOf(state), message: data.error ?? `HTTP ${r.status}` }); return null; }
  return { user: data.user, doc: cleanDoc(data.doc) };
}

let running: Promise<void> | null = null;
let again = false;

/** Upload everything local, receive the merged result, and apply what's new. Safe to call often. */
export function syncNow(): Promise<void> {
  if (running) { again = true; return running; }
  running = (async () => {
    do {
      again = false;
      set({ kind: "syncing", user: userOf(state), lastSync: "lastSync" in state ? state.lastSync : undefined });
      const res = await call("PUT", JSON.stringify(await localDoc()));
      if (!res) break;
      await applyRemote(res.doc);
      set({ kind: "ok", user: res.user, lastSync: Date.now() });
    } while (again);
  })().finally(() => { running = null; });
  return running;
}

/** Delete the copy stored in the account (used by "Delete everything"). Returns false if it couldn't. */
export async function deleteRemote(): Promise<boolean> {
  if (state.kind === "unavailable" || state.kind === "idle" || state.kind === "signed-out") return true;
  const res = await call("DELETE");
  if (res) set({ kind: "ok", user: res.user, lastSync: Date.now() });
  return !!res;
}

/** Start the GitHub sign-in (a full-page navigation; GitHub sends you back to Settings). */
export function signIn() {
  location.href = "/api/login";
}

export async function signOut() {
  await fetch("/api/logout", { method: "POST", credentials: "same-origin" }).catch(() => undefined);
  set({ kind: "signed-out" });
}

/** The outcome of a sign-in redirect (?signin=ok|denied|expired|failed). Read at load and removed from the URL. */
const signInResult = new URLSearchParams(location.search).get("signin");
if (signInResult) history.replaceState(null, "", location.pathname + location.hash);
export const takeSignInResult = (): string | null => signInResult;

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
  onLocalWrite(() => { if (hasServer() && state.kind !== "signed-out") soon(); });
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
