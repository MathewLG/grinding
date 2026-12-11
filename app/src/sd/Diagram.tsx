import { t } from "../lib/i18n";
import { useEffect, useState } from "react";
import { cx } from "../components/ui";
import type { CatalogEntry, Component } from "./types";

const CW = 140, RH = 92, BW = 118, BH = 50, PAD = 16;

export interface DiagramState {
  visible: Set<string>;
  added?: Set<string>; // fades in with an accent ring (staged evolution)
  killed?: Set<string>;
  active?: { from: string; to: string; async?: boolean; step: number };
}

const reduced = () => typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

/** An architecture diagram laid out on a grid (`at: [col, row]`). Tap a component to see its role. */
export function Diagram({ components, edges, catalog, state, selected, onSelect, label, grid, onCell }: {
  components: Component[]; edges: [string, string][]; catalog: Record<string, CatalogEntry>; state: DiagramState;
  selected?: string | null; onSelect?: (id: string) => void; label: string;
  /** The diagram builder: a fixed grid whose empty cells are buttons. */
  grid?: { cols: number; rows: number }; onCell?: (col: number, row: number) => void;
}) {
  const cols = Math.max(grid?.cols ?? 0, ...components.map((c) => c.at[0] + 1));
  const rows = Math.max(grid?.rows ?? 0, ...components.map((c) => c.at[1] + 1));
  const taken = new Set(components.map((c) => `${c.at[0]},${c.at[1]}`));
  const center = new Map(components.map((c) => [c.id, { x: PAD + c.at[0] * CW + BW / 2, y: PAD + c.at[1] * RH + BH / 2 }]));
  const width = PAD * 2 + (cols - 1) * CW + BW;
  const height = PAD * 2 + (rows - 1) * RH + BH;
  const killed = state.killed ?? new Set<string>();
  const shown = components.filter((c) => state.visible.has(c.id));
  const act = state.active;
  const [motion, setMotion] = useState(!reduced());
  useEffect(() => setMotion(!reduced()), []);
  const isActive = (a: string, b: string) => !!act && ((act.from === a && act.to === b) || (act.from === b && act.to === a));

  return (
    <div className="overflow-x-auto scrollbar-thin">
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} role="group" aria-label={label} className="mx-auto block">
        {onCell && Array.from({ length: cols * rows }, (_, i) => [i % cols, Math.floor(i / cols)]).filter(([c, r]) => !taken.has(`${c},${r}`)).map(([c, r]) => (
          <rect key={`cell-${c}-${r}`} x={PAD + c * CW} y={PAD + r * RH} width={BW} height={BH} rx={8} role="button" tabIndex={0}
            aria-label={t("Empty cell, column {c}, row {r}", { c: c + 1, r: r + 1 })} onClick={() => onCell(c, r)}
            onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onCell(c, r); } }}
            strokeDasharray="4 4" className="cursor-pointer fill-transparent stroke-line outline-none hover:stroke-accent focus-visible:stroke-accent" />
        ))}
        {edges.filter(([a, b]) => state.visible.has(a) && state.visible.has(b)).map(([a, b]) => {
          const p = center.get(a)!, q = center.get(b)!;
          const dead = killed.has(a) || killed.has(b);
          const on = isActive(a, b);
          return (
            <line key={`${a}-${b}`} x1={p.x} y1={p.y} x2={q.x} y2={q.y} strokeWidth={on ? 3 : 1.5}
              strokeDasharray={dead || (on && act?.async) ? "5 4" : undefined}
              className={cx("transition-all duration-300", dead ? "stroke-bad/50" : on ? "stroke-ptr" : "stroke-line-strong")} />
          );
        })}
        {shown.map((c) => {
          const p = center.get(c.id)!;
          const cat = catalog[c.type];
          const dead = killed.has(c.id);
          const fresh = state.added?.has(c.id);
          const hot = act && (act.from === c.id || act.to === c.id);
          const tone = dead ? "fill-bad/10 stroke-bad" : hot ? "fill-ptr/15 stroke-ptr" : fresh ? "fill-accent/15 stroke-accent" : "fill-raised stroke-line-strong";
          const x = p.x - BW / 2, y = p.y - BH / 2;
          return (
            <g key={c.id} role="button" tabIndex={0} aria-description={c.note} aria-label={`${c.label ?? cat.label}${c.id !== c.type && !c.label ? ` (${c.id})` : ""}${dead ? t(", down") : ""}`}
              aria-pressed={selected === c.id} onClick={() => onSelect?.(c.id)}
              onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onSelect?.(c.id); } }}
              className={cx("cursor-pointer outline-none transition-opacity duration-500 focus-visible:[&>*:first-child]:stroke-accent", dead && "opacity-70")}>
              <rect x={x} y={y} width={BW} height={BH} rx={8} className="fill-surface" />
              <Shape shape={cat.shape} x={x} y={y} className={cx(tone, selected === c.id && "stroke-[2.5]")} />
              <text x={p.x} y={p.y + (cat.shape === "cylinder" ? 6 : 2)} textAnchor="middle" className="pointer-events-none fill-ink text-[12px] font-medium">{c.label ?? cat.label}</text>
              {dead && <text aria-hidden="true" x={x + BW - 10} y={y + 14} textAnchor="middle" className="fill-bad text-[13px] font-bold">✕</text>}
            </g>
          );
        })}
        {/* Notes sit outside the buttons so each button's visible text is exactly its name. */}
        {shown.filter((c) => c.note).map((c) => {
          const p = center.get(c.id)!;
          return <text key={`note-${c.id}`} aria-hidden="true" x={p.x} y={p.y + BH / 2 + 13} textAnchor="middle" className="pointer-events-none fill-faint text-[9px]">{c.note}</text>;
        })}
        {act && center.has(act.from) && center.has(act.to) && (() => {
          const p = center.get(act.from)!, q = center.get(act.to)!;
          return (
            <circle key={act.step} r={7} cx={motion ? undefined : q.x} cy={motion ? undefined : q.y}
              className={act.async ? "fill-accent" : "fill-ptr"} stroke="#0a0e14" strokeWidth={2}>
              {motion && <animateMotion dur="0.7s" fill="freeze" path={`M ${p.x} ${p.y} L ${q.x} ${q.y}`} />}
            </circle>
          );
        })()}
      </svg>
    </div>
  );
}

