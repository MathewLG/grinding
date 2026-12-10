import { useEffect, useRef } from "react";
import type { VizStruct } from "../../types";
import { cx } from "../ui";
import { BitsView, DpView, IntervalsView, UnionFindView } from "./more";

export const key = (v: unknown) => JSON.stringify(v);

export function fmt(v: unknown, quoteStrings = true): string {
  if (typeof v === "string") return quoteStrings ? `'${v}'` : v === " " ? "␣" : v;
  if (v === null || v === undefined) return "None";
  if (typeof v === "boolean") return v ? "True" : "False";
  if (Array.isArray(v)) return `[${v.map((x) => fmt(x)).join(", ")}]`;
  return String(v);
}

export const MARK_CELL: Record<string, string> = {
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

export const MARK_LABEL: Record<string, string> = {
  match: "match", hit: "found", mismatch: "mismatch", miss: "not found", insert: "added", push: "pushed", skip: "skipped",
};

export function marksMap(s: VizStruct): Map<string, string> {
  return new Map((s.marks ?? []).map(([k, v]) => [key(k), v]));
}

export function Title({ s, extra }: { s: VizStruct; extra?: string }) {
  return (
    <div className="mb-1.5 flex items-baseline gap-2">
      <span className="font-mono text-xs font-semibold text-ink">{s.name}</span>
      <span className="text-[10px] uppercase tracking-wider text-faint">{extra ?? s.kind}</span>
    </div>
  );
}

const CELL = 44;

/** Predict mode: cells become buttons, and after an answer the right (and a wrong) pick are outlined. */
export interface Pick { onPick?: (i: number) => void; right?: number; wrong?: number }

export function ArrayView({ s, pick }: { s: VizStruct; pick?: Pick }) {
  const values = (s.value as unknown[]) ?? [];
  const marks = marksMap(s);
  const pointers = Object.entries(s.pointers ?? {});
  const scroller = useRef<HTMLDivElement>(null);
  const isChars = values.length > 0 && values.every((v) => typeof v === "string" && v.length <= 1);
  // Cells share one width, wide enough for the longest value (lists of lists, long strings).
  const CW = Math.max(CELL, ...values.map((v) => fmt(v, !isChars).length * 8 + 14));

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
    const left = idx * CW;
    if (left < el.scrollLeft || left + CW > el.scrollLeft + el.clientWidth) el.scrollTo({ left: Math.max(0, left - el.clientWidth / 2), behavior: "smooth" });
  });

  return (
    <div>
      <Title s={s} extra={isChars ? "string" : "array"} />
      <div ref={scroller} className="overflow-x-auto scrollbar-thin pb-1">
        <div className="relative" style={{ width: Math.max(values.length, 1) * CW, paddingTop: maxLevel * 20 + 4 }}>
          {placed.map((p) => (
            <div
              key={p.label}
              className="viz-anim absolute left-0 flex flex-col items-center"
              style={{ width: CW, top: (maxLevel - 1 - p.level) * 20, transform: `translateX(${p.idx * CW}px)` }}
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
                <div key={i} className="flex flex-col items-center" style={{ width: CW }}>
                  <div style={{ width: CW - 4 }}
                    title={m ? MARK_LABEL[m] : undefined}
                    role={pick?.onPick ? "button" : undefined}
                    tabIndex={pick?.onPick ? 0 : undefined}
                    aria-label={pick?.onPick ? `${s.name}[${i}]` : undefined}
                    onClick={pick?.onPick ? () => pick.onPick!(i) : undefined}
                    onKeyDown={pick?.onPick ? (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); e.stopPropagation(); pick.onPick!(i); } } : undefined}
                    className={cx(
                      "viz-anim flex h-10 items-center justify-center rounded-md border font-mono text-sm",
                      m ? MARK_CELL[m] : pointed ? "border-ptr bg-ptr/10 text-ink" : "border-line-strong bg-raised text-ink",
                      pick?.onPick && "cursor-pointer ring-1 ring-accent/40 hover:ring-2 hover:ring-accent focus-visible:ring-2 focus-visible:ring-accent",
                      pick?.right === i && "ring-2 ring-ok",
                      pick?.wrong === i && "ring-2 ring-bad",
                    )}
                  >
                    {fmt(v, !isChars)}
                  </div>
                  <span className="mt-0.5 font-mono text-[10px] text-faint">{i}</span>
                </div>
              );
            })}
          </div>
          {s.range && s.range[1] >= s.range[0] && (
            <div className="viz-anim absolute flex flex-col items-center" aria-label={`window ${s.range[0]}..${s.range[1]}, size ${s.range[1] - s.range[0] + 1}`}
              style={{ left: s.range[0] * CW + 3, width: (s.range[1] - s.range[0] + 1) * CW - 6, bottom: -20 }}>
              <div className="h-2 w-full rounded-b-md border-x-2 border-b-2 border-accent/70" />
              <span className="font-mono text-[10px] leading-3 text-accent">size {s.range[1] - s.range[0] + 1}</span>
            </div>
          )}
        </div>
        {s.range && <div className="h-5" />}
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

