// Readiness score (SPEC §16): how interview-ready you are per pattern and overall, from unaided solves and retention.
import type { ProblemProgress } from "./db";
import { DAY } from "./srs";

/** FSRS forgetting curve: the chance you'd still recall a card t days after its last review. */
export function retrievability(p: ProblemProgress | undefined, now = Date.now()): number {
  const c = p?.card;
  if (!c || !c.last_review || !(c.stability > 0)) return 1;
  const t = Math.max(0, (now - c.last_review) / DAY);
  return Math.pow(1 + (19 / 81) * (t / c.stability), -0.5);
}

/** 0–1 for one problem. Solved unaided counts fully and solved with help 60%, both scaled by how well it's retained
 * (40% for having solved it, 60% for still remembering it). Learned or attempted problems count a little. */
export function problemReadiness(p: ProblemProgress | undefined, now = Date.now()): number {
  if (!p) return 0;
  if (p.status === "learned") return 0.15;
  if (p.status === "attempted") return 0.05;
  if (p.status !== "solved" && p.status !== "mastered") return 0;
  const base = p.status === "mastered" || p.unaidedSolves > 0 ? 1 : 0.6;
  return base * (0.4 + 0.6 * retrievability(p, now));
}

/** Average readiness of a set of problems, 0–100. */
export function readiness(ids: string[], progress: Record<string, ProblemProgress>, now = Date.now()): number {
  if (!ids.length) return 0;
  return Math.round((ids.reduce((a, id) => a + problemReadiness(progress[id], now), 0) / ids.length) * 100);
}
