import { useEffect, useRef } from "react";
import type { VizStruct } from "../../types";
import { cx } from "../ui";

const key = (v: unknown) => JSON.stringify(v);

export function fmt(v: unknown, quoteStrings = true): string {
  if (typeof v === "string") return quoteStrings ? `'${v}'` : v === " " ? "␣" : v;
  if (v === null || v === undefined) return "None";
  if (typeof v === "boolean") return v ? "True" : "False";
  if (Array.isArray(v)) return `[${v.map((x) => fmt(x)).join(", ")}]`;
  return String(v);
}

const MARK_CELL: Record<string, string> = {
  match: "border-ok bg-ok/20 text-ink",
  hit: "border-ok bg-ok/20 text-ink",
  mismatch: "border-bad bg-bad/20 text-ink",
  miss: "border-bad bg-bad/15 text-ink",
  insert: "border-accent bg-accent/20 text-ink",
  push: "border-accent bg-accent/20 text-ink",
  active: "border-ptr bg-ptr/15 text-ink",
  skip: "border-line text-faint bg-transparent opacity-50 line-through",
  done: "border-line-strong text-muted",
};

const MARK_LABEL: Record<string, string> = {
  match: "match", hit: "found", mismatch: "mismatch", miss: "not found", insert: "added", push: "pushed", skip: "skipped",
};

function marksMap(s: VizStruct): Map<string, string> {
  return new Map((s.marks ?? []).map(([k, v]) => [key(k), v]));
}

function Title({ s, extra }: { s: VizStruct; extra?: string }) {
  return (
    <div className="mb-1.5 flex items-baseline gap-2">
      <span className="font-mono text-xs font-semibold text-ink">{s.name}</span>
      <span className="text-[10px] uppercase tracking-wider text-faint">{extra ?? s.kind}</span>
    </div>
  );
}

const CELL = 44;

export function ArrayView({ s }: { s: VizStruct }) {
  const values = (s.value as unknown[]) ?? [];
  const marks = marksMap(s);
  const pointers = Object.entries(s.pointers ?? {});
  const scroller = useRef<HTMLDivElement>(null);
  const isChars = values.every((v) => typeof v === "string" && v.length <= 1);

  // Group pointers by index so several labels on one cell stack vertically.
  const levels = new Map<number, number>();
  const placed = pointers.map(([label, idx]) => {
    const level = levels.get(idx) ?? 0;
    levels.set(idx, level + 1);
    return { label, idx, level };
  });
  const maxLevel = Math.max(0, ...placed.map((p) => p.level + 1));

  useEffect(() => {
    const el = scroller.current;
    if (!el || placed.length === 0) return;
    const idx = placed[0].idx;
    const left = idx * CELL;
    if (left < el.scrollLeft || left + CELL > el.scrollLeft + el.clientWidth) el.scrollTo({ left: Math.max(0, left - el.clientWidth / 2), behavior: "smooth" });
  });

  return (
    <div>
      <Title s={s} extra={isChars ? "string" : "array"} />
      <div ref={scroller} className="overflow-x-auto scrollbar-thin pb-1">
        <div className="relative" style={{ width: Math.max(values.length, 1) * CELL, paddingTop: maxLevel * 20 + 4 }}>
          {placed.map((p) => (
            <div
              key={p.label}
              className="viz-anim absolute left-0 flex flex-col items-center"
              style={{ width: CELL, top: (maxLevel - 1 - p.level) * 20, transform: `translateX(${p.idx * CELL}px)` }}
            >
              <span className="rounded bg-ptr px-1.5 font-mono text-[11px] font-bold leading-4 text-[#1a1200]">{p.label}</span>
              {p.level === 0 && <span className="text-[10px] leading-none text-ptr">▼</span>}
            </div>
          ))}
          <div className="flex">
            {values.length === 0 && <div className="flex h-11 items-center px-2 text-xs italic text-faint">empty</div>}
            {values.map((v, i) => {
              const m = marks.get(key(i));
              const pointed = placed.some((p) => p.idx === i);
              return (
                <div key={i} className="flex flex-col items-center" style={{ width: CELL }}>
                  <div
                    title={m ? MARK_LABEL[m] : undefined}
                    className={cx(
                      "viz-anim flex h-10 w-10 items-center justify-center rounded-md border font-mono text-sm",
                      m ? MARK_CELL[m] : pointed ? "border-ptr bg-ptr/10 text-ink" : "border-line-strong bg-raised text-ink",
                    )}
                  >
                    {fmt(v, !isChars)}
                  </div>
                  <span className="mt-0.5 font-mono text-[10px] text-faint">{i}</span>
                </div>
              );
            })}
          </div>
          {s.range && (
            <div
              className="viz-anim absolute bottom-[-6px] h-1.5 rounded-full bg-accent/60"
              style={{ left: s.range[0] * CELL + 4, width: (s.range[1] - s.range[0] + 1) * CELL - 8 }}
            />
          )}
        </div>
      </div>
    </div>
  );
}