export const SVG_MARK: Record<string, string> = {
  match: "fill-ok/20 stroke-ok", hit: "fill-ok/20 stroke-ok", mismatch: "fill-bad/20 stroke-bad", miss: "fill-bad/15 stroke-bad",
  insert: "fill-accent/20 stroke-accent", push: "fill-accent/20 stroke-accent", active: "fill-ptr/15 stroke-ptr",
  skip: "fill-transparent stroke-line opacity-50", done: "fill-ok/10 stroke-ok/60",
};

export function LinkedView({ s }: { s: VizStruct }) {
  const nodes = (s.value as [unknown, number | null, (number | null)?][]) ?? [];
  const markerId = `ah-${s.name.replace(/[^a-zA-Z0-9_-]/g, "_")}`;
  const marks = marksMap(s);
  const rowOf = (i: number) => s.rows?.[i] ?? 0;
  const NW = 44, NH = 34, STEP = 76, ARC = 46, LBL = 17;
  // Column of each node within its row, in registration order.
  const col: number[] = [];
  const perRow = new Map<number, number>();
  nodes.forEach((_, i) => { const r = rowOf(i); col.push(perRow.get(r) ?? 0); perRow.set(r, (perRow.get(r) ?? 0) + 1); });
  const rowIds = [...new Set(nodes.map((_, i) => rowOf(i)))].sort((a, b) => a - b);
  if (rowIds.length === 0) rowIds.push(0);
  const rowIndex = new Map(rowIds.map((r, k) => [r, k]));
  const pointers = Object.entries(s.pointers ?? {});
  const nullCol = perRow.get(rowIds[0]) ?? 0;
  const slot = (idx: number) => (idx < 0 ? { r: 0, c: nullCol } : { r: rowIndex.get(rowOf(idx)) ?? 0, c: col[idx] });
  const levels = new Map<string, number>();
  const placed = pointers.map(([label, idx]) => {
    const { r, c } = slot(idx);
    const k = `${r}:${c}`;
    const level = levels.get(k) ?? 0;
    levels.set(k, level + 1);
    return { label, r, c, level };
  });
  const maxLevel = Math.max(1, ...placed.map((p) => p.level + 1));
  const PTR = maxLevel * LBL + 8;
  const ROW_H = PTR + NH + ARC;
  const x = (c: number) => 4 + c * STEP;
  const yTop = (r: number) => r * ROW_H + PTR;
  const maxCols = Math.max(nullCol + 1, ...[...perRow.values()]);
  const width = x(maxCols) + 10;
  const height = rowIds.length * ROW_H - ARC + 34;
  const showNull = placed.some((p) => pointers.find(([l]) => l === p.label)?.[1] === -1);
  const arrows = nodes.map(([, next], i) => {
    const r = rowIndex.get(rowOf(i)) ?? 0, xi = x(col[i]), yi = yTop(r);
    if (next === null || next === undefined) {
      return (
        <g key={i} className="text-faint">
          <line x1={xi + NW} y1={yi + NH / 2} x2={xi + NW + 12} y2={yi + NH / 2} stroke="currentColor" strokeWidth={1.5} />
          <text x={xi + NW + 20} y={yi + NH / 2 + 4} textAnchor="middle" className="fill-faint font-mono text-[11px]">∅</text>
        </g>
      );
    }
    const rj = rowIndex.get(rowOf(next)) ?? 0, xj = x(col[next]), yj = yTop(rj);
    let d: string;
    if (rj === r && col[next] === col[i] + 1) d = `M ${xi + NW} ${yi + NH / 2} L ${xj - 3} ${yj + NH / 2}`;
    else if (rj === r) {
      const h = Math.min(ARC - 8, 14 + 7 * Math.abs(col[next] - col[i]));
      const a = xi + NW / 2 + (col[next] > col[i] ? 6 : -6), b = xj + NW / 2 + (col[next] > col[i] ? -6 : 6);
      d = `M ${a} ${yi + NH} C ${a} ${yi + NH + h}, ${b} ${yi + NH + h}, ${b} ${yj + NH + 3}`;
    } else {
      const down = rj > r;
      d = `M ${xi + NW / 2} ${down ? yi + NH : yi} L ${xj + NW / 2} ${down ? yj - 3 : yj + NH + 3}`;
    }
    const back = rj === r && col[next] <= col[i];
    return <path key={i} d={d} fill="none" stroke="currentColor" strokeWidth={1.5} markerEnd={`url(#${markerId})`} className={back ? "text-ptr" : "text-muted"} />;
  });
  const randoms = nodes.flatMap(([, , rnd], i) => {
    if (rnd === null || rnd === undefined) return [];
    const r = rowIndex.get(rowOf(i)) ?? 0, rj = rowIndex.get(rowOf(rnd)) ?? 0;
    const a = x(col[i]) + NW / 2 - 8, b = x(col[rnd]) + NW / 2 + 8, ya = yTop(r) + NH, yb = yTop(rj) + NH;
    const h = Math.min(ARC - 4, 18 + 6 * Math.abs(col[rnd] - col[i]));
    const d = rnd === i
      ? `M ${a} ${ya} C ${a - 14} ${ya + 22}, ${b + 14} ${ya + 22}, ${b} ${ya + 3}`
      : `M ${a} ${ya} C ${a} ${Math.max(ya, yb) + h}, ${b} ${Math.max(ya, yb) + h}, ${b} ${yb + 3}`;
    return [<path key={`r${i}`} d={d} fill="none" stroke="currentColor" strokeWidth={1.25} strokeDasharray="4 3" markerEnd={`url(#${markerId})`} className="text-accent" />];
  });
  const hasRandom = nodes.some((n) => n.length > 2);
  return (
    <div>
      <Title s={s} extra={hasRandom ? "linked list · dashed = random" : "linked list"} />
      <div className="overflow-x-auto scrollbar-thin pb-1">
        {nodes.length === 0 && !showNull ? (
          <div className="flex h-11 items-center px-2 text-xs italic text-faint">empty</div>
        ) : (
          <svg width={width} height={height} role="img" aria-label={`${s.name}: linked list`}>
            <defs>
              <marker id={markerId} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" fill="currentColor" />
              </marker>
            </defs>
            {arrows}
            {randoms}
            {nodes.map(([val], i) => {
              const r = rowIndex.get(rowOf(i)) ?? 0, m = marks.get(key(i));
              const pointed = placed.some((p) => p.r === r && p.c === col[i]);
              return (
                <g key={i} className="viz-anim">
                  <rect x={x(col[i])} y={yTop(r)} width={NW} height={NH} rx={6} strokeWidth={1.5}
                    className={m ? SVG_MARK[m] : pointed ? "fill-ptr/10 stroke-ptr" : "fill-raised stroke-line-strong"}>
                    {m && <title>{MARK_LABEL[m] ?? m}</title>}
                  </rect>
                  <text x={x(col[i]) + NW / 2} y={yTop(r) + NH / 2 + 5} textAnchor="middle" className="fill-ink font-mono text-sm">{fmt(val, false)}</text>
                </g>
              );
            })}
            {showNull && (
              <text x={x(nullCol) + NW / 2} y={yTop(0) + NH / 2 + 5} textAnchor="middle" className="fill-faint font-mono text-xs">None</text>
            )}
            {placed.map((p) => {
              const w = Math.max(18, p.label.length * 7 + 8);
              const cx0 = x(p.c) + NW / 2, y0 = p.r * ROW_H + PTR - 6 - (p.level + 1) * LBL;
              return (
                <g key={p.label}>
                  <rect x={cx0 - w / 2} y={y0} width={w} height={LBL - 2} rx={3} className="fill-ptr" />
                  <text x={cx0} y={y0 + LBL - 6} textAnchor="middle" className="fill-[#1a1200] font-mono text-[11px] font-bold">{p.label}</text>
                </g>
              );
            })}
          </svg>
        )}
      </div>
    </div>
  );
}

