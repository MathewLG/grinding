// Cheat sheet and solutions export (SPEC §16): your takeaways and your own code, out of the app.
import { t } from "./i18n";
import { patterns, problems } from "../content";
import type { ProblemProgress, SavedCode } from "./db";

const solved = (p?: ProblemProgress) => !!p && (p.status === "solved" || p.status === "mastered" || p.status === "learned");

/** Markdown cheat sheet: per pattern, the idea, signals, template and pitfalls, then the key points of every problem
 * you've solved or learned in it. `all` includes unsolved problems too. */
export function cheatSheet(progress: Record<string, ProblemProgress>, all = false): string {
  const out: string[] = ["# " + t("Grinding cheat sheet"), "", `_${t("Generated {d}.", { d: new Date().toISOString().slice(0, 10) })}_`, ""];
  for (const pat of patterns) {
    const ids = [...pat.problems, ...(pat.extended ?? [])].map((s) => s.id).filter((id) => id in problems && (all || solved(progress[id])));
    if (!ids.length && !all) continue;
    out.push(`## ${pat.title}`, "");
    if (pat.idea) out.push(pat.idea.trim(), "");
    if (pat.signals?.length) out.push(`**${t("Reach for it when:")}**`, ...pat.signals.map((s) => `- ${s}`), "");
    if (pat.template) out.push("```python", pat.template.trimEnd(), "```", "");
    if (pat.complexity) out.push(`**${t("Complexity:")}** ${pat.complexity.trim()}`, "");
    if (pat.pitfalls?.length) out.push(`**${t("Pitfalls:")}**`, ...pat.pitfalls.map((s) => `- ${s}`), "");
    for (const id of ids) {
      const p = problems[id];
      const c = p.complexity?.solution;
      out.push(`### ${p.title}${c ? ` · ${t("{a} time, {b} space", { a: c.time, b: c.space })}` : ""}`, "", `_${t("Spot it:")}_ ${p.recognition.trim()}`, "", ...p.key_points.map((k) => `- ${k.trim()}`), "");
    }
  }
  return out.join("\n");
}

/** Files for a Git repo of your solutions: one .py per problem with saved code, grouped by pattern, plus a README index. */
export function solutionFiles(code: SavedCode[], progress: Record<string, ProblemProgress>): { path: string; text: string }[] {
  const files: { path: string; text: string }[] = [];
  const rows: string[] = [];
  for (const pat of patterns) {
    for (const s of [...pat.problems, ...(pat.extended ?? [])]) {
      const p = problems[s.id];
      const c = code.find((x) => x.id === s.id);
      if (!p || !c || c.code.trim() === p.starter.trim()) continue;
      const status = progress[s.id]?.status ?? "attempted";
      const path = `${pat.id}/${s.id}.py`;
      files.push({ path, text: `# ${p.title} (${p.difficulty})\n# ${p.leetcode_url}\n# Status: ${status}\n\n${c.code.trimEnd()}\n` });
      rows.push(`| [${p.title}](${path}) | ${pat.title} | ${p.difficulty} | ${status} |`);
    }
  }
  files.unshift({ path: "README.md", text: ["# My solutions", "", "Exported from Grinding.", "", "| Problem | Pattern | Difficulty | Status |", "|---|---|---|---|", ...rows, ""].join("\n") });
  return files;
}

// ---- a minimal ZIP writer (stored, no compression): enough for a folder of text files ----
const CRC = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
  return t;
})();
export function crc32(b: Uint8Array): number {
  let c = 0xffffffff;
  for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

export function zip(files: { path: string; text: string }[]): Uint8Array {
  const enc = new TextEncoder();
  const parts: Uint8Array[] = [];
  const central: Uint8Array[] = [];
  let offset = 0;
  for (const f of files) {
    const name = enc.encode(f.path);
    const data = enc.encode(f.text);
    const crc = crc32(data);
    const local = new DataView(new ArrayBuffer(30));
    local.setUint32(0, 0x04034b50, true); local.setUint16(4, 20, true); local.setUint16(6, 0x0800, true); // UTF-8 names
    local.setUint32(14, crc, true); local.setUint32(18, data.length, true); local.setUint32(22, data.length, true);
    local.setUint16(26, name.length, true);
    parts.push(new Uint8Array(local.buffer), name, data);
    const cen = new DataView(new ArrayBuffer(46));
    cen.setUint32(0, 0x02014b50, true); cen.setUint16(4, 20, true); cen.setUint16(6, 20, true); cen.setUint16(8, 0x0800, true);
    cen.setUint32(16, crc, true); cen.setUint32(20, data.length, true); cen.setUint32(24, data.length, true);
    cen.setUint16(28, name.length, true); cen.setUint32(42, offset, true);
    central.push(new Uint8Array(cen.buffer), name);
    offset += 30 + name.length + data.length;
  }
  const cenSize = central.reduce((a, b) => a + b.length, 0);
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true);
  end.setUint32(12, cenSize, true); end.setUint32(16, offset, true);
  const all = [...parts, ...central, new Uint8Array(end.buffer)];
  const out = new Uint8Array(all.reduce((a, b) => a + b.length, 0));
  let o = 0;
  for (const a of all) { out.set(a, o); o += a.length; }
  return out;
}

export function download(name: string, data: BlobPart, type: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([data], { type }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
