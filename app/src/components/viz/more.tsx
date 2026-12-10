// The later primitives (SPEC §6.1): DP table with dependency arrows, intervals timeline, union-find forest, bit rows.
import type { VizStruct } from "../../types";
import { cx } from "../ui";
import { MARK_CELL, MARK_LABEL, SVG_MARK, Title, fmt, key, marksMap } from "./structures";

const svgId = (s: VizStruct, what: string) => `${what}-${s.name.replace(/\W/g, "")}`;

function pointerLabels(s: VizStruct): Map<string, string[]> {
  const out = new Map<string, string[]>();
  for (const [label, v] of Object.entries(s.pointers ?? {})) out.set(key(v), [...(out.get(key(v)) ?? []), label]);
  return out;
}

/** A 1-D or 2-D DP table. Arrows run into a cell from the cells its value was computed from. */
export function DpView({ s }: { s: VizStruct }) {
  const raw = (s.value as unknown[]) ?? [];
  const twoD = raw.length > 0 && raw.every((r) => Array.isArray(r));
  const rows = (twoD ? raw : [raw]) as unknown[][];
  const nCols = Math.max(0, ...rows.map((r) => r.length));
  const marks = marksMap(s);
  const ptrs = pointerLabels(s);
  const cellKey = (r: number, c: number) => (twoD ? key([r, c]) : key(c));
  const toRC = (cell: unknown): [number, number] => (twoD && Array.isArray(cell) ? [Number(cell[0]), Number(cell[1])] : [0, Number(cell)]);
  const colLabels = s.col_labels ?? Array.from({ length: nCols }, (_, i) => i);
  const rowLabels = s.row_labels ?? rows.map((_, i) => i);
  const longest = Math.max(1, ...rows.flat().map((v) => fmt(v, false).length));
  const CW = Math.max(38, longest * 8 + 14);
  const CH = 34;
  const LW = twoD ? 30 : 0;
  const TOP = 18;
  const cx0 = (c: number) => LW + c * CW + CW / 2;
  const cy0 = (r: number) => TOP + r * CH + CH / 2;
  const deps = (s.deps ?? []).map(([to, from]) => ({ to: toRC(to), from: from.map(toRC) }));
  const sources = new Set(deps.flatMap((d) => d.from.map(([r, c]) => `${r},${c}`)));
  const targets = new Set(deps.map((d) => `${d.to[0]},${d.to[1]}`));
  const width = LW + nCols * CW;
  const height = TOP + rows.length * CH;
  const arrow = svgId(s, "dep");

  return (
    <div>
      <Title s={s} extra={twoD ? `dp table ${rows.length}×${nCols}` : "dp table"} />
      <div className="overflow-x-auto scrollbar-thin pb-1">
        {nCols === 0 ? <div className="flex h-11 items-center px-2 text-xs italic text-faint">empty</div> : (
          <div className="relative" style={{ width, height }}>
            {colLabels.slice(0, nCols).map((l, c) => (
              <div key={`c${c}`} className="absolute text-center font-mono text-[10px] text-faint" style={{ left: LW + c * CW, width: CW, top: 0 }}>{fmt(l, false)}</div>
            ))}
            {twoD && rows.map((_, r) => (
              <div key={`r${r}`} className="absolute flex items-center justify-end pr-1.5 font-mono text-[10px] text-faint" style={{ left: 0, width: LW, top: TOP + r * CH, height: CH }}>{fmt(rowLabels[r], false)}</div>
            ))}
            {rows.map((row, r) => row.map((v, c) => {
              const m = marks.get(cellKey(r, c));
              const labels = ptrs.get(twoD ? key([r, c]) : key(c));
              const rc = `${r},${c}`;
              return (
                <div key={rc} title={m ? MARK_LABEL[m] ?? m : undefined}
                  className={cx("viz-anim absolute flex items-center justify-center rounded border font-mono text-sm",
                    m ? MARK_CELL[m] : labels ? "border-ptr bg-ptr/10 text-ink" : "border-line-strong bg-raised text-ink",
                    targets.has(rc) && "ring-2 ring-ptr", sources.has(rc) && !targets.has(rc) && "ring-1 ring-ptr/60")}
                  style={{ left: LW + c * CW + 2, top: TOP + r * CH + 2, width: CW - 4, height: CH - 4 }}>
                  {fmt(v, false)}
                  {labels && <span className="absolute -top-2 right-0.5 rounded bg-ptr px-1 font-mono text-[9px] font-bold leading-3 text-[#1a1200]">{labels.join(",")}</span>}
                </div>
              );
            }))}
            {deps.length > 0 && (
              <svg className="pointer-events-none absolute inset-0" width={width} height={height} aria-hidden="true">
                <defs>
                  <marker id={arrow} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
                    <path d="M 0 0 L 10 5 L 0 10 z" className="fill-ptr" />
                  </marker>
                </defs>
                {deps.flatMap((d, i) => d.from.map(([r, c], j) => {
                  const x1 = cx0(c), y1 = cy0(r), x2 = cx0(d.to[1]), y2 = cy0(d.to[0]);
                  const dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy) || 1;
                  const ux = dx / len, uy = dy / len, pad = Math.min(13, len / 3);
                  const bend = len > CW * 1.5 ? 14 : 6; // long hops curve more so they clear the cells between
                  const mx = (x1 + x2) / 2 - uy * bend, my = (y1 + y2) / 2 + ux * bend;
                  return <path key={`${i}-${j}`} d={`M ${x1 + ux * pad} ${y1 + uy * pad} Q ${mx} ${my} ${x2 - ux * pad} ${y2 - uy * pad}`}
                    fill="none" strokeWidth={1.75} className="viz-anim stroke-ptr" markerEnd={`url(#${arrow})`} />;
                }))}
              </svg>
            )}
          </div>
        )}
      </div>
      {deps.length > 0 && <p className="sr-only">{deps.map((d) => `Cell ${d.to.join(",")} comes from ${d.from.map((f) => f.join(",")).join(" and ")}.`).join(" ")}</p>}
    </div>
  );
}

