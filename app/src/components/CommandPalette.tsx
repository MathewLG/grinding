import { useEffect, useMemo, useRef, useState } from "react";
import { patterns, problems } from "../content";
import { href } from "../lib/router";
import { loadSd } from "../sd/data";
import type { SdContent } from "../sd/types";
import { DifficultyBadge, cx } from "./ui";
import type { Difficulty } from "../types";

/** One searchable destination. `keywords` adds words that match without being shown. */
export interface Entry { kind: "Problem" | "Pattern" | "Concept" | "Case study" | "Page"; title: string; hint?: string; keywords?: string; href: string; difficulty?: Difficulty }

const PAGES: Entry[] = [
  { kind: "Page", title: "Today's session", keywords: "daily 30 minutes start", href: href.today() },
  { kind: "Page", title: "Home: coding patterns", keywords: "curriculum list", href: href.home() },
  { kind: "Page", title: "Home: system design", keywords: "sd design track", href: href.design() },
  { kind: "Page", title: "Pattern ID drill", keywords: "recognition quiz", href: href.drill() },
  { kind: "Page", title: "Mixed practice", keywords: "interleaved hidden pattern", href: href.mixed() },
  { kind: "Page", title: "Coding mock interview", keywords: "timed interview", href: href.codingMockPicker() },
  { kind: "Page", title: "System design practice", keywords: "sd drills", href: href.sdPractice() },
  { kind: "Page", title: "Cheat sheet & exports", keywords: "print pdf markdown solutions zip git", href: href.cheatsheet() },
  { kind: "Page", title: "Stats", keywords: "streak accuracy mistakes journal", href: href.stats() },
  { kind: "Page", title: "Questions inbox", keywords: "inbox questions export", href: href.inbox() },
  { kind: "Page", title: "Settings", keywords: "backup sync export import", href: href.settings() },
];

const patternTitle = (id: string) => patterns.find((p) => p.id === id)?.title ?? id;

export function codingEntries(): Entry[] {
  return [
    ...PAGES,
    ...patterns.map((p): Entry => ({ kind: "Pattern", title: p.title, hint: `${p.problems.length} problems`, href: href.pattern(p.id) })),
    ...Object.values(problems).map((p): Entry => ({
      kind: "Problem", title: p.title, hint: patternTitle(p.pattern.split("/")[0]), difficulty: p.difficulty,
      keywords: `${p.id} ${p.lists.join(" ")} ${p.lists.includes("blind75") ? "b75" : ""}`, href: href.problem(p.id),
    })),
  ];
}

export function sdEntries(sd: SdContent): Entry[] {
  return [
    ...sd.concept_order.map((id): Entry => ({ kind: "Concept", title: sd.concepts[id].title, hint: "System design concept", keywords: sd.concepts[id].area, href: href.concept(id) })),
    ...sd.case_order.map((id): Entry => ({ kind: "Case study", title: sd.cases[id].title, hint: `${sd.cases[id].level} case study`, href: href.caseStudy(id) })),
  ];
}

const norm = (s: string) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");

/** Every word of the query must appear in the title or keywords; title prefix and word-start matches rank first. */
export function search(entries: Entry[], query: string, limit = 12): Entry[] {
  const words = norm(query).split(/\s+/).filter(Boolean);
  if (!words.length) return entries.filter((e) => e.kind === "Page").slice(0, limit);
  const scored: [number, Entry][] = [];
  for (const e of entries) {
    const title = norm(e.title);
    const hay = `${title} ${norm(e.hint ?? "")} ${norm(e.keywords ?? "")}`;
    if (!words.every((w) => hay.includes(w))) continue;
    const q = words.join(" ");
    let score = 0;
    if (title === q) score += 100;
    if (title.startsWith(q)) score += 50;
    for (const w of words) {
      if (new RegExp(`(^|[^a-z0-9])${w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}`).test(title)) score += 10;
      else if (title.includes(w)) score += 4;
    }
    if (e.kind === "Problem") score += 1;
    scored.push([score, e]);
  }
  return scored.sort((a, b) => b[0] - a[0] || a[1].title.localeCompare(b[1].title)).slice(0, limit).map(([, e]) => e);
}

