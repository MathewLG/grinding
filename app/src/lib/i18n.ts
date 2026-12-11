// Interface language. The interface is translated; problem and system design content stays in English.
// Strings are written in English in the code and looked up in the Spanish dictionary by that text, so a missing
// entry falls back to English instead of breaking. e2e/i18n.spec.ts checks that every t("…") has an entry.
import { ES } from "./i18n-es";

export type Lang = "en" | "es";
const KEY = "lang";

function detect(): Lang {
  try {
    const saved = localStorage.getItem(KEY);
    if (saved === "en" || saved === "es") return saved;
  } catch { /* no storage (tests in Node) */ }
  return typeof navigator !== "undefined" && navigator.language?.toLowerCase().startsWith("es") ? "es" : "en";
}

export const lang: Lang = detect();

/** Switching language reloads the page, so every string is rendered once in the right language. */
export function setLang(l: Lang) {
  localStorage.setItem(KEY, l);
  location.reload();
}

/** Translate `en`; `{name}` placeholders are filled from `vars`. */
export function t(en: string, vars?: Record<string, string | number>): string {
  const s = lang === "es" ? ES[en] ?? en : en;
  return vars ? s.replace(/\{(\w+)\}/g, (m, k: string) => (k in vars ? String(vars[k]) : m)) : s;
}

/** English or Spanish by count: plural("{n} review", "{n} reviews", n). Both forms must be keys. */
export function plural(one: string, many: string, n: number, vars: Record<string, string | number> = {}): string {
  return t(n === 1 ? one : many, { n, ...vars });
}