export function MapView({ s }: { s: VizStruct }) {
  const pairs = (s.value as [unknown, unknown][]) ?? [];
  const marks = marksMap(s);
  const present = new Set(pairs.map(([k]) => key(k)));
  const ghosts = (s.marks ?? []).filter(([k, m]) => m === "miss" && !present.has(key(k)));
  // Align the arrow and values across rows: the key column is as wide as the longest key.
  const keyWidth = `${Math.max(1, ...pairs.map(([k]) => fmt(k).length))}ch`;
  return (
    <div className="min-w-[9rem]">
      <Title s={s} extra="hash map" />
      <div className="overflow-hidden rounded-md border border-line">
        {pairs.length === 0 && ghosts.length === 0 && <div className="px-3 py-2 text-xs italic text-faint">empty</div>}
        {pairs.map(([k, v]) => {
          const m = marks.get(key(k));
          return (
            <div key={key(k)} style={{ gridTemplateColumns: `${keyWidth} auto 1fr` }} className={cx("viz-pop grid items-center gap-3 border-b border-line px-3 py-1 font-mono text-sm last:border-b-0", m && MARK_CELL[m])}>
              <span className="whitespace-nowrap">{fmt(k)}</span>
              <span className="text-faint">→</span>
              <span>{fmt(v)}</span>
            </div>
          );
        })}
        {ghosts.map(([k]) => (
          <div key={`ghost-${key(k)}`} className="viz-pop flex items-center justify-between gap-4 border-t border-dashed border-bad/60 bg-bad/10 px-3 py-1 font-mono text-sm text-bad">
            <span>{fmt(k)}</span>
            <span className="text-xs">not found</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function SetView({ s }: { s: VizStruct }) {
  const items = (s.value as unknown[]) ?? [];
  const marks = marksMap(s);
  const present = new Set(items.map(key));
  const ghosts = (s.marks ?? []).filter(([k, m]) => m === "miss" && !present.has(key(k)));
  return (
    <div className="min-w-[9rem]">
      <Title s={s} extra="hash set" />
      <div className="flex min-h-10 flex-wrap gap-1.5 rounded-md border border-line p-2">
        {items.length === 0 && ghosts.length === 0 && <span className="text-xs italic text-faint">empty</span>}
        {items.map((v) => {
          const m = marks.get(key(v));
          return (
            <span key={key(v)} className={cx("viz-pop rounded-md border px-2 py-0.5 font-mono text-sm", m ? MARK_CELL[m] : "border-line-strong bg-raised")}>
              {fmt(v)}
            </span>
          );
        })}
        {ghosts.map(([v]) => (
          <span key={`g-${key(v)}`} className="rounded-md border border-dashed border-bad/70 px-2 py-0.5 font-mono text-sm text-bad">{fmt(v)}?</span>
        ))}
      </div>
    </div>
  );
}

export function StackView({ s }: { s: VizStruct }) {
  const items = (s.value as unknown[]) ?? [];
  const marks = marksMap(s);
  return (
    <div className="min-w-[6rem] pr-12">
      <Title s={s} extra="stack" />
      <div className="flex min-h-24 w-24 flex-col-reverse justify-start gap-1 rounded-b-md border-x-2 border-b-2 border-line-strong p-1.5">
        {items.length === 0 && <span className="py-2 text-center text-xs italic text-faint">empty</span>}
        {items.map((v, i) => {
          const m = marks.get(key(i));
          const top = i === items.length - 1;
          return (
            <div key={i} className={cx("viz-pop relative flex h-8 items-center justify-center rounded border font-mono text-sm", m ? MARK_CELL[m] : top ? "border-ptr bg-ptr/10" : "border-line-strong bg-raised")}>
              {fmt(v, false)}
              {top && <span className="absolute -right-11 text-[10px] font-semibold text-ptr">← top</span>}
            </div>
          );
        })}
      </div>
    </div>
  );
}

const GCELL = 30;

export function GridView({ s }: { s: VizStruct }) {
  const rows = (s.value as unknown[][]) ?? [];
  const marks = marksMap(s);
  const b = s.blocks ?? 0;
  const cols = Math.max(0, ...rows.map((r) => r.length));
  const edge = (i: number, n: number) => (b && i % b === 0 && i > 0 && i < n ? "2px solid var(--color-muted)" : undefined);
  return (
    <div>
      <Title s={s} extra={`grid ${rows.length}×${cols}`} />
      <div className="overflow-x-auto scrollbar-thin pb-1">
        <div className="inline-grid rounded-md border-2 border-muted" style={{ gridTemplateColumns: `repeat(${cols}, ${GCELL}px)` }}>
          {rows.flatMap((row, r) =>
            row.map((v, c) => {
              const m = marks.get(key([r, c]));
              const empty = v === "." || v === null;
              return (
                <div
                  key={`${r}-${c}`}
                  title={m ? `(${r}, ${c}) ${MARK_LABEL[m] ?? m}` : `(${r}, ${c})`}
                  className={cx(
                    "viz-anim flex items-center justify-center border border-line font-mono text-xs",
                    m ? MARK_CELL[m] : "bg-raised",
                    empty && !m && "text-faint",
                  )}
                  style={{ height: GCELL, borderTop: edge(r, rows.length), borderLeft: edge(c, cols) }}
                >
                  {empty ? "·" : fmt(v, false)}
                </div>
              );
            }),
          )}
        </div>
      </div>
    </div>
  );
}

export function StructView({ s }: { s: VizStruct }) {
  switch (s.kind) {
    case "array": return <ArrayView s={s} />;
    case "map": return <MapView s={s} />;
    case "set": return <SetView s={s} />;
    case "stack": return <StackView s={s} />;
    case "grid": return <GridView s={s} />;
    default: return null;
  }
}