function Shape({ shape, x, y, className }: { shape: CatalogEntry["shape"]; x: number; y: number; className: string }) {
  const common = { strokeWidth: 1.5, className: cx("transition-colors duration-300", className) };
  if (shape === "cylinder") {
    const e = 7;
    return (
      <g>
        <path d={`M ${x} ${y + e} L ${x} ${y + BH - e} A ${BW / 2} ${e} 0 0 0 ${x + BW} ${y + BH - e} L ${x + BW} ${y + e}`} {...common} />
        <ellipse cx={x + BW / 2} cy={y + e} rx={BW / 2} ry={e} {...common} />
      </g>
    );
  }
  if (shape === "queue") {
    return (
      <g>
        <rect x={x} y={y} width={BW} height={BH} rx={6} {...common} />
        {[1, 2, 3].map((k) => <line key={k} x1={x + BW - 10 * k - 4} x2={x + BW - 10 * k - 4} y1={y + 8} y2={y + BH - 8} className="stroke-line-strong" />)}
      </g>
    );
  }
  if (shape === "cloud") return <rect x={x} y={y} width={BW} height={BH} rx={BH / 2} {...common} />;
  if (shape === "person") {
    return (
      <g>
        <rect x={x} y={y} width={BW} height={BH} rx={14} {...common} />
        <circle cx={x + 14} cy={y + 18} r={5} className="fill-none stroke-muted" />
        <path d={`M ${x + 6} ${y + 36} Q ${x + 14} ${y + 24} ${x + 22} ${y + 36}`} className="fill-none stroke-muted" />
      </g>
    );
  }
  return <rect x={x} y={y} width={BW} height={BH} rx={8} {...common} />;
}
