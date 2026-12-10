// Estimation formulas: arithmetic over named inputs (the CSP forbids eval). Same grammar as scripts/sd_lib.py:
// numbers (1e6 too), names, + - * / // **, unary minus, parentheses, and ceil/floor/max/min/log2/round/sqrt.
const FUNCS: Record<string, (...a: number[]) => number> = {
  ceil: Math.ceil, floor: Math.floor, max: Math.max, min: Math.min, log2: Math.log2, sqrt: Math.sqrt,
  round: (x) => Math.round(x),
};

type Tok = { t: "num"; v: number } | { t: "name"; v: string } | { t: "op"; v: string };

function lex(src: string): Tok[] {
  const out: Tok[] = [];
  const re = /\s*(?:(\d+(?:\.\d*)?(?:e[+-]?\d+)?|\.\d+)|([A-Za-z_]\w*)|(\*\*|\/\/|[-+*/(),]))/gy;
  let m: RegExpExecArray | null;
  let pos = 0;
  while (pos < src.length && (m = re.exec(src))) {
    pos = re.lastIndex;
    if (m[1] !== undefined) out.push({ t: "num", v: parseFloat(m[1]) });
    else if (m[2] !== undefined) out.push({ t: "name", v: m[2] });
    else out.push({ t: "op", v: m[3] });
  }
  if (src.slice(pos).trim()) throw new Error(`Can't read "${src.slice(pos)}"`);
  return out;
}

export function evaluate(src: string, env: Record<string, number>): number {
  const toks = lex(src);
  let i = 0;
  const peek = () => toks[i];
  const eat = (v: string) => { const t = toks[i]; if (t?.t === "op" && t.v === v) { i++; return true; } return false; };
  // expr := term (('+'|'-') term)* ; term := unary (('*'|'/'|'//') unary)* ; unary := '-' unary | power ;
  // power := atom ('**' unary)?   (right-associative, binds tighter than unary minus on its left, like Python)
  const expr = (): number => { let v = term(); for (;;) { if (eat("+")) v += term(); else if (eat("-")) v -= term(); else return v; } };
  const term = (): number => {
    let v = unary();
    for (;;) { if (eat("*")) v *= unary(); else if (eat("//")) v = Math.floor(v / unary()); else if (eat("/")) v /= unary(); else return v; }
  };
  const unary = (): number => (eat("-") ? -unary() : eat("+") ? unary() : power());
  const power = (): number => { const b = atom(); return eat("**") ? b ** unary() : b; };
  const atom = (): number => {
    const t = peek();
    if (!t) throw new Error("Formula ends too early");
    i++;
    if (t.t === "num") return t.v;
    if (t.t === "name") {
      if (eat("(")) {
        const f = FUNCS[t.v];
        if (!f) throw new Error(`Unknown function ${t.v}`);
        const args: number[] = [];
        if (!eat(")")) { do args.push(expr()); while (eat(",")); if (!eat(")")) throw new Error("Missing )"); }
        return f(...args);
      }
      if (!(t.v in env)) throw new Error(`Unknown name ${t.v}`);
      return env[t.v];
    }
    if (t.v === "(") { const v = expr(); if (!eat(")")) throw new Error("Missing )"); return v; }
    throw new Error(`Unexpected ${t.v}`);
  };
  const v = expr();
  if (i !== toks.length) throw new Error("Extra text after the formula");
  return v;
}

/** Two significant figures with a suffix, the way you'd write it on a whiteboard. */
export function roundish(x: number): string {
  if (!isFinite(x)) return String(x);
  const a = Math.abs(x);
  const units: [number, string][] = [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e3, "K"]];
  for (const [n, s] of units) if (a >= n) return `${sig(x / n)}${s}`;
  return sig(x);
}

function sig(x: number): string {
  return String(Number(x.toPrecision(2)));
}

export function formatValue(x: number, unit: string): string {
  if (unit === "bytes" || unit === "bytes_per_s") {
    const units = ["B", "KB", "MB", "GB", "TB", "PB", "EB"];
    let k = 0, v = x;
    while (Math.abs(v) >= 1000 && k < units.length - 1) { v /= 1000; k++; }
    return `${sig(v)} ${units[k]}${unit === "bytes_per_s" ? "/s" : ""}`;
  }
  if (unit === "qps") return `${roundish(x)}/s`;
  return Number.isInteger(x) && Math.abs(x) < 1e4 ? String(x) : roundish(x);
}
