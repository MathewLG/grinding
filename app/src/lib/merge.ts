// Pure merge rules for cross-device sync, shared by the app and the Worker (worker/index.ts).
// Progress and saved code: per problem, the record with the newest updatedAt wins.
// Attempts (runs, submits and reviews): a log; both sides are combined, keyed by problem, time and mode (local ids
// differ between devices). Questions (the inbox): per question, the newest updatedAt wins; deleting is a flag.

export interface Stamped { id: string; updatedAt: number; [k: string]: unknown }
export interface AttemptRow { problemId: string; at: number; mode: string; [k: string]: unknown }
export interface SyncDoc { progress: Stamped[]; code: Stamped[]; attempts: AttemptRow[]; questions: Stamped[] }

export const emptyDoc = (): SyncDoc => ({ progress: [], code: [], attempts: [], questions: [] });
export const attemptKey = (a: { problemId: string; at: number; mode: string }) => `${a.problemId}|${a.at}|${a.mode}`;

const isObj = (x: unknown): x is Record<string, unknown> => typeof x === "object" && x !== null && !Array.isArray(x);
const isStamped = (x: unknown): x is Stamped => isObj(x) && typeof x.id === "string" && typeof x.updatedAt === "number";
const isAttempt = (x: unknown): x is AttemptRow =>
  isObj(x) && typeof x.problemId === "string" && typeof x.at === "number" && typeof x.mode === "string";

/** Keep only well-formed records; drop local-only fields (the attempts' auto-increment id). */
export function cleanDoc(raw: unknown): SyncDoc {
  const d = isObj(raw) ? raw : {};
  const arr = (k: string) => (Array.isArray(d[k]) ? (d[k] as unknown[]) : []);
  return {
    progress: arr("progress").filter(isStamped),
    code: arr("code").filter(isStamped),
    attempts: arr("attempts").filter(isAttempt).map(({ id: _id, ...rest }) => rest as AttemptRow),
    questions: arr("questions").filter(isStamped),
  };
}

function newest(a: Stamped[], b: Stamped[]): Stamped[] {
  const out = new Map<string, Stamped>();
  for (const r of [...a, ...b]) {
    const cur = out.get(r.id);
    if (!cur || r.updatedAt > cur.updatedAt) out.set(r.id, r);
  }
  return [...out.values()].sort((x, y) => x.id.localeCompare(y.id));
}

export function mergeDocs(a: SyncDoc, b: SyncDoc): SyncDoc {
  const attempts = new Map<string, AttemptRow>();
  for (const r of [...a.attempts, ...b.attempts]) if (!attempts.has(attemptKey(r))) attempts.set(attemptKey(r), r);
  return {
    progress: newest(a.progress, b.progress),
    code: newest(a.code, b.code),
    attempts: [...attempts.values()].sort((x, y) => x.at - y.at),
    questions: newest(a.questions ?? [], b.questions ?? []),
  };
}