/** Intervals as bars on a number line, one per row, with optional labelled sweep lines. */
export function IntervalsView({ s }: { s: VizStruct }) {
  const items = ((s.value as unknown[][]) ?? []).map((iv) => [Number(iv[0]), Number(iv[1])] as [number, number]);
  const marks = marksMap(s);
  const sweeps = Object.entries(s.pointers ?? {}).map(([label, x]) => ({ label, x: Number(x) }));
  const xs = [...items.flat(), ...sweeps.map((p) => p.x)];
  let lo = Math.min(...xs), hi = Math.max(...xs);
  if (!isFinite(lo)) { lo = 0; hi = 1; }
  if (lo === hi) hi = lo + 1;
  const LEFT = Math.max(56, ...items.map(([a, b]) => `[${a}, ${b}]`.length * 6.6 + 10));
  const W = 360, ROW = 22, TOP = sweeps.length ? 16 : 6;
  const x = (t: number) => LEFT + ((t - lo) / (hi - lo)) * W;
  const height = TOP + items.length * ROW + 26;
  const span = hi - lo;
  const stepT = span <= 20 ? 1 : Math.pow(10, Math.floor(Math.log10(span / 5))) * ([1, 2, 5].find((m) => span / (Math.pow(10, Math.floor(Math.log10(span / 5))) * m) <= 10) ?? 10);
  const ticks: number[] = [];
  for (let t = Math.ceil(lo / stepT) * stepT; t <= hi + 1e-9; t += stepT) ticks.push(Number(t.toFixed(6)));
  const tickEvery = Math.ceil(ticks.length / 12);
  const axisY = TOP + items.length * ROW + 4;

  return (
    <div>
      <Title s={s} extra={`intervals · ${items.length}`} />
      <div className="overflow-x-auto scrollbar-thin pb-1">
        {items.length === 0 ? <div className="flex h-11 items-center px-2 text-xs italic text-faint">no intervals</div> : (
          <svg width={LEFT + W + 16} height={height} role="img"
            aria-label={`${s.name}: ${items.map(([a, b]) => `[${a}, ${b}]`).join(", ")}${sweeps.length ? `; ${sweeps.map((p) => `${p.label} at ${p.x}`).join(", ")}` : ""}`}>
            {items.map(([a, b], i) => {
              const m = marks.get(key(i));
              const y = TOP + i * ROW;
              return (
                <g key={i} className="viz-anim">
                  <text x={LEFT - 8} y={y + 13} textAnchor="end" className={cx("font-mono text-[10px]", m === "skip" ? "fill-faint" : "fill-muted")}>[{a}, {b}]</text>
                  <rect x={x(a)} y={y + 3} width={Math.max(3, x(b) - x(a))} height={13} rx={3} strokeWidth={1.5}
                    className={m ? SVG_MARK[m] : "fill-accent/25 stroke-accent/70"}>
                    {m && <title>{MARK_LABEL[m] ?? m}</title>}
                  </rect>
                </g>
              );
            })}
            <line x1={LEFT} x2={LEFT + W} y1={axisY} y2={axisY} className="stroke-line-strong" />
            {ticks.map((t, i) => (
              <g key={t}>
                <line x1={x(t)} x2={x(t)} y1={axisY} y2={axisY + 4} className="stroke-line-strong" />
                {i % tickEvery === 0 && <text x={x(t)} y={axisY + 15} textAnchor="middle" className="fill-faint font-mono text-[9px]">{t}</text>}
              </g>
            ))}
            {sweeps.map((p) => (
              <g key={p.label} className="viz-anim">
                <line x1={x(p.x)} x2={x(p.x)} y1={TOP - 4} y2={axisY} strokeDasharray="4 3" strokeWidth={1.5} className="stroke-ptr" />
                <text x={x(p.x)} y={TOP - 6} textAnchor="middle" className="fill-ptr font-mono text-[10px] font-bold">{p.label}={p.x}</text>
              </g>
            ))}
          </svg>
        )}
      </div>
    </div>
  );
}

