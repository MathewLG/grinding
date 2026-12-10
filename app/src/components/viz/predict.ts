// Predict mode (SPEC §6.2): questions derived from consecutive frames, so every visualization gets them without
// extra authoring. A question at `at` is asked while frame `at` is shown, about what frame `at + 1` will look like.
import type { VizFrame, VizStruct } from "../../types";
import { fmt } from "./structures";

export type Prediction =
  | { kind: "pointer"; at: number; struct: string; label: string; answer: number; prompt: string }
  | { kind: "choice"; at: number; prompt: string; options: string[]; answer: string };

const key = (v: unknown) => JSON.stringify(v);

/** Deterministic shuffle, so the same frames always give the same options. */
function shuffle<T>(xs: T[], seed: number): T[] {
  const out = [...xs];
  let s = seed + 7;
  for (let i = out.length - 1; i > 0; i--) {
    s = (Math.imul(s, 1103515245) + 12345) >>> 0;
    const j = s % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** The right answer plus up to three plausible wrong ones: the old value, neighbours, other values on screen. */
function options(answer: unknown, old: unknown, pool: unknown[], seed: number): string[] {
  const right = fmt(answer);
  const picks = new Set<string>([right]);
  const add = (v: unknown) => { if (picks.size < 4 && v !== undefined) picks.add(fmt(v)); };
  add(old);
  if (typeof answer === "number" && Number.isInteger(answer)) { add(answer + 1); add(answer - 1); add(answer + 2); }
  if (typeof answer === "boolean") add(!answer);
  for (const v of shuffle(pool, seed)) add(v);
  return shuffle([...picks], seed + 1);
}

function arrayOf(s: VizStruct | undefined): unknown[] | null {
  return s && Array.isArray(s.value) ? (s.value as unknown[]) : null;
}

function questionAt(frames: VizFrame[], i: number): Prediction | null {
  const a = frames[i];
  const b = frames[i + 1];
  const before = new Map(a.structs.map((s) => [s.name, s]));

  // 1. A pointer moves along an array: "where does r go next?", answered by tapping a cell.
  for (const s of b.structs) {
    const prev = before.get(s.name);
    const ys = arrayOf(s);
    if (s.kind !== "array" || prev?.kind !== "array" || !ys || arrayOf(prev)?.length !== ys.length) continue;
    for (const [label, idx] of Object.entries(s.pointers ?? {})) {
      const old = prev.pointers?.[label];
      if (old !== undefined && old !== idx && idx >= 0 && idx < ys.length) {
        return { kind: "pointer", at: i, struct: s.name, label, answer: idx, prompt: `Where does \`${label}\` go next? Tap a cell of ${s.name}.` };
      }
    }
  }

  // 2. One cell of an array or grid gets a new value ("what goes in dp[3][4]?"), or a stack loses its top.
  for (const s of b.structs) {
    const prev = before.get(s.name);
    if (!prev || prev.kind !== s.kind) continue;
    // A DP table asks the same question as an array (1-D) or a grid (2-D).
    const kind = s.kind === "dp" ? (Array.isArray((s.value as unknown[])?.[0]) ? "grid" : "array") : s.kind;
    if (kind === "array") {
      const xs = arrayOf(prev)!;
      const ys = arrayOf(s)!;
      if (!xs || !ys || xs.length !== ys.length) continue;
      const changed = ys.map((_, j) => j).filter((j) => key(xs[j]) !== key(ys[j]));
      if (changed.length === 1 && ys.length > 1) {
        const j = changed[0];
        return { kind: "choice", at: i, prompt: `What value goes in ${s.name}[${j}]?`, answer: fmt(ys[j]), options: options(ys[j], xs[j], ys, i) };
      }
    } else if (kind === "grid") {
      const xs = prev.value as unknown[][];
      const ys = s.value as unknown[][];
      if (!Array.isArray(xs) || !Array.isArray(ys) || xs.length !== ys.length) continue;
      const changed: [number, number][] = [];
      ys.forEach((row, r) => row.forEach((v, c) => { if (key(xs[r]?.[c]) !== key(v)) changed.push([r, c]); }));
      if (changed.length === 1) {
        const [r, c] = changed[0];
        return { kind: "choice", at: i, prompt: `What value goes in ${s.name}[${r}][${c}]?`, answer: fmt(ys[r][c]), options: options(ys[r][c], xs[r][c], ys.flat(), i) };
      }
    } else if (s.kind === "stack") {
      const xs = arrayOf(prev);
      const ys = arrayOf(s);
      if (xs && ys && ys.length === xs.length - 1 && xs.length > 1 && ys.every((v, j) => key(v) === key(xs[j]))) {
        const top = xs[xs.length - 1];
        return { kind: "choice", at: i, prompt: `The next step pops ${s.name}. Which value comes off?`, answer: fmt(top), options: options(top, xs[0], xs, i) };
      }
    }
  }

  // 3. A number or flag in the variables panel changes.
  for (const [k, v] of Object.entries(b.vars)) {
    if (!(k in a.vars) || (typeof v !== "number" && typeof v !== "boolean")) continue;
    const old = a.vars[k];
    if (key(old) === key(v)) continue;
    const pool = frames.map((f) => f.vars[k]).filter((x) => typeof x === typeof v);
    return { kind: "choice", at: i, prompt: `What will \`${k}\` be after the next step?`, answer: fmt(v), options: options(v, old, pool, i) };
  }
  return null;
}

/** Up to `max` questions, spread evenly over the frames from `from` on. */
export function predictions(frames: VizFrame[], from = 0, max = 6): Prediction[] {
  const all: Prediction[] = [];
  for (let i = Math.max(0, from); i + 1 < frames.length; i++) {
    const q = questionAt(frames, i);
    if (q) all.push(q);
  }
  if (all.length <= max) return all;
  return Array.from({ length: max }, (_, k) => all[Math.floor((k * all.length) / max)]);
}
