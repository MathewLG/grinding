import raw from "./generated/content.json";
import type { Content, Pattern, Problem, SeedProblem } from "./types";

export const content = raw as unknown as Content;

export const patterns: Pattern[] = content.patterns;
export const problems: Record<string, Problem> = content.problems;

export function getProblem(id: string): Problem | undefined {
  return problems[id];
}

export function getPattern(id: string): Pattern | undefined {
  return patterns.find((p) => p.id === id);
}

export function seedFor(id: string): { pattern: Pattern; seed: SeedProblem; index: number } | undefined {
  for (const pattern of patterns) {
    const index = pattern.problems.findIndex((p) => p.id === id);
    if (index >= 0) return { pattern, seed: pattern.problems[index], index };
  }
  return undefined;
}

/** The next authored problem after `id` in curriculum order. */
export function nextProblem(id: string): string | undefined {
  const core = patterns.flatMap((p) => p.problems.map((s) => s.id));
  const order = core.includes(id) ? core : patterns.flatMap((p) => (p.extended ?? []).map((s) => s.id));
  const i = order.indexOf(id);
  return order.slice(i + 1).find((pid) => pid in problems);
}

export const totals = (() => {
  const all = patterns.flatMap((p) => p.problems);
  return {
    neet150: all.length,
    blind75: all.filter((p) => p.lists.includes("blind75")).length,
    authored: Object.keys(problems).length,
    extended: patterns.reduce((a, p) => a + (p.extended?.length ?? 0), 0),
  };
})();

/** Share of a pattern's core problems that must be solved before its extended problems open. */
export const EXTENDED_UNLOCK = 0.6;
export function extendedUnlock(p: Pattern, solved: (id: string) => boolean): { open: boolean; need: number } {
  const done = p.problems.filter((s) => solved(s.id)).length;
  const need = Math.max(0, Math.ceil(p.problems.length * EXTENDED_UNLOCK) - done);
  return { open: need === 0, need };
}
