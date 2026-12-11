import { t } from "../lib/i18n";
import type { Growth } from "../types";

/** How time grows: "doubling n multiplies the time by about 2^k". */
export function describeExponent(k: number): string {
  if (k < 1.3) return t("about linear, O(n)");
  if (k < 1.6) return t("around O(n log n)");
  if (k < 2.4) return t("about quadratic, O(n²)");
  return t("worse than quadratic");
}

const W = 320;
const H = 180;
const PAD = { l: 44, r: 16, t: 12, b: 30 };

/** Log-log plot of the learner's times and the reference's, with O(n), O(n log n) and O(n²) guides through the
 * learner's first point. Straight lines on a log-log plot are power laws, and steeper means faster growth. */
export function GrowthChart({ g, mine = t("Yours") }: { g: Growth; mine?: string }) {
  const xs = g.n.map((n) => Math.log(n));
  const all = [...g.ms, ...g.ref_ms].map((t) => Math.log(Math.max(t, 1e-3)));
  const n0 = g.n[0];
  const t0 = Math.max(g.ms[0], 1e-3);
  const guides = [
    { label: "O(n)", dy: 10, f: (n: number) => t0 * (n / n0) },
    { label: "O(n log n)", dy: -3, f: (n: number) => t0 * (n / n0) * (Math.log(n) / Math.log(n0)) },
    { label: "O(n²)", dy: -3, f: (n: number) => t0 * (n / n0) ** 2 },
  ];
  const nLast = g.n[g.n.length - 1];
  for (const gd of guides) all.push(Math.log(gd.f(nLast)));
  const [x0, x1] = [Math.min(...xs), Math.max(...xs)];
  const [y0, y1] = [Math.min(...all), Math.max(...all)];
  const sx = (x: number) => PAD.l + ((x - x0) / (x1 - x0 || 1)) * (W - PAD.l - PAD.r);
  const sy = (y: number) => H - PAD.b - ((y - y0) / (y1 - y0 || 1)) * (H - PAD.t - PAD.b);
  const pt = (n: number, t: number) => `${sx(Math.log(n)).toFixed(1)},${sy(Math.log(Math.max(t, 1e-3))).toFixed(1)}`;
  const line = (ts: number[]) => g.n.map((n, i) => pt(n, ts[i])).join(" ");
  const fmtMs = (t: number) => (t >= 10 ? t.toFixed(0) : t >= 1 ? t.toFixed(1) : t.toFixed(2));
  return (
    <figure className="flex flex-col gap-1">
      <svg viewBox={`0 0 ${W} ${H}`} role="img" className="w-full max-w-sm"
        aria-label={t("Running time against input size, log-log scale. {mine} grows like n to the {a}; the reference like n to the {b}.", { mine, a: String(g.exponent), b: String(g.ref_exponent) })}>
        <line x1={PAD.l} y1={H - PAD.b} x2={W - PAD.r} y2={H - PAD.b} className="stroke-line" />
        <line x1={PAD.l} y1={PAD.t} x2={PAD.l} y2={H - PAD.b} className="stroke-line" />
        {guides.map((gd) => (
          <g key={gd.label} className="text-faint">
            <line x1={sx(Math.log(n0))} y1={sy(Math.log(t0))} x2={sx(Math.log(nLast))} y2={sy(Math.log(gd.f(nLast)))}
              stroke="currentColor" strokeDasharray="3 3" strokeWidth={1} />
            <text x={sx(Math.log(nLast)) - 2} y={sy(Math.log(gd.f(nLast))) + gd.dy} textAnchor="end" fontSize={9} fill="currentColor">{gd.label}</text>
          </g>
        ))}
        <polyline points={line(g.ref_ms)} fill="none" className="stroke-ok" strokeWidth={2} />
        <polyline points={line(g.ms)} fill="none" className="stroke-warn" strokeWidth={2} />
        {g.n.map((n, i) => (
          <g key={n}>
            <circle cx={sx(Math.log(n))} cy={sy(Math.log(Math.max(g.ref_ms[i], 1e-3)))} r={3} className="fill-ok" />
            <circle cx={sx(Math.log(n))} cy={sy(Math.log(Math.max(g.ms[i], 1e-3)))} r={3} className="fill-warn" />
            <text x={sx(Math.log(n))} y={H - PAD.b + 14} textAnchor={i === 0 ? "start" : i === g.n.length - 1 ? "end" : "middle"} fontSize={9} className="fill-faint">n={n.toLocaleString()}</text>
          </g>
        ))}
        <text x={PAD.l - 4} y={sy(Math.log(Math.max(g.ms[g.ms.length - 1], 1e-3))) + 3} textAnchor="end" fontSize={9} className="fill-warn">
          {fmtMs(g.ms[g.ms.length - 1])} ms
        </text>
      </svg>
      <figcaption className="text-xs text-muted">
        <span className="text-warn">{mine}</span>: {t("time grows like")} n<sup>{g.exponent}</sup> ({describeExponent(g.exponent ?? 0)}),{" "}
        {t("so doubling n multiplies it by about {x}×.", { x: (2 ** (g.exponent ?? 0)).toFixed(1) })}{" "}
        <span className="text-ok">{t("Reference")}</span>: n<sup>{g.ref_exponent}</sup> ({describeExponent(g.ref_exponent ?? 0)}).{" "}
        {t("Log-log scale: a steeper line grows faster.")}
      </figcaption>
    </figure>
  );
}
