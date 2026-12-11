import { t } from "../lib/i18n";
import { useEffect, useState } from "react";
import { Button, cx } from "../components/ui";
import { InlineMarkdown } from "../components/Markdown";
import { Diagram } from "./Diagram";
import type { SdFrame } from "./frames";
import type { Case, CatalogEntry } from "./types";

/** Steps through diagram frames (stages, request flows, failures) with narration, like the coding visualizer. */
export function DiagramPlayer({ c, catalog, frames, label }: { c: Case; catalog: Record<string, CatalogEntry>; frames: SdFrame[]; label: string }) {
  const [i, setI] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [selected, setSelected] = useState<string | null>(null);
  const last = frames.length - 1;
  const f = frames[Math.min(i, last)];
  useEffect(() => { setI(0); setPlaying(false); }, [frames]);
  useEffect(() => {
    if (!playing) return;
    if (i >= last) { setPlaying(false); return; }
    const tm = setTimeout(() => setI(i + 1), 2200);
    return () => clearTimeout(tm);
  }, [playing, i, last]);
  const comp = selected ? c.components.find((x) => x.id === selected) : undefined;
  const cat = comp ? catalog[comp.type] : undefined;

  return (
    <div className="flex flex-col gap-3">
      {f.banner && (
        <div className="rounded-lg border border-warn/50 bg-warn/10 px-3 py-2 text-sm" role="note" aria-label={t("What broke")}>
          <span className="mr-2 font-semibold text-warn">{t("What broke")}</span>{f.banner}
        </div>
      )}
      <div className="rounded-xl border border-line bg-surface p-3">
        {f.title && <div className="mb-2 flex items-center justify-between gap-2 text-sm font-semibold">
          <span>{f.title}</span>
          {f.latency !== undefined && <span className="rounded bg-ptr/15 px-2 py-0.5 font-mono text-xs text-ptr" aria-label={t("Latency so far")}>{t("{n} ms so far", { n: f.latency })}</span>}
        </div>}
        <Diagram components={c.components} edges={c.edges} catalog={catalog} state={f.state} selected={selected}
          onSelect={(id) => setSelected(selected === id ? null : id)} label={`${label}: ${f.title ?? ""}`} />
      </div>
      <div aria-live="polite" className="min-h-[3.5rem] rounded-lg border border-accent/30 bg-accent/5 px-4 py-3 text-[0.95rem] leading-relaxed">
        <span className="mr-2 font-mono text-xs text-accent">{i + 1}/{frames.length}</span>
        <InlineMarkdown text={f.say} />
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <Button variant="secondary" onClick={() => { setPlaying(false); setI(Math.max(0, i - 1)); }} disabled={i === 0}><span aria-hidden="true">◀ </span>{t("Prev")}<span className="sr-only">{t("ious step")}</span></Button>
        <Button variant="primary" className="min-w-[5.5rem]" onClick={() => { if (i >= last) setI(0); setPlaying((p) => !p); }}>
          {playing ? t("❚❚ Pause") : i >= last ? t("↺ Replay") : t("▶ Play")}
        </Button>
        <Button variant="secondary" onClick={() => { setPlaying(false); setI(Math.min(last, i + 1)); }} disabled={i >= last}>{t("Next")}<span className="sr-only">{t(" step")}</span><span aria-hidden="true"> ▶</span></Button>
        <input type="range" min={0} max={last} value={i} aria-label={t("Scrub steps")} onChange={(e) => { setPlaying(false); setI(Number(e.target.value)); }}
          className="mx-1 min-w-24 flex-1 accent-sky-400" />
      </div>
      {comp && cat ? (
        <div className="rounded-lg border border-line bg-surface p-3 text-sm" role="region" aria-label={t("About {name}", { name: comp.label ?? cat.label })}>
          <div className="mb-1 font-semibold">{comp.label ?? cat.label}{comp.note && <span className="ml-2 font-normal text-muted">{comp.note}</span>}</div>
          <dl className="grid gap-1 sm:grid-cols-[6rem_1fr]">
            <dt className="text-faint">{t("Role")}</dt><dd>{cat.role}</dd>
            <dt className="text-faint">{t("Scaling")}</dt><dd>{cat.scaling}</dd>
            <dt className={cx("text-faint")}>{t("If it fails")}</dt><dd><InlineMarkdown text={cat.failure} /></dd>
          </dl>
        </div>
      ) : <p className="text-xs text-faint">Tap a component to see its role, how it scales and what happens when it fails.</p>}
    </div>
  );
}
