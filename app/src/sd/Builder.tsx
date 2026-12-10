// The simple diagram builder of the design worksheet (SPEC §12.5): place components on a grid, connect them.
import { useState } from "react";
import { Button, cx } from "../components/ui";
import { Diagram } from "./Diagram";
import type { CatalogEntry, Component } from "./types";

export interface Sketch { comps: Component[]; edges: [string, string][] }
export const emptySketch = (): Sketch => ({ comps: [], edges: [] });

const GRID = { cols: 6, rows: 4 };

export function Builder({ sketch, onChange, catalog }: { sketch: Sketch; onChange: (s: Sketch) => void; catalog: Record<string, CatalogEntry> }) {
  const [adding, setAdding] = useState<string | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const types = Object.keys(catalog);

  const place = (col: number, row: number) => {
    if (!adding) return;
    let n = 1;
    while (sketch.comps.some((c) => c.id === `${adding}-${n}`)) n++;
    onChange({ ...sketch, comps: [...sketch.comps, { id: `${adding}-${n}`, type: adding, at: [col, row] }] });
  };
  const select = (id: string) => {
    if (selected && selected !== id) {
      const has = sketch.edges.some(([a, b]) => (a === selected && b === id) || (a === id && b === selected));
      onChange({ ...sketch, edges: has ? sketch.edges.filter(([a, b]) => !((a === selected && b === id) || (a === id && b === selected))) : [...sketch.edges, [selected, id]] });
      setSelected(null);
    } else setSelected(selected === id ? null : id);
  };
  const remove = () => {
    if (!selected) return;
    onChange({ comps: sketch.comps.filter((c) => c.id !== selected), edges: sketch.edges.filter(([a, b]) => a !== selected && b !== selected) });
    setSelected(null);
  };

  return (
    <div className="flex flex-col gap-2">
      <div className="flex flex-wrap gap-1.5" role="group" aria-label="Components to add">
        {types.map((t) => (
          <button key={t} aria-pressed={adding === t} onClick={() => setAdding(adding === t ? null : t)}
            className={cx("rounded-md border px-2 py-1 text-xs", adding === t ? "border-accent bg-accent/15 text-ink" : "border-line text-muted hover:text-ink")}>
            {catalog[t].label}
          </button>
        ))}
      </div>
      <p className="text-xs text-muted" aria-live="polite">
        {adding ? `Click an empty cell to place a ${catalog[adding].label.toLowerCase()}.`
          : selected ? "Click another component to connect it (or disconnect), or remove this one."
          : "Pick a component above, then click an empty cell. Click two components to connect them."}
      </p>
      <div className="rounded-lg border border-line bg-canvas p-2">
        <Diagram components={sketch.comps} edges={sketch.edges} catalog={catalog} state={{ visible: new Set(sketch.comps.map((c) => c.id)) }}
          selected={selected} onSelect={select} label="Your diagram" grid={GRID} onCell={place} />
      </div>
      <div className="flex gap-2">
        <Button onClick={remove} disabled={!selected}>Remove selected</Button>
        <Button onClick={() => { onChange(emptySketch()); setSelected(null); }} disabled={!sketch.comps.length}>Clear</Button>
      </div>
    </div>
  );
}

/** Which kinds of component the learner's sketch shares with the reference design. */
export function compareSketch(mine: Sketch, reference: Component[]) {
  const a = new Set(mine.comps.map((c) => c.type));
  const b = new Set(reference.map((c) => c.type));
  return {
    both: [...b].filter((t) => a.has(t)),
    missing: [...b].filter((t) => !a.has(t)),
    extra: [...a].filter((t) => !b.has(t)),
  };
}