interface UfValue { ids: unknown[]; nodes: unknown[]; parent: number[] }

/** A union-find parent array drawn as a forest: each node hangs under its parent; roots sit on top. */
export function UnionFindView({ s }: { s: VizStruct }) {
  const v = (s.value as UfValue) ?? { ids: [], nodes: [], parent: [] };
  const n = v.nodes.length;
  const marks = marksMap(s);
  const ptrs = pointerLabels(s);
  const kids: number[][] = Array.from({ length: n }, () => []);
  const isRoot = (i: number) => v.parent[i] === i || v.parent[i] < 0 || v.parent[i] >= n;
  for (let i = 0; i < n; i++) if (!isRoot(i)) kids[v.parent[i]].push(i);
  const R = Math.max(14, Math.max(1, ...v.nodes.map((x) => fmt(x, false).length)) * 3.7 + 6);
  const SLOT = 2 * R + 12, LEVEL = 50;
  const pos = new Map<number, { x: number; y: number }>();
  let next = 0, maxDepth = 0;
  const place = (i: number, depth: number, seen: Set<number>): number => {
    seen.add(i);
    maxDepth = Math.max(maxDepth, depth);
    const cs = kids[i].filter((c) => !seen.has(c));
    const xs = cs.map((c) => place(c, depth + 1, seen));
    const xPos = xs.length ? (xs[0] + xs[xs.length - 1]) / 2 : (next++ + 0.5) * SLOT;
    pos.set(i, { x: xPos, y: 22 + R + depth * LEVEL });
    return xPos;
  };
  const seen = new Set<number>();
  const roots = Array.from({ length: n }, (_, i) => i).filter(isRoot);
  for (const r of roots) { place(r, 0, seen); next += 0.4; }
  for (let i = 0; i < n; i++) if (!seen.has(i)) place(i, 0, seen); // a malformed cycle: still draw every node
  const width = Math.max(SLOT, next * SLOT);
  const height = 22 + 2 * R + maxDepth * LEVEL + 8;
  const arrow = svgId(s, "uf");

  return (
    <div>
      <Title s={s} extra={`union-find · ${roots.length} ${roots.length === 1 ? "set" : "sets"}`} />
      <div className="overflow-x-auto scrollbar-thin pb-1">
        {n === 0 ? <div className="flex h-11 items-center px-2 text-xs italic text-faint">empty</div> : (
          <svg width={width} height={height} role="img"
            aria-label={`${s.name}: ${roots.length} sets. ${Array.from({ length: n }, (_, i) => i).filter((i) => !isRoot(i)).map((i) => `${fmt(v.nodes[i], false)} → ${fmt(v.nodes[v.parent[i]], false)}`).join(", ")}`}>
            <defs>
              <marker id={arrow} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" className="fill-line-strong" />
              </marker>
            </defs>
            {Array.from({ length: n }, (_, i) => i).filter((i) => !isRoot(i)).map((i) => {
              const a = pos.get(i)!, b = pos.get(v.parent[i])!;
              const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
              return <line key={`e${i}`} className="viz-anim stroke-line-strong" strokeWidth={1.5} markerEnd={`url(#${arrow})`}
                x1={a.x + (dx / len) * R} y1={a.y + (dy / len) * R} x2={b.x - (dx / len) * (R + 2)} y2={b.y - (dy / len) * (R + 2)} />;
            })}
            {v.nodes.map((label, i) => {
              const p = pos.get(i)!;
              const id = key(v.ids[i]);
              const m = marks.get(id);
              const labels = ptrs.get(id);
              return (
                <g key={id} className="viz-anim">
                  {isRoot(i) && <circle cx={p.x} cy={p.y} r={R + 3} fill="none" strokeWidth={1} className="stroke-line-strong" />}
                  <circle cx={p.x} cy={p.y} r={R} strokeWidth={1.5}
                    className={m ? SVG_MARK[m] : labels ? "fill-ptr/10 stroke-ptr" : "fill-raised stroke-line-strong"}>
                    {m && <title>{MARK_LABEL[m] ?? m}</title>}
                  </circle>
                  <text x={p.x} y={p.y + 4} textAnchor="middle" className="fill-ink font-mono text-xs">{fmt(label, false)}</text>
                  {labels && <text x={p.x} y={p.y - R - (isRoot(i) ? 7 : 4)} textAnchor="middle" className="fill-ptr font-mono text-[11px] font-bold">{labels.join(", ")}</text>}
                </g>
              );
            })}
          </svg>
        )}
      </div>
    </div>
  );
}

