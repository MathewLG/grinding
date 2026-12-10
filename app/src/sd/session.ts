// System design in the daily session (SPEC §12.6). Concepts and case studies share the FSRS queue with problems:
// their progress rows use ids "sd:concept:<id>" and "sd:case:<id>", so scheduling, export and sync come for free.
import type { ProblemProgress } from "../lib/db";
import { isDue, dueAt } from "../lib/srs";
import type { SdContent } from "./types";

export type SdKind = "concept" | "case";
export type SdFormat = "decision" | "flashcard" | "estimate" | "order-flow";
export const SD_FORMAT_LABEL: Record<SdFormat | "study", string> = {
  decision: "Decision quiz", flashcard: "Flashcard", estimate: "Estimation drill", "order-flow": "Order the flow", study: "Studied",
};
export const sdId = (kind: SdKind, id: string) => `sd:${kind}:${id}`;
export function parseSdId(key: string): { kind: SdKind; id: string } | null {
  const m = /^sd:(concept|case):(.+)$/.exec(key);
  return m ? { kind: m[1] as SdKind, id: m[2] } : null;
}

export function sdFormatsFor(sd: SdContent, kind: SdKind, id: string): SdFormat[] {
  if (kind === "concept") return ["decision", "flashcard"];
  const c = sd.cases[id];
  const out: SdFormat[] = ["estimate", "decision"];
  if (c?.flows.some((f) => f.steps.length >= 3)) out.splice(1, 0, "order-flow");
  return out;
}

/** The weekly mix (SPEC §12.6): 4 coding days, 2 system design days, 1 light day. */
export type DayKind = "coding" | "design" | "light";
export function dayKind(now = Date.now()): DayKind {
  const d = new Date(now).getDay(); // 0 = Sunday
  return d === 0 ? "light" : d === 2 || d === 5 ? "design" : "coding";
}

/** Curriculum order: each case study's concepts (the ones not covered yet), then the case itself, then the rest. */
export function sdOrder(sd: SdContent): { kind: SdKind; id: string }[] {
  const out: { kind: SdKind; id: string }[] = [];
  const seen = new Set<string>();
  const add = (kind: SdKind, id: string) => { const k = sdId(kind, id); if (!seen.has(k)) { seen.add(k); out.push({ kind, id }); } };
  for (const cid of sd.case_order) {
    for (const k of sd.concept_order.filter((x) => sd.cases[cid].concepts.includes(x))) add("concept", k);
    add("case", cid);
  }
  for (const k of sd.concept_order) add("concept", k);
  return out;
}

export interface SdWarmup { key: string; kind: SdKind; id: string; format: SdFormat }
export interface SdMain { kind: SdKind; id: string; why: string }

export function buildSdSession(sd: SdContent, progress: Record<string, ProblemProgress>, now = Date.now(), reviewedToday: Set<string> = new Set(), cap = 2) {
  const items = sdOrder(sd);
  const keyed = items.map((x) => ({ ...x, key: sdId(x.kind, x.id) }));
  const due = keyed.filter((x) => isDue(progress[x.key], now)).sort((a, b) => (dueAt(progress[a.key]) ?? 0) - (dueAt(progress[b.key]) ?? 0));
  const done = keyed.filter((x) => reviewedToday.has(x.key) && !due.includes(x));
  const warmup: SdWarmup[] = [...done, ...due].slice(0, Math.max(cap, done.length)).map((x) => {
    const f = sdFormatsFor(sd, x.kind, x.id);
    return { key: x.key, kind: x.kind, id: x.id, format: f[(progress[x.key]?.card?.reps ?? 0) % f.length] };
  });
  const fresh = keyed.find((x) => !progress[x.key]?.card);
  const main: SdMain | undefined = fresh
    ? { kind: fresh.kind, id: fresh.id, why: fresh.kind === "concept" ? "Next concept: read it, try the simulation, pass the check" : "Next case study: work through it, then grade yourself with the rubric" }
    : due[0] ? { kind: due[0].kind, id: due[0].id, why: "Everything is studied; revisit the one due soonest" } : undefined;
  return { warmup, main };
}
