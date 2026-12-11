// The 30-minute daily session (SPEC §9.2): warm-up reviews, one main problem, a wrap-up flashcard.
import { t } from "./i18n";
import { extendedUnlock, patterns, problems } from "../content";
import type { Attempt, ProblemProgress } from "./db";
import { DAY, dueAt, isDue, masteryLevel } from "./srs";
import { predictions } from "../components/viz/predict";
import { getPlan, type Plan } from "./plan";
import { pace } from "./pace";

export type Format = "approach" | "parsons" | "spot-bug" | "complexity" | "visual";
export const FORMAT_LABEL: Record<Format | "resolve" | "pattern-id", string> = {
  approach: t("Approach recall"),
  parsons: t("Parsons puzzle"),
  "spot-bug": t("Spot the bug"),
  complexity: t("Complexity quiz"),
  visual: t("Visual recall"),
  resolve: t("Full re-solve"),
  "pattern-id": t("Pattern ID"),
};

export interface WarmupItem { problemId: string; format: Format }
export interface MainItem { problemId: string; kind: "parked" | "retry" | "resolve" | "continue" | "new"; why: string }
export interface Session { warmup: WarmupItem[]; main?: MainItem; wrapup?: { problemId: string; point: string } }

/** Reviews that piled up after missed days are capped and spread over the following days. */
export const WARMUP_CAP = 4;

export const startOfDay = (t = Date.now()) => { const d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime(); };

const order = () => patterns.flatMap((p) => p.problems.map((s) => s.id)).filter((id) => id in problems);

/** Fast formats available for a problem, in rotation order. */
export function formatsFor(id: string): Format[] {
  const p = problems[id];
  const out: Format[] = ["approach", "parsons"];
  if (p?.mistakes.some((m) => m.code && m.bug_lines?.length)) out.push("spot-bug");
  if (p?.complexity?.solution) out.push("complexity");
  const frames = p?.viz[0]?.frames ?? [];
  if (predictions(frames, Math.floor(frames.length / 2)).length >= 2) out.push("visual");
  return out;
}

/** A small deterministic hash, so the day's choices don't change on every reload. */
export function hash(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
  return h >>> 0;
}