interface BitsValue { rows: number[]; ints: number[]; width: number; labels: unknown[] | null }

/** Integers as rows of binary digits, bit 0 on the right. A pointer highlights one bit column. */
export function BitsView({ s }: { s: VizStruct }) {
  const v = (s.value as BitsValue) ?? { rows: [], ints: [], width: 4, labels: null };
  const marks = marksMap(s);
  const cols = Object.entries(s.pointers ?? {}).map(([label, k]) => ({ label, k: Number(k) }));
  const colLabel = new Map<number, string[]>();
  for (const c of cols) colLabel.set(c.k, [...(colLabel.get(c.k) ?? []), c.label]);
  const bitsOf = (x: number) => Array.from({ length: v.width }, (_, j) => Math.floor(x / 2 ** (v.width - 1 - j)) % 2);
  return (
    <div>
      <Title s={s} extra={`bits · ${v.width} wide`} />
      <div className="overflow-x-auto scrollbar-thin pb-1">
        <table className="border-separate border-spacing-0.5 font-mono text-xs">
          <thead>
            <tr>
              {v.labels && <th />}
              {Array.from({ length: v.width }, (_, j) => v.width - 1 - j).map((bit) => (
                <th key={bit} className={cx("w-6 text-center text-[9px] font-normal", colLabel.has(bit) ? "text-ptr" : "text-faint")}>
                  {colLabel.has(bit) ? <span className="font-bold">{colLabel.get(bit)!.join(",")}</span> : bit}
                </th>
              ))}
              <th />
            </tr>
          </thead>
          <tbody>
            {v.rows.map((x, r) => {
              const rowMark = marks.get(key(r));
              return (
                <tr key={r}>
                  {v.labels && <td className="pr-2 text-right text-muted">{fmt(v.labels[r], false)}</td>}
                  {bitsOf(x).map((b, j) => {
                    const bit = v.width - 1 - j;
                    const m = marks.get(key([r, bit])) ?? rowMark;
                    return (
                      <td key={bit} title={m ? MARK_LABEL[m] ?? m : undefined}
                        className={cx("viz-anim h-7 w-6 rounded border text-center",
                          m ? MARK_CELL[m] : colLabel.has(bit) ? "border-ptr bg-ptr/10" : "border-line bg-raised",
                          !m && (b ? "text-ink" : "text-faint"))}>
                        {b}
                      </td>
                    );
                  })}
                  <td className="pl-2 text-muted">= {v.ints[r]}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
