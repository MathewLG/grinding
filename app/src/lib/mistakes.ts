import type { Mistake, RunResult } from "../types";

export interface MatchedMistake { mistake: Mistake; score: number }

/**
 * Match the learner's failures against known mistakes.
 * Each mistake carries the test ids its buggy "mutant" fails (computed at build time). We compare that
 * signature with the learner's failed tests, restricted to the tests that actually ran (Jaccard similarity),
 * and fall back to shared tags.
 */
export function matchMistakes(result: RunResult, mistakes: Mistake[]): MatchedMistake[] {
  const ran = new Set(result.tests.filter((t) => !t.id.startsWith("custom")).map((t) => t.id));
  const failed = new Set(result.tests.filter((t) => !t.passed && ran.has(t.id) && !t.tle).map((t) => t.id));
  if (failed.size === 0) return [];
  const failedTags = new Set(result.tests.filter((t) => !t.passed).flatMap((t) => t.tags));
  const out: MatchedMistake[] = [];
  for (const m of mistakes) {
    const sig = new Set(m.failed.filter((id) => ran.has(id)));
    let jaccard = 0;
    if (sig.size > 0) {
      const inter = [...failed].filter((id) => sig.has(id)).length;
      jaccard = inter / new Set([...failed, ...sig]).size;
    }
    const tagMatch = m.tags.some((t) => failedTags.has(t));
    // Strong signature match, or a weaker one backed by a shared tag.
    if (jaccard >= 0.5 || (tagMatch && jaccard >= 0.2) || (tagMatch && sig.size === 0)) out.push({ mistake: m, score: jaccard + (tagMatch ? 0.1 : 0) });
  }
  out.sort((a, b) => b.score - a.score);
  // A near-exact match is a confident diagnosis: don't dilute it with weaker candidates.
  if (out.length > 1 && out[0].score >= 0.9) return out.slice(0, 1);
  return out.slice(0, 2);
}
