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
