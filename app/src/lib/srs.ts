// Spaced repetition (SPEC §9.1): FSRS per problem via ts-fsrs, scheduled in whole days (no same-day learning
// steps: a coding problem isn't re-solved ten minutes later). Cards are stored as plain numbers so they sync.
import { t } from "./i18n";
import { createEmptyCard, fsrs, type Card, type Grade as FsrsGrade } from "ts-fsrs";
import type { ProblemProgress } from "./db";

export interface SrsCard {
  due: number;
  stability: number;
  difficulty: number;
  scheduled_days: number;
  learning_steps: number;
  reps: number;
  lapses: number;
  state: number;
  last_review?: number;
}

/** 1 Again · 2 Hard · 3 Good · 4 Easy */
export type Grade = 1 | 2 | 3 | 4;
export const GRADES: { grade: Grade; label: string; hint: string }[] = [
  { grade: 1, label: t("Again"), hint: t("I couldn't do it without the solution") },
  { grade: 2, label: t("Hard"), hint: t("I got there with help or a struggle") },
  { grade: 3, label: t("Good"), hint: t("I solved it with some thinking") },
  { grade: 4, label: t("Easy"), hint: t("It was immediate") },
];

const scheduler = fsrs({ enable_short_term: false, enable_fuzz: true });
export const DAY = 24 * 60 * 60 * 1000;

const toCard = (c: SrsCard): Card => ({
  ...c, due: new Date(c.due), last_review: c.last_review === undefined ? undefined : new Date(c.last_review),
} as Card);
const fromCard = (c: Card): SrsCard => ({
  due: c.due.getTime(), stability: c.stability, difficulty: c.difficulty, scheduled_days: c.scheduled_days,
  learning_steps: c.learning_steps, reps: c.reps, lapses: c.lapses, state: c.state,
  last_review: c.last_review ? c.last_review.getTime() : undefined,
});

/** The card after a review with this grade. Due times are rounded to the start of the local day, so a problem
 * due "in 3 days" shows up that morning rather than at the hour you happened to review it. */
export function review(card: SrsCard | undefined, grade: Grade, now = Date.now()): SrsCard {
  const base = card ? toCard(card) : createEmptyCard(new Date(now));
  const next = fromCard(scheduler.next(base, new Date(now), grade as FsrsGrade).card);
  const d = new Date(next.due);
  d.setHours(0, 0, 0, 0);
  return { ...next, due: d.getTime() };
}

/** The grade an accepted solve suggests (SPEC §9.1: from the rung, failed runs and time). */
export function suggestedGrade(rung: number, failedSubmits: number, minutes?: number): Grade {
  if (rung >= 5) return 1;
  if (rung >= 3) return 2;
  if (rung === 2 || failedSubmits >= 3) return 2;
  if (rung === 0 && failedSubmits === 0 && minutes !== undefined && minutes < 12) return 4;
  return 3;
}

/** When the problem is due, if it is scheduled at all. Solves from before scheduling existed are due a day later. */
export function dueAt(p?: ProblemProgress): number | undefined {
  if (!p) return undefined;
  if (p.card) return p.card.due;
  return p.lastSolvedAt !== undefined ? p.lastSolvedAt + DAY : undefined;
}

export const isDue = (p: ProblemProgress | undefined, now = Date.now()) => {
  const d = dueAt(p);
  return d !== undefined && d <= now;
};

/** 0–5 for the heatmap: new 0, attempted 1, learned 2, solved 3, mastered 4, and 5 once mastered with a
 * memory that lasts three weeks or more. */
export function masteryLevel(p?: ProblemProgress): number {
  if (!p) return 0;
  switch (p.status) {
    case "attempted": return 1;
    case "learned": return 2;
    case "solved": return 3;
    case "mastered": return p.card && p.card.stability >= 21 ? 5 : 4;
    default: return 0;
  }
}

export function daysUntil(t: number, now = Date.now()): number {
  const a = new Date(now); a.setHours(0, 0, 0, 0);
  const b = new Date(t); b.setHours(0, 0, 0, 0);
  return Math.round((b.getTime() - a.getTime()) / DAY);
}

export function describeDue(at: number, now = Date.now()): string {
  const d = daysUntil(at, now);
  if (d <= 0) return t("today");
  if (d === 1) return t("tomorrow");
  if (d < 30) return t("in {n} days", { n: d });
  return d >= 45 ? t("in about {n} months", { n: Math.round(d / 30) }) : t("in about a month");
}