const OPEN_EVENT = "grinding:open-palette";
export const openPalette = () => window.dispatchEvent(new Event(OPEN_EVENT));

/** Ctrl+K / ⌘K (or the search button in the top bar): jump to any problem, pattern, concept, case study or page. */
export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const [sd, setSd] = useState<SdContent | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const returnFocus = useRef<HTMLElement | null>(null);

  useEffect(() => {
    const show = () => { returnFocus.current = document.activeElement as HTMLElement | null; setOpen(true); };
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.key.toLowerCase() === "k") { e.preventDefault(); show(); }
    };
    window.addEventListener("keydown", onKey);
    window.addEventListener(OPEN_EVENT, show);
    return () => { window.removeEventListener("keydown", onKey); window.removeEventListener(OPEN_EVENT, show); };
  }, []);

  useEffect(() => {
    if (!open) return;
    setQuery(""); setActive(0);
    requestAnimationFrame(() => input.current?.focus());
    void loadSd().then(setSd);
  }, [open]);

  const entries = useMemo(() => [...codingEntries(), ...(sd ? sdEntries(sd) : [])], [sd]);
  const results = useMemo(() => search(entries, query), [entries, query]);

  const close = () => { setOpen(false); returnFocus.current?.focus?.(); };
  const go = (e: Entry) => { setOpen(false); location.hash = e.href; };

  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/60 px-3 pt-[12vh]" onMouseDown={(e) => { if (e.target === e.currentTarget) close(); }}>
      <div role="dialog" aria-modal="true" aria-label="Search" className="w-full max-w-xl overflow-hidden rounded-xl border border-line-strong bg-surface shadow-2xl">
        <input ref={input} value={query} placeholder="Search problems, patterns, concepts, pages…"
          role="combobox" aria-expanded="true" aria-controls="palette-results" aria-label="Search"
          aria-activedescendant={results[active] ? `palette-${active}` : undefined}
          onChange={(e) => { setQuery(e.target.value); setActive(0); }}
          onKeyDown={(e) => {
            if (e.key === "Escape") { e.preventDefault(); close(); }
            else if (e.key === "ArrowDown") { e.preventDefault(); setActive((a) => Math.min(results.length - 1, a + 1)); }
            else if (e.key === "ArrowUp") { e.preventDefault(); setActive((a) => Math.max(0, a - 1)); }
            else if (e.key === "Enter" && results[active]) { e.preventDefault(); go(results[active]); }
          }}
          className="w-full border-b border-line bg-transparent px-4 py-3 text-base outline-none placeholder:text-faint" />
        <ul id="palette-results" role="listbox" aria-label="Results" className="max-h-[50vh] overflow-y-auto py-1">
          {results.map((e, i) => (
            <li key={e.href} id={`palette-${i}`} role="option" aria-selected={i === active}
              onMouseMove={() => setActive(i)} onClick={() => go(e)}
              className={cx("flex cursor-pointer items-center gap-3 px-4 py-2", i === active && "bg-raised")}>
              <span className="w-20 shrink-0 text-[11px] uppercase tracking-wider text-faint">{e.kind}</span>
              <span className="min-w-0 flex-1 truncate text-sm">{e.title}</span>
              {e.hint && <span className="hidden truncate text-xs text-muted sm:inline">{e.hint}</span>}
              {e.difficulty && <DifficultyBadge d={e.difficulty} />}
            </li>
          ))}
          {!results.length && <li className="px-4 py-3 text-sm text-muted">Nothing matches “{query}”.</li>}
        </ul>
        <div className="flex gap-4 border-t border-line px-4 py-2 text-[11px] text-faint">
          <span>↑↓ to move</span><span>Enter to open</span><span>Esc to close</span>
        </div>
      </div>
    </div>
  );
}
