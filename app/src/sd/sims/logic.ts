// Deterministic models behind the concept simulations (SPEC §12.4). Pure functions, no React: the pages draw them,
// and e2e/sims.spec.ts runs each concept's scripted checks against the same code.

/** A small fast hash (FNV-1a), stable across runs, mapped to [0, 1). */
export function hash01(s: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  // one extra mix so nearby strings spread around the ring
  h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d) >>> 0; h ^= h >>> 12;
  return (h >>> 0) / 2 ** 32;
}

/** Seeded random numbers (mulberry32). */
export function rng(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------------------------------------------------------------- consistent hashing
export interface RingPoint { pos: number; node: string }
export function ringPoints(nodes: string[], vnodes: number): RingPoint[] {
  return nodes.flatMap((n) => Array.from({ length: vnodes }, (_, v) => ({ pos: hash01(`${n}#${v}`), node: n })))
    .sort((a, b) => a.pos - b.pos);
}
export function ringOwner(points: RingPoint[], pos: number): string {
  for (const p of points) if (p.pos >= pos) return p.node;
  return points[0].node; // wrap around
}
export const keyNames = (n: number) => Array.from({ length: n }, (_, i) => `key-${i}`);
export function assignRing(nodes: string[], vnodes: number, keys: string[]): Record<string, string> {
  const pts = ringPoints(nodes, vnodes);
  return Object.fromEntries(keys.map((k) => [k, ringOwner(pts, hash01(k))]));
}
export function assignModN(nodes: string[], keys: string[]): Record<string, string> {
  return Object.fromEntries(keys.map((k) => [k, nodes[Math.floor(hash01(k) * 2 ** 32) % nodes.length]]));
}
export const movedFraction = (a: Record<string, string>, b: Record<string, string>) => {
  const ks = Object.keys(a);
  return ks.filter((k) => a[k] !== b[k]).length / ks.length;
};
export function loadSpread(assign: Record<string, string>, nodes: string[]): { min: number; max: number; per: Record<string, number> } {
  const per = Object.fromEntries(nodes.map((n) => [n, 0]));
  for (const n of Object.values(assign)) per[n]++;
  const v = Object.values(per);
  return { min: Math.min(...v), max: Math.max(...v), per };
}

// ---------------------------------------------------------------- caching
/** Requests skewed like real traffic: item i is requested with weight 1 / (i + 1)^s. */
export function zipfStream(n: number, items: number, s: number, seed: number): number[] {
  const w = Array.from({ length: items }, (_, i) => 1 / (i + 1) ** s);
  const total = w.reduce((a, b) => a + b, 0);
  const cdf: number[] = [];
  w.reduce((acc, x, i) => (cdf[i] = acc + x / total), 0);
  const r = rng(seed);
  return Array.from({ length: n }, () => { const u = r(); const i = cdf.findIndex((c) => c >= u); return i < 0 ? items - 1 : i; });
}
export interface CacheStep { key: number; hit: boolean; evicted?: number; contents: number[] }
export function simulateCache(stream: number[], capacity: number, policy: "lru" | "lfu"): CacheStep[] {
  const order: number[] = []; // LRU: least recent first
  const freq = new Map<number, number>();
  const out: CacheStep[] = [];
  for (const key of stream) {
    const hit = order.includes(key);
    let evicted: number | undefined;
    if (hit) order.splice(order.indexOf(key), 1);
    else if (order.length >= capacity) {
      if (policy === "lru") evicted = order.shift();
      else {
        let worst = 0;
        order.forEach((k, i) => { if ((freq.get(k) ?? 0) < (freq.get(order[worst]) ?? 0)) worst = i; });
        evicted = order.splice(worst, 1)[0];
      }
      if (policy === "lfu" && evicted !== undefined) freq.delete(evicted);
    }
    order.push(key);
    freq.set(key, (freq.get(key) ?? 0) + 1);
    out.push({ key, hit, evicted, contents: [...order] });
  }
  return out;
}
export const hitRatio = (steps: CacheStep[]) => steps.filter((s) => s.hit).length / Math.max(1, steps.length);

// ---------------------------------------------------------------- replication lag
export interface ReplEvent { t: number; op: "write" | "read"; value?: number; from?: "leader" | "follower"; result?: number; stale?: boolean }
/** One leader and a follower that applies each write `lag` ms later. Reads at the given times return what that node has. */
export function simulateReplication(writes: { t: number; value: number }[], reads: { t: number; from: "leader" | "follower" }[], lag: number): ReplEvent[] {
  const at = (t: number, delay: number) => {
    let v = 0;
    for (const w of writes) if (w.t + delay <= t) v = w.value;
    return v;
  };
  const evs: ReplEvent[] = [
    ...writes.map((w) => ({ t: w.t, op: "write" as const, value: w.value })),
    ...reads.map((r) => {
      const result = at(r.t, r.from === "leader" ? 0 : lag);
      return { t: r.t, op: "read" as const, from: r.from, result, stale: result !== at(r.t, 0) };
    }),
  ];
  return evs.sort((a, b) => a.t - b.t || (a.op === "write" ? -1 : 1));
}

// ---------------------------------------------------------------- rate limiting
export interface Decision { t: number; allowed: boolean; level: number }
/** Token bucket: holds up to `capacity` tokens, refills `rate` per second; each request takes one. */
export function tokenBucket(times: number[], capacity: number, rate: number): Decision[] {
  let tokens = capacity, last = 0;
  return times.map((t) => {
    tokens = Math.min(capacity, tokens + ((t - last) / 1000) * rate);
    last = t;
    const allowed = tokens >= 1;
    if (allowed) tokens -= 1;
    return { t, allowed, level: tokens };
  });
}
/** Sliding window log: allow if fewer than `limit` allowed requests in the last `windowMs`. */
export function slidingWindow(times: number[], limit: number, windowMs: number): Decision[] {
  const log: number[] = [];
  return times.map((t) => {
    while (log.length && log[0] <= t - windowMs) log.shift();
    const allowed = log.length < limit;
    if (allowed) log.push(t);
    return { t, allowed, level: log.length };
  });
}
/** Fixed window counter: resets every `windowMs`; bursts at a boundary can pass twice the limit. */
export function fixedWindow(times: number[], limit: number, windowMs: number): Decision[] {
  let win = -1, count = 0;
  return times.map((t) => {
    const w = Math.floor(t / windowMs);
    if (w !== win) { win = w; count = 0; }
    const allowed = count < limit;
    if (allowed) count++;
    return { t, allowed, level: count };
  });
}
export const allowedCount = (d: Decision[]) => d.filter((x) => x.allowed).length;

// ---------------------------------------------------------------- sharding
export function shardLoad(keys: number[], shards: number, scheme: "hash" | "range", maxKey: number): number[] {
  const load = Array(shards).fill(0);
  for (const k of keys) {
    const s = scheme === "hash" ? Math.floor(hash01(String(k)) * shards) : Math.min(shards - 1, Math.floor((k / maxKey) * shards));
    load[s]++;
  }
  return load;
}
/** The busiest shard's share of all requests. */
export const hottestShare = (load: number[]) => Math.max(...load) / Math.max(1, load.reduce((a, b) => a + b, 0));

// ---------------------------------------------------------------- queues
export interface QueueTick { t: number; produced: number; consumed: number; lag: number; idle: number }
/** Producers add `rate` messages a second spread over `partitions`; each consumer owns whole partitions and
 * processes `perConsumer` a second. Consumers beyond the partition count sit idle. */
export function simulateQueue(rate: number, partitions: number, consumers: number, perConsumer: number, seconds: number): QueueTick[] {
  const active = Math.min(consumers, partitions);
  const lag = Array(partitions).fill(0);
  const owned = Array(partitions).fill(0).map((_, p) => p % Math.max(1, active));
  const out: QueueTick[] = [];
  let produced = 0, consumed = 0;
  for (let t = 1; t <= seconds; t++) {
    for (let p = 0; p < partitions; p++) lag[p] += rate / partitions;
    produced += rate;
    for (let c = 0; c < active; c++) {
      let budget = perConsumer;
      const mine = owned.map((o, p) => (o === c ? p : -1)).filter((p) => p >= 0);
      for (const p of mine) { const take = Math.min(lag[p], budget / mine.length); lag[p] -= take; consumed += take; }
      budget = 0;
    }
    out.push({ t, produced, consumed: Math.round(consumed), lag: Math.round(lag.reduce((a, b) => a + b, 0)), idle: consumers - active });
  }
  return out;
}

// ---------------------------------------------------------------- scripted checks (CI)
export type Metrics = Record<string, number>;
/** Runs a named scenario of a simulation and returns its metrics, for `checks` in concept YAML. */
export function scenario(type: string, p: Record<string, number>, run: string): Metrics {
  switch (type) {
    case "hash-ring": {
      const keys = keyNames(p.keys ?? 1000);
      const nodes = Array.from({ length: p.nodes ?? 4 }, (_, i) => `node-${i}`);
      const more = [...nodes, `node-${nodes.length}`];
      const fewer = nodes.slice(1);
      const ring = assignRing(nodes, p.vnodes ?? 100, keys);
      if (run === "add_node") return { moved_fraction: movedFraction(ring, assignRing(more, p.vnodes ?? 100, keys)), mod_n_moved: movedFraction(assignModN(nodes, keys), assignModN(more, keys)) };
      if (run === "remove_node") return { moved_fraction: movedFraction(ring, assignRing(fewer, p.vnodes ?? 100, keys)) };
      if (run === "spread") { const s = loadSpread(ring, nodes); return { max_over_min: s.max / Math.max(1, s.min) }; }
      break;
    }
    case "cache": {
      const stream = zipfStream(p.requests ?? 2000, p.items ?? 200, p.skew ?? 1, p.seed ?? 1);
      const policy = run.endsWith("lfu") ? "lfu" : "lru";
      return { hit_ratio: hitRatio(simulateCache(stream, p.capacity ?? 20, policy)), hit_ratio_double: hitRatio(simulateCache(stream, (p.capacity ?? 20) * 2, policy)) };
    }
    case "replication": {
      const lag = p.lag ?? 300;
      const evs = simulateReplication([{ t: 0, value: 1 }, { t: 1000, value: 2 }], [{ t: 1000 + (run === "read_after_lag" ? lag + 50 : 50), from: "follower" }, { t: 1050, from: "leader" }], lag);
      const reads = evs.filter((e) => e.op === "read");
      return { follower_stale: reads.find((r) => r.from === "follower")!.stale ? 1 : 0, leader_stale: reads.find((r) => r.from === "leader")!.stale ? 1 : 0 };
    }
    case "rate-limiter": {
      const burst = Array.from({ length: p.burst ?? 10 }, () => 0);
      if (run === "burst") return { token_bucket: allowedCount(tokenBucket(burst, p.capacity ?? 5, p.rate ?? 1)), sliding: allowedCount(slidingWindow(burst, p.capacity ?? 5, 1000)) };
      if (run === "boundary") {
        const limit = p.capacity ?? 5;
        const times = [...Array(limit).fill(999), ...Array(limit).fill(1001)];
        return { fixed: allowedCount(fixedWindow(times, limit, 1000)), sliding: allowedCount(slidingWindow(times, limit, 1000)) };
      }
      break;
    }
    case "sharding": {
      const shards = p.shards ?? 4, n = p.keys ?? 1000;
      const recent = Array.from({ length: n }, (_, i) => n * 9 + i); // the newest IDs: the last tenth of the key space
      return { range_hottest: hottestShare(shardLoad(recent, shards, "range", n * 10)), hash_hottest: hottestShare(shardLoad(recent, shards, "hash", n * 10)) };
    }
    case "queue": {
      const ticks = simulateQueue(p.rate ?? 100, p.partitions ?? 4, run === "too_few" ? 1 : run === "too_many" ? (p.partitions ?? 4) + 2 : p.partitions ?? 4, p.per_consumer ?? 40, p.seconds ?? 30);
      const last = ticks[ticks.length - 1];
      return { final_lag: last.lag, idle: last.idle };
    }
  }
  throw new Error(`No scenario ${type}/${run}`);
}