interface TreeValue { root: number | null; nodes: [number, unknown, number | null, number | null][] }

export function TreeView({ s, extra = "binary tree" }: { s: VizStruct; extra?: string }) {
  const tv = (s.value as TreeValue) ?? { root: null, nodes: [] };
  const byId = new Map(tv.nodes.map((n) => [n[0], n]));
  const marks = marksMap(s);
  const R = 16, DX = 40, DY = 58, LBL = 17;
  // In-order position gives x, depth gives y: a tidy layout where no two nodes overlap.
  const pos = new Map<number, { x: number; d: number }>();
  let order = 0, maxDepth = 0;
  const walk = (id: number | null, d: number) => {
    if (id === null || !byId.has(id) || pos.has(id)) return;
    const [, , l, r] = byId.get(id)!;
    walk(l, d + 1);
    pos.set(id, { x: order++, d });
    maxDepth = Math.max(maxDepth, d);
    walk(r, d + 1);
  };
  walk(tv.root, 0);
  const pointers = Object.entries(s.pointers ?? {});
  const levels = new Map<number, number>();
  const placed = pointers.filter(([, id]) => id >= 0 && pos.has(id)).map(([label, id]) => {
    const level = levels.get(id) ?? 0;
    levels.set(id, level + 1);
    return { label, id, level };
  });
  const nullLabels = pointers.filter(([, id]) => id < 0 || !pos.has(id)).map(([l]) => l);
  const top = Math.max(1, ...placed.map((p) => p.level + 1)) * LBL + 6;
  const cx = (id: number) => 8 + R + pos.get(id)!.x * DX;
  const cy = (id: number) => top + R + pos.get(id)!.d * DY;
  const width = 16 + 2 * R + Math.max(0, order - 1) * DX;
  const height = top + 2 * R + maxDepth * DY + 6;
  return (
    <div>
      <Title s={s} extra={extra} />
      {nullLabels.length > 0 && (
        <div className="mb-1 font-mono text-[11px] text-faint">{nullLabels.join(", ")} = None</div>
      )}
      <div className="overflow-x-auto scrollbar-thin pb-1">
        {tv.root === null ? (
          <div className="flex h-11 items-center px-2 text-xs italic text-faint">{s.kind === "heap" ? "empty heap" : "empty tree (None)"}</div>
        ) : (
          <svg width={width} height={height} className="mx-auto block" role="img" aria-label={`${s.name}: binary tree`}>
            {tv.nodes.flatMap(([id, , l, r]) =>
              [l, r].filter((c): c is number => c !== null && pos.has(c) && pos.has(id)).map((c) => (
                <line key={`${id}-${c}`} x1={cx(id)} y1={cy(id) + R} x2={cx(c)} y2={cy(c) - R} strokeWidth={1.5} className="viz-anim stroke-line-strong" />
              )),
            )}
            {tv.nodes.filter(([id]) => pos.has(id)).map(([id, val]) => {
              const m = marks.get(key(id));
              const pointed = placed.some((p) => p.id === id);
              return (
                <g key={id} className="viz-anim">
                  <circle cx={cx(id)} cy={cy(id)} r={R} strokeWidth={1.5}
                    className={m ? SVG_MARK[m] : pointed ? "fill-ptr/10 stroke-ptr" : "fill-raised stroke-line-strong"}>
                    {m && <title>{MARK_LABEL[m] ?? m}</title>}
                  </circle>
                  <text x={cx(id)} y={cy(id) + 4} textAnchor="middle" className="fill-ink font-mono text-xs">{fmt(val, false)}</text>
                </g>
              );
            })}
            {placed.map((p) => {
              const w = Math.max(18, p.label.length * 7 + 8);
              const y0 = cy(p.id) - R - 4 - (p.level + 1) * LBL;
              return (
                <g key={p.label}>
                  <rect x={cx(p.id) - w / 2} y={y0} width={w} height={LBL - 2} rx={3} className="fill-ptr" />
                  <text x={cx(p.id)} y={y0 + LBL - 6} textAnchor="middle" className="fill-[#1a1200] font-mono text-[11px] font-bold">{p.label}</text>
                </g>
              );
            })}
          </svg>
        )}
      </div>
    </div>
  );
}

