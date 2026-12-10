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

// ---------------------------------------------------------------- quorums
const choose = (n: number, k: number): number => { if (k < 0 || k > n) return 0; let c = 1; for (let i = 0; i < k; i++) c = (c * (n - i)) / (i + 1); return c; };
/** A write reached W of N replicas; a read asks R replicas chosen at random. Chance the read includes one that has the write. */
export const quorumFresh = (n: number, w: number, r: number) => 1 - choose(n - w, r) / choose(n, r);
/** Every R-replica read group, and whether it overlaps the W replicas that acknowledged the write (replicas 0..W-1). */
export function quorumGroups(n: number, w: number, r: number): { group: number[]; fresh: boolean }[] {
  const out: { group: number[]; fresh: boolean }[] = [];
  const rec = (start: number, acc: number[]) => {
    if (acc.length === r) { out.push({ group: [...acc], fresh: acc.some((x) => x < w) }); return; }
    for (let i = start; i < n; i++) rec(i + 1, [...acc, i]);
  };
  rec(0, []);
  return out;
}

// ---------------------------------------------------------------- load balancing
export type LbPolicy = "round robin" | "random" | "least connections";
/** Requests arrive every `gapMs`; a share of them are slow. Each server works one request at a time, FIFO.
 * Returns each request's wait before service starts, and each server's busy time. */
export function simulateLb(policy: LbPolicy, servers: number, requests: number, gapMs: number, slowShare: number, seed: number) {
  const r = rng(seed), pick = rng(seed + 1);
  const freeAt = Array(servers).fill(0);
  const queues: number[][] = Array.from({ length: servers }, () => []); // finish times of accepted requests
  const waits: number[] = [];
  for (let i = 0; i < requests; i++) {
    const t = i * gapMs;
    const dur = r() < slowShare ? 200 : 10;
    for (const q of queues) while (q.length && q[0] <= t) q.shift();
    let s: number;
    if (policy === "round robin") s = i % servers;
    else if (policy === "random") s = Math.floor(pick() * servers);
    else { s = 0; for (let k = 1; k < servers; k++) if (queues[k].length < queues[s].length) s = k; }
    const start = Math.max(t, freeAt[s]);
    freeAt[s] = start + dur;
    queues[s].push(freeAt[s]);
    waits.push(start - t);
  }
  const sorted = [...waits].sort((a, b) => a - b);
  return { waits, p99: sorted[Math.floor(sorted.length * 0.99)] ?? 0, mean: waits.reduce((a, b) => a + b, 0) / Math.max(1, waits.length) };
}

// ---------------------------------------------------------------- CAP
export type CapMode = "CP" | "AP";
export interface CapOp { node: "A" | "B"; op: "write" | "read"; value?: number; result: string; ok: boolean; stale: boolean }
/** Two replicas A and B. A client writes 1 then 2 to A, then reads from B. During a partition, CP refuses
 * operations on the side without the majority witness (B); AP answers with what B has. */
export function simulateCap(mode: CapMode, partitioned: boolean): CapOp[] {
  let a = 0, b = 0;
  const ops: CapOp[] = [];
  const write = (v: number) => { a = v; if (!partitioned) b = v; ops.push({ node: "A", op: "write", value: v, result: "ok", ok: true, stale: false }); };
  write(1); write(2);
  if (partitioned && mode === "CP") ops.push({ node: "B", op: "read", result: "error: can't reach A, refusing", ok: false, stale: false });
  else ops.push({ node: "B", op: "read", result: `returns ${b}`, ok: true, stale: b !== a });
  return ops;
}

// ---------------------------------------------------------------- feed fan-out
export type FanoutMode = "push" | "pull" | "hybrid";
/** Writes when an author with `followers` posts, and reads when a user following `following` accounts (of which
 * `celebs` are above the threshold) loads the feed. */
export function fanoutCost(mode: FanoutMode, followers: number, following: number, celebs: number, threshold: number) {
  if (mode === "push") return { writes: followers, reads: 1 };
  if (mode === "pull") return { writes: 1, reads: following };
  return { writes: followers >= threshold ? 1 : followers, reads: 1 + celebs };
}

// ---------------------------------------------------------------- geospatial
export interface Pt { x: number; y: number }
/** Seeded points in the unit square: a uniform background plus a dense "downtown" cluster. */
export function cityPoints(n: number, dense: number, seed: number): Pt[] {
  const r = rng(seed);
  return Array.from({ length: n }, (_, i) => i < n * dense ? { x: 0.62 + (r() - 0.5) * 0.12, y: 0.38 + (r() - 0.5) * 0.12 } : { x: r(), y: r() });
}
export interface QuadCell { x: number; y: number; size: number; count: number }
/** Leaves of a quadtree that splits any cell holding more than `capacity` points (down to a minimum size). */
export function quadtree(points: Pt[], capacity: number): QuadCell[] {
  const out: QuadCell[] = [];
  const rec = (x: number, y: number, size: number, pts: Pt[]) => {
    if (pts.length <= capacity || size < 1 / 64) { out.push({ x, y, size, count: pts.length }); return; }
    const h = size / 2;
    for (const [dx, dy] of [[0, 0], [h, 0], [0, h], [h, h]])
      rec(x + dx, y + dy, h, pts.filter((p) => p.x >= x + dx && p.x < x + dx + h && p.y >= y + dy && p.y < y + dy + h));
  };
  rec(0, 0, 1, points);
  return out;
}
/** Points per cell of a fixed grid (like geohash cells of one precision). */
export function gridCounts(points: Pt[], cells: number): number[] {
  const c = Array(cells * cells).fill(0);
  for (const p of points) c[Math.min(cells - 1, Math.floor(p.y * cells)) * cells + Math.min(cells - 1, Math.floor(p.x * cells))]++;
  return c;
}

