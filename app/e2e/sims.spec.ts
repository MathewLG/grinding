import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";
import { scenario } from "../src/sd/sims/logic";

// SPEC §12.7: "the simulation scenarios' scripted assertions hold". The concept YAML states them; the same logic
// the pages draw is run here.
const sd = JSON.parse(readFileSync(new URL("../src/generated/sd.json", import.meta.url), "utf8"));

for (const c of Object.values(sd.concepts) as { id: string; sim?: { type: string; params?: Record<string, number>; checks?: { run: string; metric: string; between: [number, number]; say: string }[] } }[]) {
  for (const ch of c.sim?.checks ?? []) {
    test(`sim ${c.id}: ${ch.say}`, () => {
      const m = scenario(c.sim!.type, c.sim!.params ?? {}, ch.run);
      expect(m[ch.metric], `${ch.metric} in ${JSON.stringify(m)}`).toBeGreaterThanOrEqual(ch.between[0]);
      expect(m[ch.metric]).toBeLessThanOrEqual(ch.between[1]);
    });
  }
}

// System design drills in the review queue (SPEC §12.5–12.6).
import { estimateGrade, offBy, parseAmount } from "../src/sd/grading";
import { buildSdSession, dayKind, sdFormatsFor, sdOrder } from "../src/sd/session";

test("estimate answers parse with units and grade by how far off they are", () => {
  expect(parseAmount("120K", "qps")).toBe(120_000);
  expect(parseAmount("1.2e5/s", "qps")).toBe(120_000);
  expect(parseAmount("180B", "count")).toBe(180e9);
  expect(parseAmount("90 TB", "bytes")).toBe(90e12);
  expect(parseAmount("2.5GB", "bytes")).toBe(2.5e9);
  expect(parseAmount("lots", "count")).toBeNull();
  expect(estimateGrade(offBy(100_000, 120_000))).toBe(4);
  expect(estimateGrade(offBy(200_000, 120_000))).toBe(3);
  expect(estimateGrade(offBy(1_000_000, 120_000))).toBe(2);
  expect(estimateGrade(offBy(10, 120_000))).toBe(1);
});

test("the system design queue follows the curriculum and puts due items in the warm-up", () => {
  const order = sdOrder(sd);
  const first = order[0];
  expect(first.kind).toBe("concept");
  const caseAt = order.findIndex((x) => x.kind === "case");
  for (const k of sd.cases[order[caseAt].id].concepts) expect(order.findIndex((x) => x.kind === "concept" && x.id === k)).toBeLessThan(caseAt);
  const now = Date.UTC(2026, 11, 15, 12);
  const empty = buildSdSession(sd, {}, now);
  expect(empty.warmup).toEqual([]);
  expect(empty.main).toMatchObject({ kind: first.kind, id: first.id });
  const key = `sd:${first.kind}:${first.id}`;
  const card = { due: now - 1000, stability: 2, difficulty: 5, elapsed_days: 1, scheduled_days: 1, reps: 1, lapses: 0, state: 2, last_review: now - 86400000 };
  const s = buildSdSession(sd, { [key]: { id: key, status: "new", rung: 0, fails: 0, card } as never }, now);
  expect(s.warmup[0]).toMatchObject({ key, format: sdFormatsFor(sd, first.kind, first.id)[1] });
  expect(s.main?.id).not.toBe(first.id);
  for (const id of sd.case_order) expect(sdFormatsFor(sd, "case", id)).toContain("estimate");
  expect([0, 1, 2, 3, 4, 5, 6].map((d) => dayKind(new Date(2026, 11, 13 + d, 12).getTime()))).toEqual(["light", "coding", "design", "coding", "coding", "design", "coding"]);
});
