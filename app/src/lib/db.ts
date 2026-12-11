import { t } from "./i18n";
import Dexie, { type Table } from "dexie";
import { useEffect, useState } from "react";
import { review, suggestedGrade, type Grade, type SrsCard } from "./srs";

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
  /** Spaced repetition (SPEC §9.1). cardBefore lets the self-rating after a solve replace the suggested grade. */
  card?: SrsCard;
  cardBefore?: SrsCard;
  lastGrade?: Grade;
  /** Failed submits and the first run in the current attempt cycle, for the suggested grade. */
  fails?: number;
  cycleStart?: number;
  /** Parked by the daily session's overflow rule: comes back first tomorrow. */
  parkedAt?: number;
  updatedAt: number;
}

export interface SavedCode { id: string; code: string; updatedAt: number }
export interface Attempt {
  id?: number; problemId: string; at: number; mode: "run" | "submit" | "review"; status: string; passed: number; total: number; rung: number;
  /** Reviews only: the format (pattern-id, approach, parsons, spot-bug, complexity, resolve) and the grade 1–4. */
  format?: string;
  grade?: number;
  /** Failed runs and submits: the edge-case tags of the failing tests, and the best-matching known mistake's id. */
  failedTags?: string[];
  mistake?: string;
}
/** "I still don't get…" (SPEC §11.2). Deleting sets `deleted` so other devices learn about it. */
export interface Question { id: string; problemId: string; text: string; createdAt: number; updatedAt: number; resolved?: boolean; deleted?: boolean }

class GrindingDB extends Dexie {
  progress!: Table<ProblemProgress, string>;
  code!: Table<SavedCode, string>;
  attempts!: Table<Attempt, number>;
  questions!: Table<Question, string>;

  constructor() {
    super("grinding");
    this.version(1).stores({ progress: "id, status, updatedAt", code: "id", attempts: "++id, problemId, at" });
    this.version(2).stores({ questions: "id, problemId, updatedAt" });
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
  if (a.mode !== "submit") {
    const p = await getProgress(a.problemId);
    if (p.cycleStart === undefined) await updateProgress(a.problemId, () => ({ cycleStart: a.at }));
    else { notify(); wrote(); }
    return;
  }
  await updateProgress(a.problemId, (p) => {
    const cycleStart = p.cycleStart ?? a.at;
    if (!accepted) return { attempts: p.attempts + 1, fails: (p.fails ?? 0) + 1, cycleStart, status: p.status === "new" ? "attempted" : p.status };
    const unaided = p.rung === 0;
    const now = Date.now();
    // Mastered = an unaided solve on a later day than the first solve (SPEC §8).
    const laterDay = p.firstSolvedAt !== undefined && new Date(now).toDateString() !== new Date(p.firstSolvedAt).toDateString();
    let status: Status = p.rung >= 5 ? "learned" : "solved";
    if (unaided && (laterDay || p.status === "mastered")) status = "mastered";
    if (p.status === "mastered" && !unaided) status = "solved";
    const grade = suggestedGrade(p.rung, p.fails ?? 0, (now - cycleStart) / 60000);
    return {
      attempts: p.attempts + 1,
      solvedCount: p.solvedCount + 1,
      unaidedSolves: p.unaidedSolves + (unaided ? 1 : 0),
      firstSolvedAt: p.firstSolvedAt ?? now,
      lastSolvedAt: now,
      status,
      cardBefore: p.card,
      card: review(p.card, grade, now),
      lastGrade: grade,
      fails: 0,
      cycleStart: undefined,
      parkedAt: undefined,
    };
  });
}

/** The learner's own rating after a solve replaces the suggested one. */
export function regradeSolve(id: string, grade: Grade) {
  return updateProgress(id, (p) => ({ card: review(p.cardBefore, grade, p.lastSolvedAt ?? Date.now()), lastGrade: grade }));
}

/** A review in a fast format (SPEC §9.1). Formats about the problem's solution move its schedule; the pattern-ID
 * drill only feeds pattern-recognition accuracy. */
export async function recordReview(problemId: string, format: string, grade: Grade, moveCard = true, score?: { passed: number; total: number }) {
  const now = Date.now();
  await db.attempts.add({ problemId, at: now, mode: "review", status: format, passed: score?.passed ?? (grade >= 3 ? 1 : 0), total: score?.total ?? 1, rung: 0, format, grade });
  if (moveCard) await updateProgress(problemId, (p) => ({ cardBefore: p.card, card: review(p.card, grade, now), lastGrade: grade }));
  else { notify(); wrote(); }
}

export function park(id: string) {
  return updateProgress(id, () => ({ parkedAt: Date.now() }));
}

/** Start a fresh attempt cycle (e.g. a retry from scratch): resets the rung, keeps history. */
export function startFresh(id: string) {
  return updateProgress(id, () => ({ rung: 0, fails: 0, cycleStart: undefined }));
}

export function useAttempts(filter?: (a: Attempt) => boolean): Attempt[] {
  const [rows, setRows] = useState<Attempt[]>([]);
  useEffect(() => {
    let alive = true;
    const load = () => db.attempts.toArray().then((r) => alive && setRows(filter ? r.filter(filter) : r));
    load();
    const off = onDbChange(load);
    return () => { alive = false; off(); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return rows;
}

// ---- questions inbox ----
export async function addQuestion(problemId: string, text: string) {
  const now = Date.now();
  await db.questions.put({ id: `${problemId}-${now.toString(36)}`, problemId, text, createdAt: now, updatedAt: now });
  notify();
  wrote();
}

export async function updateQuestion(id: string, patch: Partial<Question>) {
  const q = await db.questions.get(id);
  if (!q) return;
  await db.questions.put({ ...q, ...patch, updatedAt: Date.now() });
  notify();
  wrote();
}

export function useQuestions(): Question[] {
  const [rows, setRows] = useState<Question[]>([]);
  useEffect(() => {
    let alive = true;
    const load = () => db.questions.toArray().then((r) => alive && setRows(r.filter((q) => !q.deleted).sort((a, b) => b.createdAt - a.createdAt)));
    load();
    const off = onDbChange(load);
    return () => { alive = false; off(); };
  }, []);
  return rows;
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
  const [progress, code, attempts, questions] = await Promise.all([
    db.progress.toArray(), db.code.toArray(), db.attempts.toArray(), db.questions.toArray()]);
  return JSON.stringify({ app: "grinding", version: 2, exportedAt: new Date().toISOString(), progress, code, attempts, questions }, null, 2);
}

export async function importData(json: string) {
  const data = JSON.parse(json);
  if (data.app !== "grinding") throw new Error(t("Not a Grinding export file"));
  await db.transaction("rw", [db.progress, db.code, db.attempts, db.questions], async () => {
    await Promise.all([db.progress.clear(), db.code.clear(), db.attempts.clear(), db.questions.clear()]);
    await db.progress.bulkPut(data.progress ?? []);
    await db.code.bulkPut(data.code ?? []);
    await db.attempts.bulkPut(data.attempts ?? []);
    await db.questions.bulkPut(data.questions ?? []);
  });
  notify();
  wrote();
}
