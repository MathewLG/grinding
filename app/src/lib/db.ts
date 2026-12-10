import Dexie, { type Table } from "dexie";
import { useEffect, useState } from "react";

export type Status = "new" | "attempted" | "learned" | "solved" | "mastered";

export interface ProblemProgress {
  id: string;
  status: Status;
  rung: number; // highest support rung used in the current attempt cycle (0 = unaided)
  attempts: number; // submits
  solvedCount: number;
  unaidedSolves: number;
  firstSolvedAt?: number;
  lastSolvedAt?: number;
  patternGuess?: string;
  updatedAt: number;
}

export interface SavedCode { id: string; code: string; updatedAt: number }
export interface Attempt { id?: number; problemId: string; at: number; mode: "run" | "submit"; status: string; passed: number; total: number; rung: number }

class GrindingDB extends Dexie {
  progress!: Table<ProblemProgress, string>;
  code!: Table<SavedCode, string>;
  attempts!: Table<Attempt, number>;

  constructor() {
    super("grinding");
    this.version(1).stores({ progress: "id, status, updatedAt", code: "id", attempts: "++id, problemId, at" });
  }
}

export const db = new GrindingDB();

export function emptyProgress(id: string): ProblemProgress {
  return { id, status: "new", rung: 0, attempts: 0, solvedCount: 0, unaidedSolves: 0, updatedAt: Date.now() };
}

// Tiny change bus so React views re-read after writes (avoids pulling in dexie-react-hooks).
const listeners = new Set<() => void>();
export const onDbChange = (fn: () => void) => { listeners.add(fn); return () => { listeners.delete(fn); }; };
export const notify = () => listeners.forEach((fn) => fn());

// Local writes (not data pulled in by sync) also tell the sync module there is something to upload.
const writeListeners = new Set<() => void>();
export const onLocalWrite = (fn: () => void) => { writeListeners.add(fn); return () => { writeListeners.delete(fn); }; };
const wrote = () => writeListeners.forEach((fn) => fn());

export async function getProgress(id: string): Promise<ProblemProgress> {
  return (await db.progress.get(id)) ?? emptyProgress(id);
}

export async function updateProgress(id: string, patch: (p: ProblemProgress) => Partial<ProblemProgress>) {
  const current = await getProgress(id);
  await db.progress.put({ ...current, ...patch(current), updatedAt: Date.now() });
  notify();
  wrote();
}

/** Climb the support ladder; never goes down within an attempt cycle. */
export function climbTo(id: string, rung: number) {
  return updateProgress(id, (p) => ({ rung: Math.max(p.rung, rung), status: p.status === "new" ? "attempted" : p.status }));
}

export async function recordAttempt(a: Omit<Attempt, "id">, accepted: boolean) {
  await db.attempts.add(a);
  if (a.mode !== "submit") { notify(); return wrote(); }
  await updateProgress(a.problemId, (p) => {
    if (!accepted) return { attempts: p.attempts + 1, status: p.status === "new" ? "attempted" : p.status };
    const unaided = p.rung === 0;
    const now = Date.now();
    // Mastered = an unaided solve on a later day than the first solve (SPEC §8).
    const laterDay = p.firstSolvedAt !== undefined && new Date(now).toDateString() !== new Date(p.firstSolvedAt).toDateString();
    let status: Status = p.rung >= 5 ? "learned" : "solved";
    if (unaided && (laterDay || p.status === "mastered")) status = "mastered";
    if (p.status === "mastered" && !unaided) status = "solved";
    return {
      attempts: p.attempts + 1,
      solvedCount: p.solvedCount + 1,
      unaidedSolves: p.unaidedSolves + (unaided ? 1 : 0),
      firstSolvedAt: p.firstSolvedAt ?? now,
      lastSolvedAt: now,
      status,
    };
  });
}

/** Start a fresh attempt cycle (e.g. a retry from scratch): resets the rung, keeps history. */
export function startFresh(id: string) {
  return updateProgress(id, () => ({ rung: 0 }));
}

export function useProgress(id: string): ProblemProgress {
  const [p, setP] = useState<ProblemProgress>(() => emptyProgress(id));
  useEffect(() => {
    let alive = true;
    const load = () => getProgress(id).then((v) => alive && setP(v));
    load();
    const off = onDbChange(load);
    return () => { alive = false; off(); };
  }, [id]);
  return p;
}

export function useAllProgress(): Record<string, ProblemProgress> {
  const [all, setAll] = useState<Record<string, ProblemProgress>>({});
  useEffect(() => {
    let alive = true;
    const load = () => db.progress.toArray().then((rows) => alive && setAll(Object.fromEntries(rows.map((r) => [r.id, r]))));
    load();
    const off = onDbChange(load);
    return () => { alive = false; off(); };
  }, []);
  return all;
}

export async function loadCode(id: string): Promise<string | undefined> {
  return (await db.code.get(id))?.code;
}

export async function saveCode(id: string, code: string) {
  await db.code.put({ id, code, updatedAt: Date.now() });
  wrote();
}

export async function exportData(): Promise<string> {
  const [progress, code, attempts] = await Promise.all([db.progress.toArray(), db.code.toArray(), db.attempts.toArray()]);
  return JSON.stringify({ app: "grinding", version: 1, exportedAt: new Date().toISOString(), progress, code, attempts }, null, 2);
}

export async function importData(json: string) {
  const data = JSON.parse(json);
  if (data.app !== "grinding") throw new Error("Not a Grinding export file");
  await db.transaction("rw", db.progress, db.code, db.attempts, async () => {
    await Promise.all([db.progress.clear(), db.code.clear(), db.attempts.clear()]);
    await db.progress.bulkPut(data.progress ?? []);
    await db.code.bulkPut(data.code ?? []);
    await db.attempts.bulkPut(data.attempts ?? []);
  });
  notify();
  wrote();
}
