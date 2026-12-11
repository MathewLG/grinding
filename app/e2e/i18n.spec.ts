import { expect, test } from "@playwright/test";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { ES } from "../src/lib/i18n-es";

const src = join(fileURLToPath(new URL(".", import.meta.url)), "..", "src");
const files = (dir: string): string[] => readdirSync(dir).flatMap((f) => {
  const p = join(dir, f);
  return statSync(p).isDirectory() ? (f === "generated" ? [] : files(p)) : /\.tsx?$/.test(f) ? [p] : [];
});

// Every literal passed to t(…) or plural(…) needs a Spanish entry; otherwise it would silently show in English.
test("i18n: every interface string has a Spanish translation", () => {
  const missing = new Set<string>();
  const literal = /"((?:[^"\\]|\\.)*)"/g;
  for (const f of files(src).filter((p) => !p.endsWith("i18n.ts"))) {
    const code = readFileSync(f, "utf8");
    for (const m of code.matchAll(/\b(?:t|plural)\(\s*((?:"(?:[^"\\]|\\.)*"\s*,?\s*)+)/g)) {
      for (const s of m[1].matchAll(literal)) {
        const key = JSON.parse(`"${s[1]}"`);
        if (!(key in ES)) missing.add(`${f.slice(src.length + 1)}: ${key}`);
      }
    }
  }
  expect([...missing]).toEqual([]);
});

test("i18n: placeholders match between English and Spanish", () => {
  const vars = (s: string) => [...s.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort().join(",");
  const bad = Object.entries(ES).filter(([en, es]) => vars(en) !== vars(es)).map(([en]) => en);
  expect(bad).toEqual([]);
});