interface TrieValue { root: number | null; nodes: [number, string, boolean, number[]][] }

/** A trie, top-down: leaves get consecutive columns and a parent sits above the middle of its children. The edge
 * character is written in the node; a word end has a double ring. */
export function TrieView({ s }: { s: VizStruct }) {
  const calls = s.kind === "calltree";
  const tv = (s.value as TrieValue) ?? { root: null, nodes: [] };
  const byId = new Map(tv.nodes.map((n) => [n[0], n]));
  const marks = marksMap(s);
  const R = 14, LBL = 17;
  // Call trees label nodes with text (e.g. "[1, 2]"), so their boxes are as wide as the longest label.
  const BW = calls ? Math.max(28, ...tv.nodes.map((n) => String(n[1]).length * 7 + 12)) : 2 * R;
  const DX = calls ? BW + 8 : 34, DY = calls ? 46 : 50;
  const pos = new Map<number, { x: number; d: number }>();
  let leaf = 0, maxDepth = 0;
  const walk = (id: number, d: number): number => {
    const n = byId.get(id);
    if (!n || pos.has(id)) return 0;
    maxDepth = Math.max(maxDepth, d);
    const xs = n[3].map((c) => walk(c, d + 1));
    const x = xs.length ? (xs[0] + xs[xs.length - 1]) / 2 : leaf++;
    pos.set(id, { x, d });
    return x;
  };
  if (tv.root !== null) walk(tv.root, 0);
  const pointers = Object.entries(s.pointers ?? {});
  const levels = new Map<number, number>();
  const placed = pointers.filter(([, id]) => id >= 0 && pos.has(id)).map(([label, id]) => {
    const level = levels.get(id) ?? 0;
    levels.set(id, level + 1);
    return { label, id, level };
  });
  const top = Math.max(1, ...placed.map((p) => p.level + 1)) * LBL + 6;
  const cx = (id: number) => 8 + BW / 2 + pos.get(id)!.x * DX;
  const cy = (id: number) => top + R + pos.get(id)!.d * DY;
  const width = 16 + BW + Math.max(0, leaf - 1) * DX;
  const height = top + 2 * R + maxDepth * DY + 6;
  return (
    <div>
      <Title s={s} extra={calls ? "recursion tree" : "trie"} />
      <div className="overflow-x-auto scrollbar-thin pb-1">
        <svg width={width} height={height} className="mx-auto block" role="img" aria-label={`${s.name}: ${calls ? "recursion tree" : "trie"}`}>
          {tv.nodes.flatMap(([id, , , kids]) => kids.filter((c) => pos.has(c) && pos.has(id)).map((c) => (
            <line key={`${id}-${c}`} x1={cx(id)} y1={cy(id) + R} x2={cx(c)} y2={cy(c) - R} strokeWidth={1.5} className="viz-anim stroke-line-strong" />
          )))}
          {tv.nodes.filter(([id]) => pos.has(id)).map(([id, label, end]) => {
            const m = marks.get(key(id));
            const pointed = placed.some((p) => p.id === id);
            return (
              <g key={id} className="viz-anim">
                {end && (calls
                  ? <rect x={cx(id) - BW / 2 - 3} y={cy(id) - R - 3} width={BW + 6} height={2 * R + 6} rx={8} strokeWidth={1.5} className="fill-none stroke-ok" />
                  : <circle cx={cx(id)} cy={cy(id)} r={R + 3} strokeWidth={1.5} className="fill-none stroke-ok" />)}
                {calls ? (
                  <rect x={cx(id) - BW / 2} y={cy(id) - R} width={BW} height={2 * R} rx={6} strokeWidth={1.5}
                    className={m ? SVG_MARK[m] : pointed ? "fill-ptr/10 stroke-ptr" : "fill-raised stroke-line-strong"}>
                    <title>{label + (end ? ", a solution" : "") + (m ? `, ${MARK_LABEL[m] ?? m}` : "")}</title>
                  </rect>
                ) : (
                  <circle cx={cx(id)} cy={cy(id)} r={R} strokeWidth={1.5}
                    className={m ? SVG_MARK[m] : pointed ? "fill-ptr/10 stroke-ptr" : "fill-raised stroke-line-strong"}>
                    <title>{(id === tv.root ? "root" : `'${label}'`) + (end ? ", end of a word" : "") + (m ? `, ${MARK_LABEL[m] ?? m}` : "")}</title>
                  </circle>
                )}
                <text x={cx(id)} y={cy(id) + 4} textAnchor="middle" className="fill-ink font-mono text-xs">{id === tv.root && !calls ? "·" : label}</text>
              </g>
            );
          })}
          {placed.map((p) => {
            const w = Math.max(18, p.label.length * 7 + 8);
            const y0 = cy(p.id) - R - 4 - (p.level + 1) * LBL;
            return (
              <g key={p.label}>
                <rect x={cx(p.id) - w / 2} y={y0} width={w} height={LBL - 2} rx={3} className="fill-ptr" />
                <text x={cx(p.id)} y={y0 + LBL - 6} textAnchor="middle" className="fill-[#1a1200] font-mono text-[11px] font-bold">{p.label}</text>
              </g>
            );
          })}
        </svg>
      </div>
    </div>
  );
}

