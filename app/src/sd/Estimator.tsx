import { t } from "../lib/i18n";
import { useMemo, useState } from "react";
import { Button } from "../components/ui";
import { evaluate, formatValue, roundish } from "./expr";
import type { Case } from "./types";

/** Estimation calculator (SPEC §12.4): change the inputs, every output and its formula update. */
export function Estimator({ est }: { est: Case["estimation"] }) {
  const defaults = useMemo(() => Object.fromEntries(Object.entries(est.inputs).map(([k, v]) => [k, v.value])), [est]);
  const [vals, setVals] = useState<Record<string, number>>(defaults);
  const results = useMemo(() => {
    const env = { ...vals };
    return est.outputs.map((o) => {
      try { env[o.id] = evaluate(o.formula, env); return { o, v: env[o.id] }; }
      catch (e) { return { o, err: e instanceof Error ? e.message : String(e) }; }
    });
  }, [vals, est]);
  const changed = Object.keys(vals).some((k) => vals[k] !== defaults[k]);

  return (
    <div className="flex flex-col gap-4">
      <div className="grid gap-3 sm:grid-cols-2">
        {Object.entries(est.inputs).map(([k, inp]) => (
          <label key={k} className="flex flex-col gap-1 rounded-lg border border-line bg-surface p-3 text-sm">
            <span className="flex items-baseline justify-between gap-2">
              <span>{inp.label}</span>
              <span className="font-mono text-xs text-faint">{k}</span>
            </span>
            <span className="flex items-center gap-2">
              <input type="number" value={vals[k]} step="any" aria-label={inp.label}
                onChange={(e) => { const n = Number(e.target.value); if (isFinite(n)) setVals({ ...vals, [k]: n }); }}
                className="w-32 rounded-md border border-line bg-canvas px-2 py-1 font-mono text-sm text-ink" />
              <span className="font-mono text-xs text-muted">≈ {roundish(vals[k])}</span>
            </span>
            {inp.min !== undefined && inp.max !== undefined && (
              <input type="range" aria-hidden="true" tabIndex={-1} className="accent-sky-400"
                min={Math.log10(inp.min)} max={Math.log10(inp.max)} step={0.01} value={Math.log10(Math.max(inp.min, vals[k]))}
                onChange={(e) => setVals({ ...vals, [k]: Number((10 ** Number(e.target.value)).toPrecision(2)) })} />
            )}
          </label>
        ))}
      </div>
      {changed && <div><Button variant="ghost" onClick={() => setVals(defaults)}>{t("Reset to the case's numbers")}</Button></div>}
      <table className="w-full text-left text-sm" aria-label={t("Estimates")}>
        <thead className="text-xs text-faint">
          <tr><th className="py-1 font-normal">{t("Estimate")}</th><th className="font-normal">{t("Formula")}</th><th className="text-right font-normal">{t("Value")}</th></tr>
        </thead>
        <tbody>
          {results.map(({ o, v, err }) => (
            <tr key={o.id} className="border-t border-line align-top">
              <td className="py-2 pr-3">
                {o.label}
                {o.note && <div className="mt-0.5 text-xs text-muted">{o.note}</div>}
              </td>
              <td className="py-2 pr-3 font-mono text-xs text-muted">{o.id} = {o.formula}</td>
              <td className="py-2 text-right font-mono text-ptr">{err ? <span className="text-bad">{err}</span> : formatValue(v!, o.unit)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
