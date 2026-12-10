// System design content (SPEC §12), built by scripts/sd_lib.py into generated/sd.json.
import type { QuizOption } from "../types";

export interface CatalogEntry { label: string; shape: "box" | "cylinder" | "queue" | "cloud" | "person"; role: string; scaling: string; failure: string }
export interface QuizQ { question: string; options: QuizOption[] }
export interface QA { q: string; a: string }

/** A scripted assertion about a simulation, run in CI (e2e/sims.spec.ts). */
export interface SimCheck { run: string; metric: string; between: [number, number]; say: string }

export interface Concept {
  id: string; title: string; area: string; summary: string; why: string; how: string;
  tradeoffs: { use_when: string[]; avoid_when: string[]; alternatives: { name: string; note: string }[] };
  anchors: string[]; questions: QA[]; pitfalls: string[]; quiz: QuizQ[]; related?: string[]; cases: string[];
  sim?: { type: string; intro?: string; params?: Record<string, number>; checks?: SimCheck[] };
}

export interface EstInput { value: number; label: string; min?: number; max?: number }
export interface EstOutput { id: string; label: string; formula: string; unit: "qps" | "count" | "bytes" | "bytes_per_s"; stated?: number; note?: string; value: number }
export interface Component { id: string; type: string; at: [number, number]; note?: string; label?: string }
export interface Stage { add?: string[]; remove?: string[]; title: string; trigger?: string; say: string }
export interface FlowStep { from: string; to: string; ms?: number; async?: boolean; say: string }
export interface Flow { id: string; title: string; steps: FlowStep[] }
export interface Failure { kill: string[]; title: string; say: string }

export interface Case {
  id: string; title: string; level: "starter" | "core" | "advanced"; summary: string; concepts: string[];
  requirements: { functional: string[]; non_functional: string[]; out_of_scope: string[]; why: string };
  estimation: { inputs: Record<string, EstInput>; outputs: EstOutput[] };
  api: { method: string; path: string; request?: string; response: string; notes?: string }[];
  data_model: { entities: { name: string; key: string; fields: [string, string, string][] }[]; why: string };
  components: Component[]; edges: [string, string][]; stages: Stage[]; flows: Flow[];
  deep_dives: { title: string; body: string; options?: { name: string; pros: string; cons: string }[] }[];
  failures: Failure[]; follow_ups: QA[]; rubric: string[]; quiz: QuizQ[];
  /** "Spot the bottleneck": demand and capacity per component under a scenario (the answer is the highest ratio). */
  bottleneck?: { scenario: string; unit: string; load: Record<string, [number, number]>; why: string; fix: string };
}

export interface SdContent {
  components: Record<string, CatalogEntry>;
  concepts: Record<string, Concept>;
  cases: Record<string, Case>;
  case_order: string[];
  concept_order: string[];
  areas: string[];
}