// ---------------------------------------------------------------- Bloom filter
export function bloomPositions(item: string, m: number, k: number): number[] {
  const h1 = Math.floor(hash01(item) * 2 ** 32), h2 = Math.floor(hash01(`${item}~`) * 2 ** 32) | 1;
  return Array.from({ length: k }, (_, i) => (((h1 + i * h2) % m) + m) % m);
}
/** Insert `n` items into an m-bit filter with k hashes, then test `probes` items that were never added. */
export function bloomTrial(m: number, k: number, n: number, probes = 2000) {
  const bits = new Uint8Array(m);
  for (let i = 0; i < n; i++) for (const b of bloomPositions(`in-${i}`, m, k)) bits[b] = 1;
  let fp = 0;
  for (let i = 0; i < probes; i++) if (bloomPositions(`out-${i}`, m, k).every((b) => bits[b])) fp++;
  const set = bits.reduce((a, b) => a + b, 0);
  return { bits, fpRate: fp / probes, expected: (1 - Math.exp((-k * n) / m)) ** k, fill: set / m };
}

// ---------------------------------------------------------------- clocks
/** Node 1 writes "A"; `gapMs` later node 2, having seen A, writes "B". Node 2's clock runs `skewMs` behind.
 * Last-write-wins by wall clock keeps whichever timestamp is larger; Lamport clocks order B after A. */
export function clockRace(skewMs: number, gapMs: number) {
  const tA = 10_000, tB = 10_000 + gapMs - skewMs; // wall timestamps as each node reads its own clock
  const lA = 1, lB = Math.max(0, lA) + 1; // node 2 received A (Lamport 1), so its next event is 2
  return { wallA: tA, wallB: tB, wallWinner: tB > tA ? "B" : "A", lamportA: lA, lamportB: lB, lamportWinner: lB > lA ? "B" : "A" };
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
    case "quorum": {
      const n = p.n ?? 3;
      if (run === "overlap") return { fresh: quorumFresh(n, p.w ?? 2, p.r ?? 2) };
      if (run === "one_one") return { fresh: quorumFresh(n, 1, 1) };
      break;
    }
    case "load-balancer": {
      const args = [p.servers ?? 4, p.requests ?? 2000, p.gap ?? 10, p.slow ?? 0.1, p.seed ?? 7] as const;
      return { rr_p99: simulateLb("round robin", ...args).p99, least_p99: simulateLb("least connections", ...args).p99, random_p99: simulateLb("random", ...args).p99 };
    }
    case "cap": {
      const ops = simulateCap(run === "partition_cp" ? "CP" : "AP", run !== "healthy");
      const read = ops[ops.length - 1];
      return { errors: read.ok ? 0 : 1, stale: read.stale ? 1 : 0 };
    }
    case "fanout": {
      const big = p.celebrity ?? 5_000_000, th = p.threshold ?? 10_000;
      return { push_writes: fanoutCost("push", big, 0, 0, th).writes, hybrid_writes: fanoutCost("hybrid", big, 0, 0, th).writes, pull_reads: fanoutCost("pull", 0, p.following ?? 300, 0, th).reads, hybrid_reads: fanoutCost("hybrid", 0, p.following ?? 300, p.celebs ?? 3, th).reads };
    }
    case "geo": {
      const pts = cityPoints(p.points ?? 400, p.dense ?? 0.5, p.seed ?? 5);
      const cap = p.capacity ?? 8;
      return { grid_max: Math.max(...gridCounts(pts, p.cells ?? 8)), quad_max: Math.max(...quadtree(pts, cap).map((c) => c.count)) };
    }
    case "bloom": {
      const n = p.items ?? 200, k = p.k ?? 7;
      const m = (run === "small" ? 2 : p.bits_per_item ?? 10) * n;
      const t = bloomTrial(m, k, n);
      return { fp_rate: t.fpRate, expected: t.expected };
    }
    case "clocks": {
      const c = clockRace(p.skew ?? 200, p.gap ?? 50);
      return { wall_correct: c.wallWinner === "B" ? 1 : 0, lamport_correct: c.lamportWinner === "B" ? 1 : 0 };
    }
  }
  throw new Error(`No scenario ${type}/${run}`);
}
