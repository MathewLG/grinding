// Numbers for the stats page. Pure functions over attempts and progress, so they're easy to test.
import type { Attempt, ProblemProgress } from "./db";
import { DAY } from "./srs";

const dayKey = (t: number) => { const d = new Date(t); return `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`; };
const startOfDay = (t: number) => { const d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime(); };

/** Consecutive days with any practice, ending today (or yesterday, if today hasn't started yet). */
export function streak(attempts: Attempt[], now = Date.now()): number {
  const days = new Set(attempts.map((a) => dayKey(a.at)));
  let d = startOfDay(now);
  if (!days.has(dayKey(d))) d -= DAY;
  let n = 0;
  while (days.has(dayKey(d))) { n++; d = startOfDay(d - DAY / 2); }
  return n;
}

/** Attempts per week for the last `weeks` weeks, oldest first (week = 7 days ending today). */
export function weekly(attempts: Attempt[], weeks = 12, now = Date.now()): { start: number; coding: number; reviews: number }[] {
  const end = startOfDay(now) + DAY;
  return Array.from({ length: weeks }, (_, i) => {
    const start = end - (weeks - i) * 7 * DAY, stop = start + 7 * DAY;
    const inWeek = attempts.filter((a) => a.at >= start && a.at < stop);
    return { start, coding: inWeek.filter((a) => a.mode !== "review").length, reviews: inWeek.filter((a) => a.mode === "review").length };
  });
}

export interface Totals { activeDays: number; submits: number; accepted: number; firstTry: number; solvedProblems: number; reviews: number; recalled: number }
export function totals(attempts: Attempt[], since = 0): Totals {
  const a = attempts.filter((x) => x.at >= since);
  const submits = a.filter((x) => x.mode === "submit");
  const byProblem = new Map<string, Attempt[]>();
  for (const s of [...submits].sort((x, y) => x.at - y.at)) byProblem.set(s.problemId, [...(byProblem.get(s.problemId) ?? []), s]);
  const reviews = a.filter((x) => x.mode === "review" && x.grade !== undefined);
  return {
    activeDays: new Set(a.map((x) => dayKey(x.at))).size,
    submits: submits.length,
    accepted: submits.filter((x) => x.status === "accepted").length,
    firstTry: [...byProblem.values()].filter((l) => l[0].status === "accepted" && l[0].rung === 0).length,
    solvedProblems: [...byProblem.values()].filter((l) => l.some((x) => x.status === "accepted")).length,
    reviews: reviews.length,
    recalled: reviews.filter((x) => (x.grade ?? 0) >= 3).length,
  };
}

/** Mistake journal (SPEC §16): edge-case tags of failing tests, counted once per problem per day so retrying the
 * same bug doesn't inflate it. Most frequent first. */
export function mistakeJournal(attempts: Attempt[]): { tag: string; count: number; problems: string[] }[] {
  const seen = new Set<string>();
  const out = new Map<string, { count: number; problems: Set<string> }>();
  for (const a of attempts) {
    if (a.mode === "review" || a.status === "accepted") continue;
    for (const tag of a.failedTags ?? []) {
      const k = `${tag}|${a.problemId}|${dayKey(a.at)}`;
      if (seen.has(k)) continue;
      seen.add(k);
      const e = out.get(tag) ?? { count: 0, problems: new Set<string>() };
      e.count++;
      e.problems.add(a.problemId);
      out.set(tag, e);
    }
  }
  return [...out.entries()].map(([tag, e]) => ({ tag, count: e.count, problems: [...e.problems] })).sort((x, y) => y.count - x.count || x.tag.localeCompare(y.tag));
}

/** The known mistakes you've made (matched from failing tests), most recent first, one per problem and mistake. */
export function recentMistakes(attempts: Attempt[], limit = 8): { problemId: string; mistake: string; at: number }[] {
  const seen = new Set<string>();
  const out: { problemId: string; mistake: string; at: number }[] = [];
  for (const a of [...attempts].sort((x, y) => y.at - x.at)) {
    if (!a.mistake) continue;
    const k = `${a.problemId}|${a.mistake}`;
    if (seen.has(k)) continue;
    seen.add(k);
    out.push({ problemId: a.problemId, mistake: a.mistake, at: a.at });
    if (out.length >= limit) break;
  }
  return out;
}

/** Help used when solving: the share of accepted submits that needed no hints (rung 0). */
export function unaidedShare(attempts: Attempt[]): number | null {
  const acc = attempts.filter((a) => a.mode === "submit" && a.status === "accepted");
  return acc.length ? acc.filter((a) => a.rung === 0).length / acc.length : null;
}

export const isSolved = (p?: ProblemProgress) => !!p && (p.status === "solved" || p.status === "mastered");
