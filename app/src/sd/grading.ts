// Pure grading helpers for the estimation drill (kept free of React so tests can import them).
import type { Grade } from "../lib/srs";

const COUNT_SUFFIX: Record<string, number> = { "": 1, k: 1e3, m: 1e6, b: 1e9, t: 1e12 };
const BYTE_SUFFIX: Record<string, number> = { "": 1, k: 1e3, m: 1e6, g: 1e9, t: 1e12, p: 1e15 };

/** "120K", "1.2e5", "120,000/s", "90 TB" → a number. Byte units read K/M/G/T/P; counts read K/M/B/T. */
export function parseAmount(text: string, unit: string): number | null {
  const s = text.replace(/[,_\s]/g, "").replace(/\/s$/i, "").toLowerCase();
  const bytes = unit === "bytes" || unit === "bytes_per_s";
  const m = bytes ? /^(\d*\.?\d+(?:e[+-]?\d+)?)([kmgtp]?)b?$/.exec(s) : /^(\d*\.?\d+(?:e[+-]?\d+)?)([kmbt]?)$/.exec(s);
  if (!m) return null;
  return parseFloat(m[1]) * (bytes ? BYTE_SUFFIX : COUNT_SUFFIX)[m[2]];
}

/** How far off an estimate is, as a factor (1 = exact). */
export const offBy = (guess: number, truth: number) => (guess <= 0 || truth <= 0 ? Infinity : Math.max(guess / truth, truth / guess));
export function estimateGrade(factor: number): Grade { return factor <= 1.25 ? 4 : factor <= 2 ? 3 : factor <= 10 ? 2 : 1; }