type GraphValue = { nodes: unknown[]; edges: [unknown, unknown, unknown?][]; directed: boolean };

export function GraphView({ s }: { s: VizStruct }) {
  const g = (s.value as GraphValue) ?? { nodes: [], edges: [], directed: false };
  const marks = marksMap(s);
  const n = g.nodes.length;
  const longest = Math.max(1, ...g.nodes.map((v) => fmt(v, false).length));
  const R = Math.max(15, Math.ceil(longest * 3.7 + 5)); // fit the label (12px monospace ≈ 7.2px per character)
  const weighted = g.edges.some((e) => e[2] !== undefined && e[2] !== null);
  const radius = n <= 1 ? 0 : Math.max(weighted ? 90 : 48, (n * (2 * R + (weighted ? 40 : 18))) / (2 * Math.PI)); // weights need room
  const size = 2 * (radius + R + 18);
  const at = new Map(g.nodes.map((v, i) => {
    const a = -Math.PI / 2 + (2 * Math.PI * i) / Math.max(1, n);
    return [key(v), { x: size / 2 + radius * Math.cos(a), y: size / 2 + radius * Math.sin(a) }];
  }));
  const pointers = Object.entries(s.pointers ?? {}) as [string, unknown][];
  const pointed = new Map<string, string[]>();
  for (const [label, v] of pointers) pointed.set(key(v), [...(pointed.get(key(v)) ?? []), label]);
  return (
    <div>
      <Title s={s} extra={`${g.directed ? "directed " : ""}graph · ${n} ${n === 1 ? "node" : "nodes"}`} />
      <div className="overflow-x-auto scrollbar-thin pb-1">
        {n === 0 ? (
          <div className="flex h-11 items-center px-2 text-xs italic text-faint">empty graph</div>
        ) : (
          <svg width={size} height={size} className="mx-auto block" role="img" aria-label={`${s.name}: graph`}>
            <defs>
              <marker id={`arrow-${s.name.replace(/\W/g, "")}`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" className="fill-line-strong" />
              </marker>
            </defs>
            {g.edges.map(([a, b, w], i) => {
              const p = at.get(key(a)), q = at.get(key(b));
              if (!p || !q) return null;
              const dx = q.x - p.x, dy = q.y - p.y, len = Math.hypot(dx, dy) || 1;
              const m = marks.get(key([a, b])) ?? (g.directed ? undefined : marks.get(key([b, a])));
              // A weight sits beside the edge, nudged off the line (toward the tail on directed edges, so a↔b pairs don't collide).
              const t = g.directed ? 0.35 : 0.5;
              const wx = p.x + dx * t - (dy / len) * 9, wy = p.y + dy * t + (dx / len) * 9 + 4;
              return (
                <g key={i}>
                  <line x1={p.x + (dx / len) * R} y1={p.y + (dy / len) * R} x2={q.x - (dx / len) * (R + 2)} y2={q.y - (dy / len) * (R + 2)}
                    strokeWidth={m ? 2.5 : 1.5} className={cx("viz-anim", m ? (m === "miss" || m === "mismatch" ? "stroke-bad" : m === "skip" ? "stroke-line opacity-40" : "stroke-ok") : "stroke-line-strong")}
                    markerEnd={g.directed ? `url(#arrow-${s.name.replace(/\W/g, "")})` : undefined} />
                  {w !== undefined && w !== null && (
                    <text x={wx} y={wy} textAnchor="middle" className={cx("font-mono text-[10px]", m ? "fill-ink" : "fill-muted")}>{fmt(w, false)}</text>
                  )}
                </g>
              );
            })}
            {g.nodes.map((v) => {
              const p = at.get(key(v))!;
              const m = marks.get(key(v));
              const labels = pointed.get(key(v));
              return (
                <g key={key(v)} className="viz-anim">
                  <circle cx={p.x} cy={p.y} r={R} strokeWidth={1.5}
                    className={m ? SVG_MARK[m] : labels ? "fill-ptr/10 stroke-ptr" : "fill-raised stroke-line-strong"}>
                    {m && <title>{MARK_LABEL[m] ?? m}</title>}
                  </circle>
                  <text x={p.x} y={p.y + 4} textAnchor="middle" className="fill-ink font-mono text-xs">{fmt(v, false)}</text>
                  {labels && (
                    <text x={p.x} y={p.y - R - 4} textAnchor="middle" className="fill-ptr font-mono text-[11px] font-bold">{labels.join(", ")}</text>
                  )}
                </g>
              );
            })}
          </svg>
        )}
      </div>
    </div>
  );
}

function heapLabel(s: VizStruct): string {
  const n = (s.value as TreeValue)?.nodes.length ?? 0;
  return `heap · ${n} ${n === 1 ? "item" : "items"}`;
}

export function StructView({ s, pick }: { s: VizStruct; pick?: Pick }) {
  switch (s.kind) {
    case "array": return <ArrayView s={s} pick={pick} />;
    case "map": return <MapView s={s} />;
    case "set": return <SetView s={s} />;
    case "stack": return <StackView s={s} />;
    case "grid": return <GridView s={s} />;
    case "linked": return <LinkedView s={s} />;
    case "tree": return <TreeView s={s} />;
    case "trie": case "calltree": return <TrieView s={s} />;
    case "graph": return <GraphView s={s} />;
    case "heap": return <TreeView s={s} extra={heapLabel(s)} />;
    case "dp": return <DpView s={s} />;
    case "intervals": return <IntervalsView s={s} />;
    case "unionfind": return <UnionFindView s={s} />;
    case "bits": return <BitsView s={s} />;
    default: return null;
  }
}
