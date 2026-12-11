// How an interview date bends the study plan (SPEC §9.2).
import { patterns, problems } from "../content";
import type { ProblemProgress } from "./db";
import { getPlan } from "./plan";
import { DAY, masteryLevel } from "./srs";

/** Local midnight of a YYYY-MM-DD date. */
const parseDate = (s: string) => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d).getTime(); };

/** Coding days left from today (inclusive) up to the day before the interview. */
export function codingDaysUntil(date: string, now = Date.now(), plan = getPlan()): number {
  const end = parseDate(date);
  const d = new Date(now); d.setHours(0, 0, 0, 0);
  let n = 0;
  for (let t = d.getTime(); t < end; t += DAY) if (plan.week[new Date(t).getDay()] === "coding") n++;
  return n;
}

const done = (p?: ProblemProgress) => p?.status === "solved" || p?.status === "mastered";

export interface Pace {
  daysLeft: number;
  codingDays: number;
  /** New core problems still to do; when they don't fit, the Blind 75 subset. */
  remaining: number;
  focus: "neet150" | "blind75";
  perDay: number;
  /** The patterns with the lowest average mastery, weakest first. */
  weak: string[];
}

/** How the interview date bends the plan: what's left, how many new problems a coding day needs, and where to focus. */
export function pace(progress: Record<string, ProblemProgress>, plan = getPlan(), now = Date.now()): Pace | undefined {
  if (!plan.interviewDate) return undefined;
  const daysLeft = Math.ceil((parseDate(plan.interviewDate) - now) / DAY);
  if (daysLeft < 0) return undefined;
  const codingDays = codingDaysUntil(plan.interviewDate, now, plan);
  const core = patterns.flatMap((p) => p.problems).filter((s) => s.id in problems && !done(progress[s.id]));
  const blind = core.filter((s) => s.lists.includes("blind75"));
  // Two new problems a day is the most a 30-minute session can hold; past that, narrow to the Blind 75.
  const focus = core.length > codingDays * 2 && blind.length ? "blind75" : "neet150";
  const remaining = focus === "blind75" ? blind.length : core.length;
  const weak = patterns
    .map((p) => ({ id: p.id, avg: p.problems.reduce((a, s) => a + masteryLevel(progress[s.id]), 0) / Math.max(1, p.problems.length), started: p.problems.some((s) => progress[s.id]) }))
    .filter((p) => p.started)
    .sort((a, b) => a.avg - b.avg)
    .slice(0, 3)
    .map((p) => p.id);
  return { daysLeft, codingDays, remaining, focus, perDay: codingDays ? Math.ceil(remaining / codingDays) : remaining, weak };
}
