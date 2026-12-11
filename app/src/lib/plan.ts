// Study plan settings (SPEC §9.2, §12.6): the weekly mix of day kinds and an optional interview date.
// Kept in this browser's localStorage: they're preferences, not progress.
import { useEffect, useState } from "react";

export type DayKind = "coding" | "design" | "light";
/** Indexed by Date.getDay(): 0 = Sunday … 6 = Saturday. */
export type Week = [DayKind, DayKind, DayKind, DayKind, DayKind, DayKind, DayKind];
export interface Plan { week: Week; interviewDate?: string }

export const DEFAULT_WEEK: Week = ["light", "coding", "design", "coding", "coding", "design", "coding"];
export const CODING_ONLY_WEEK: Week = ["light", "coding", "coding", "coding", "coding", "coding", "coding"];
const KEY = "plan";
const EVENT = "grinding:plan";

const KINDS: DayKind[] = ["coding", "design", "light"];
export function getPlan(): Plan {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? "null");
    if (v && Array.isArray(v.week) && v.week.length === 7 && v.week.every((k: string) => KINDS.includes(k as DayKind)))
      return { week: v.week as Week, ...(typeof v.interviewDate === "string" && v.interviewDate ? { interviewDate: v.interviewDate } : {}) };
  } catch { /* fall through */ }
  return { week: [...DEFAULT_WEEK] as Week };
}

export function setPlan(p: Plan) {
  localStorage.setItem(KEY, JSON.stringify(p));
  window.dispatchEvent(new Event(EVENT));
}

export function usePlan(): Plan {
  const [plan, set] = useState(getPlan);
  useEffect(() => {
    const on = () => set(getPlan());
    window.addEventListener(EVENT, on);
    window.addEventListener("storage", on);
    return () => { window.removeEventListener(EVENT, on); window.removeEventListener("storage", on); };
  }, []);
  return plan;
}

export function dayKind(now = Date.now(), plan = getPlan()): DayKind {
  return plan.week[new Date(now).getDay()];
}