/** `reviewedToday` keeps today's finished reviews in the list (ticked) after they've been rescheduled. */
export function buildSession(progress: Record<string, ProblemProgress>, now = Date.now(), reviewedToday: Set<string> = new Set(), plan: Plan = getPlan()): Session {
  const ids = order();
  const today = startOfDay(now);
  // With an interview date, reviews from the weakest patterns come first and, if the core can't fit, new problems
  // come from the Blind 75.
  const p = pace(progress, plan, now);
  const weakRank = (id: string) => { const i = p?.weak.indexOf(problems[id]?.pattern.split("/")[0] ?? "") ?? -1; return i < 0 ? 99 : i; };
  const due = ids.filter((id) => isDue(progress[id], now))
    .sort((a, b) => (p ? weakRank(a) - weakRank(b) : 0) || (dueAt(progress[a]) ?? 0) - (dueAt(progress[b]) ?? 0));

  // Main block: parked from an earlier day → a due retry → a due re-solve → an attempt in progress → the next new problem.
  let main: MainItem | undefined;
  const parked = ids.find((id) => { const t = progress[id]?.parkedAt; return t !== undefined && t < today; });
  const retry = due.find((id) => progress[id].status === "learned" || (progress[id].status === "solved" && progress[id].rung >= 3));
  const resolve = due.find((id) => masteryLevel(progress[id]) <= 3);
  const cont = ids.find((id) => progress[id]?.status === "attempted");
  const isNew = (id: string) => !progress[id] || progress[id].status === "new";
  const solved = (id: string) => progress[id]?.status === "solved" || progress[id]?.status === "mastered";
  // Once the core path has nothing new, offer extended problems from patterns that are unlocked.
  const extra = patterns.filter((p) => extendedUnlock(p, solved).open).flatMap((p) => (p.extended ?? []).map((s) => s.id)).filter((id) => id in problems);
  const blind = (id: string) => problems[id]?.lists.includes("blind75");
  const fresh = (p?.focus === "blind75" ? ids.find((id) => isNew(id) && blind(id)) : undefined) ?? ids.find(isNew) ?? extra.find(isNew);
  if (parked) main = { problemId: parked, kind: "parked", why: t("You parked this one: it comes back first") };
  else if (retry) main = { problemId: retry, kind: "retry", why: t("Retry unaided: you solved it with a lot of help") };
  else if (resolve) main = { problemId: resolve, kind: "resolve", why: t("Due for a full re-solve") };
  else if (cont) main = { problemId: cont, kind: "continue", why: t("Pick up where you left off") };
  else if (fresh) main = { problemId: fresh, kind: "new", why: !ids.includes(fresh) ? t("Extended practice: the core is done, here's an extra one")
    : p?.focus === "blind75" ? t("Next Blind 75 problem: the interview is close, so the plan focuses on it") : t("Next new problem in curriculum order") };

  const done = ids.filter((id) => reviewedToday.has(id) && !due.includes(id));
  const warmup = [...done, ...due.filter((id) => id !== main?.problemId)]
    .slice(0, Math.max(WARMUP_CAP, done.length))
    .map((id) => {
      const f = formatsFor(id);
      return { problemId: id, format: f[(progress[id]?.card?.reps ?? 0) % f.length] };
    });

  // Wrap-up: a key point from something solved in the last week.
  const recent = ids.filter((id) => (progress[id]?.lastSolvedAt ?? 0) > now - 7 * DAY);
  let wrapup: Session["wrapup"];
  if (recent.length) {
    const id = recent[hash(String(today)) % recent.length];
    const points = problems[id].key_points;
    wrapup = { problemId: id, point: points[hash(id + today) % points.length] };
  }
  return { warmup, main, wrapup };
}

/** What was already done today, from the attempts log. */
export function doneToday(attempts: Attempt[], now = Date.now()) {
  const today = startOfDay(now);
  const t = attempts.filter((a) => a.at >= today);
  return {
    reviewed: new Set(t.filter((a) => a.mode === "review").map((a) => a.problemId)),
    solved: new Set(t.filter((a) => a.mode === "submit" && a.status === "accepted").map((a) => a.problemId)),
  };
}

/** Pattern-recognition accuracy from pattern-ID answers (the last 10 per pattern). */
export function patternAccuracy(attempts: Attempt[]): Record<string, { right: number; total: number }> {
  const out: Record<string, { right: number; total: number }> = {};
  const rows = attempts.filter((a) => a.format === "pattern-id").sort((a, b) => b.at - a.at);
  for (const a of rows) {
    const pat = problems[a.problemId]?.pattern;
    if (!pat) continue;
    const s = (out[pat] ??= { right: 0, total: 0 });
    if (s.total >= 10) continue;
    s.total++;
    if ((a.grade ?? 0) >= 3) s.right++;
  }
  return out;
}

// ---- session clock (overflow rule) ----
const CLOCK_KEY = "session-clock";
export function sessionClock(now = Date.now()): { start: number; mainId?: string } {
  try {
    const v = JSON.parse(localStorage.getItem(CLOCK_KEY) ?? "null");
    if (v && v.start >= startOfDay(now)) return v;
  } catch { /* ignore */ }
  const fresh = { start: now };
  localStorage.setItem(CLOCK_KEY, JSON.stringify(fresh));
  return fresh;
}
export function setSessionMain(id: string) {
  const c = sessionClock();
  localStorage.setItem(CLOCK_KEY, JSON.stringify({ ...c, mainId: id }));
}
export function peekSession(now = Date.now()): { start: number; mainId?: string } | null {
  try {
    const v = JSON.parse(localStorage.getItem(CLOCK_KEY) ?? "null");
    return v && v.start >= startOfDay(now) ? v : null;
  } catch { return null; }
}
