import { useMemo, useState, type ReactNode } from "react";
import { Button, cx } from "../../components/ui";
import {
  allowedCount, assignModN, assignRing, fixedWindow, hash01, hitRatio, keyNames, loadSpread, movedFraction, ringPoints,
  shardLoad, simulateCache, simulateQueue, simulateReplication, slidingWindow, tokenBucket, zipfStream,
  quorumFresh, quorumGroups, simulateLb, simulateCap, fanoutCost, cityPoints, quadtree, gridCounts, bloomTrial, clockRace,
  type LbPolicy, type CapMode, type FanoutMode,
} from "./logic";

const COLORS = ["#38bdf8", "#f472b6", "#a3e635", "#fbbf24", "#c084fc", "#fb7185", "#34d399", "#f97316"];
const pct = (x: number) => `${Math.round(x * 100)}%`;

export interface SimSpec { type: string; params?: Record<string, number> }

/** The interactive centerpiece of a concept page. */
export function Simulation({ sim }: { sim: SimSpec }) {
  const p = sim.params ?? {};
  switch (sim.type) {
    case "hash-ring": return <HashRingSim p={p} />;
    case "cache": return <CacheSim p={p} />;
    case "replication": return <ReplicationSim p={p} />;
    case "rate-limiter": return <RateLimiterSim p={p} />;
    case "sharding": return <ShardingSim p={p} />;
    case "queue": return <QueueSim p={p} />;
    case "quorum": return <QuorumSim p={p} />;
    case "load-balancer": return <LbSim p={p} />;
    case "cap": return <CapSim />;
    case "fanout": return <FanoutSim p={p} />;
    case "geo": return <GeoSim p={p} />;
    case "bloom": return <BloomSim p={p} />;
    case "clocks": return <ClocksSim p={p} />;
    default: return null;
  }
}

function Frame({ title, controls, children, stats }: { title: string; controls: ReactNode; children: ReactNode; stats: ReactNode }) {
  return (
    <section className="flex flex-col gap-3 rounded-xl border border-line bg-surface p-4" aria-label={`Simulation: ${title}`}>
      <div className="flex flex-wrap items-center gap-2">{controls}</div>
      <div className="overflow-x-auto scrollbar-thin">{children}</div>
      <div aria-live="polite" className="rounded-lg border border-accent/30 bg-accent/5 px-3 py-2 text-sm">{stats}</div>
    </section>
  );
}

function Seg<T extends string | number>({ label, value, options, onChange, show }: { label: string; value: T; options: T[]; onChange: (v: T) => void; show?: (v: T) => string }) {
  return (
    <div className="flex items-center gap-1.5 text-xs text-muted">
      <span>{label}</span>
      <div className="flex overflow-hidden rounded-lg border border-line" role="radiogroup" aria-label={label}>
        {options.map((o) => (
          <button key={String(o)} role="radio" aria-checked={value === o} onClick={() => onChange(o)}
            className={cx("px-2.5 py-1", value === o ? "bg-raised text-ink" : "hover:text-ink")}>{show ? show(o) : String(o)}</button>
        ))}
      </div>
    </div>
  );
}

function Slider({ label, value, min, max, step = 1, onChange, unit = "" }: { label: string; value: number; min: number; max: number; step?: number; onChange: (v: number) => void; unit?: string }) {
  return (
    <label className="flex items-center gap-2 text-xs text-muted">
      <span>{label}</span>
      <input type="range" min={min} max={max} step={step} value={value} onChange={(e) => onChange(Number(e.target.value))} className="w-28 accent-sky-400" aria-label={label} />
      <span className="w-14 font-mono text-ink">{value}{unit}</span>
    </label>
  );
}

// ---------------------------------------------------------------- consistent hashing
function HashRingSim({ p }: { p: Record<string, number> }) {
  const [count, setCount] = useState(p.nodes ?? 4);
  const [vnodes, setVnodes] = useState(p.vnodes ?? 1);
  const [prevCount, setPrevCount] = useState<number | null>(null);
  const names = (n: number) => Array.from({ length: n }, (_, i) => `node-${i}`);
  const nodes = names(count);
  const keys = useMemo(() => keyNames(1000), []);
  const drawn = keys.slice(0, 60);
  const assign = useMemo(() => assignRing(nodes, vnodes, keys), [count, vnodes, keys]); // eslint-disable-line react-hooks/exhaustive-deps
  const before = useMemo(() => (prevCount === null ? null : assignRing(names(prevCount), vnodes, keys)), [prevCount, vnodes, keys]);
  const modMoved = prevCount === null ? null : movedFraction(assignModN(names(prevCount), keys), assignModN(nodes, keys));
  const pts = useMemo(() => ringPoints(nodes, vnodes), [count, vnodes]); // eslint-disable-line react-hooks/exhaustive-deps
  const spread = loadSpread(assign, nodes);
  const R = 110, C = 140;
  const xy = (pos: number, r: number) => [C + r * Math.sin(pos * 2 * Math.PI), C - r * Math.cos(pos * 2 * Math.PI)];
  const change = (n: number) => { setPrevCount(count); setCount(n); };

  return (
    <Frame title="consistent hashing"
      controls={<>
        <Button onClick={() => change(count + 1)} disabled={count >= 8}>Add a node</Button>
        <Button onClick={() => change(count - 1)} disabled={count <= 2}>Remove a node</Button>
        <Seg label="Virtual nodes per server" value={vnodes} options={[1, 10, 100]} onChange={(v) => { setVnodes(v); setPrevCount(null); }} />
      </>}
      stats={<>
        {before ? <>The last change moved <b className="text-ptr">{pct(movedFraction(before, assign))}</b> of the keys on the ring; hash mod N would have moved <b className="text-bad">{pct(modMoved!)}</b>. </>
          : <>Add or remove a node to see how many keys move. </>}
        Busiest node holds {spread.max} keys, the quietest {spread.min} (of 1,000){vnodes === 1 && spread.max > 2 * spread.min ? ": uneven, try more virtual nodes" : ""}.
      </>}>
      <div className="flex flex-wrap items-center gap-6">
        <svg width={2 * C} height={2 * C} role="img" aria-label={`Hash ring with ${count} nodes and ${vnodes} virtual nodes each`}>
          <circle cx={C} cy={C} r={R} fill="none" className="stroke-line-strong" strokeWidth={2} />
          {pts.map((pt, i) => { const [x1, y1] = xy(pt.pos, R - 8); const [x2, y2] = xy(pt.pos, R + 8); return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={COLORS[nodes.indexOf(pt.node) % 8]} strokeWidth={vnodes > 10 ? 1 : 3} />; })}
          {drawn.map((k) => {
            const [x, y] = xy(hash01(k), R + 20);
            const moved = before && before[k] !== assign[k];
            return <circle key={k} cx={x} cy={y} r={moved ? 5 : 3.5} fill={COLORS[nodes.indexOf(assign[k]) % 8]} stroke={moved ? "#fff" : "none"} strokeWidth={1.5}><title>{k} → {assign[k]}</title></circle>;
          })}
          <text x={C} y={C + 4} textAnchor="middle" className="fill-muted text-[11px]">keys go clockwise</text>
          <text x={C} y={C + 18} textAnchor="middle" className="fill-muted text-[11px]">to the next node</text>
        </svg>
        <div className="flex flex-col gap-1">
          {nodes.map((n, i) => (
            <div key={n} className="flex items-center gap-2 font-mono text-xs">
              <span className="w-14" style={{ color: COLORS[i % 8] }}>{n}</span>
              <div className="h-2.5 rounded" style={{ width: spread.per[n] / 3, background: COLORS[i % 8] }} />
              <span className="text-muted">{spread.per[n]}</span>
            </div>
          ))}
        </div>
      </div>
    </Frame>
  );
}

// ---------------------------------------------------------------- caching
function CacheSim({ p }: { p: Record<string, number> }) {
  const [policy, setPolicy] = useState<"lru" | "lfu">("lru");
  const [capacity, setCapacity] = useState(p.capacity ?? 5);
  const [at, setAt] = useState(0);
  const stream = useMemo(() => zipfStream(400, p.items ?? 30, p.skew ?? 1, p.seed ?? 3), [p.items, p.skew, p.seed]);
  const steps = useMemo(() => simulateCache(stream, capacity, policy), [stream, capacity, policy]);
  const cur = at > 0 ? steps[at - 1] : null;
  const ratio = at > 0 ? hitRatio(steps.slice(0, at)) : 0;
  return (
    <Frame title="caching"
      controls={<>
        <Seg label="Eviction" value={policy} options={["lru", "lfu"] as ("lru" | "lfu")[]} onChange={(v) => { setPolicy(v); setAt(0); }} show={(v) => v.toUpperCase()} />
        <Slider label="Cache size" value={capacity} min={1} max={20} onChange={(v) => { setCapacity(v); setAt(0); }} />
        <Button onClick={() => setAt(Math.min(steps.length, at + 1))}>Next request</Button>
        <Button onClick={() => setAt(Math.min(steps.length, at + 50))}>+50</Button>
        <Button variant="ghost" onClick={() => setAt(0)}>Reset</Button>
      </>}
      stats={at === 0 ? <>Requests follow real-world skew: item 0 is the most popular, then 1, and so on. Step through and watch the hit ratio.</>
        : <>Request {at}: item <b>{cur!.key}</b> was a <b className={cur!.hit ? "text-ok" : "text-bad"}>{cur!.hit ? "hit" : "miss"}</b>{cur!.evicted !== undefined && <> (evicted {cur!.evicted})</>}.
          Hit ratio so far <b className="text-ptr">{pct(ratio)}</b>, so the database saw {pct(1 - ratio)} of reads.</>}>
      <div className="flex flex-col gap-2">
        <div className="text-xs text-faint">Cache contents ({policy === "lru" ? "least recently used on the left" : "the least used one is evicted"})</div>
        <div className="flex min-h-10 flex-wrap gap-1.5">
          {(cur?.contents ?? []).map((k) => (
            <span key={k} className={cx("flex h-9 w-9 items-center justify-center rounded-md border font-mono text-sm", k === cur?.key ? (cur.hit ? "border-ok bg-ok/15" : "border-accent bg-accent/15") : "border-line-strong bg-raised")}>{k}</span>
          ))}
          {Array.from({ length: capacity - (cur?.contents.length ?? 0) }, (_, i) => <span key={`e${i}`} className="h-9 w-9 rounded-md border border-dashed border-line" />)}
        </div>
        <div className="text-xs text-faint">Recent requests</div>
        <div className="flex flex-wrap gap-1">
          {steps.slice(Math.max(0, at - 24), at).map((s, i) => <span key={i} className={cx("rounded px-1 font-mono text-[11px]", s.hit ? "bg-ok/15 text-ok" : "bg-bad/15 text-bad")}>{s.key}</span>)}
        </div>
      </div>
    </Frame>
  );
}

// ---------------------------------------------------------------- replication
function ReplicationSim({ p }: { p: Record<string, number> }) {
  const [lag, setLag] = useState(p.lag ?? 400);
  const [t, setT] = useState(1100);
  const writes = [{ t: 0, value: 1 }, { t: 1000, value: 2 }];
  const evs = simulateReplication(writes, [{ t, from: "leader" }, { t, from: "follower" }], lag);
  const [leader, follower] = [evs.find((e) => e.from === "leader")!, evs.find((e) => e.from === "follower")!];
  const W = 520, x = (ms: number) => 70 + (ms / 2500) * (W - 90);
  return (
    <Frame title="replication lag"
      controls={<>
        <Slider label="Follower lag" value={lag} min={0} max={1200} step={50} onChange={setLag} unit="ms" />
        <Slider label="Read at" value={t} min={0} max={2400} step={50} onChange={setT} unit="ms" />
      </>}
      stats={<>At {t} ms the leader returns <b>v{leader.result}</b> and the follower returns <b className={follower.stale ? "text-bad" : "text-ok"}>v{follower.result}</b>
        {follower.stale ? ": stale. A user who just wrote v2 and reads from the follower doesn't see their own write." : ". Both agree."}</>}>
      <svg width={W} height={120} role="img" aria-label="Timeline of writes on the leader and the follower">
        {[["Leader", 30, 0], ["Follower", 80, lag]].map(([name, y, d]) => (
          <g key={name as string}>
            <text x={0} y={(y as number) + 4} className="fill-muted text-[11px]">{name}</text>
            <line x1={70} x2={W - 20} y1={y as number} y2={y as number} className="stroke-line-strong" />
            {writes.map((w) => <g key={w.t}><circle cx={x(w.t + (d as number))} cy={y as number} r={7} className="fill-accent" /><text x={x(w.t + (d as number))} y={(y as number) + 4} textAnchor="middle" className="fill-[#0a0e14] text-[9px] font-bold">v{w.value}</text></g>)}
          </g>
        ))}
        {writes.map((w) => <line key={w.t} x1={x(w.t)} y1={37} x2={x(w.t + lag)} y2={73} strokeDasharray="3 3" className="stroke-accent/60" />)}
        <line x1={x(t)} x2={x(t)} y1={12} y2={100} className="stroke-ptr" strokeWidth={2} />
        <text x={x(t)} y={114} textAnchor="middle" className="fill-ptr text-[10px] font-bold">read</text>
      </svg>
    </Frame>
  );
}

// ---------------------------------------------------------------- rate limiting
const PATTERNS: Record<string, number[]> = {
  steady: Array.from({ length: 12 }, (_, i) => i * 250),
  burst: [...Array(10).fill(100), 1500, 2000, 2500],
  boundary: [...Array(5).fill(950), ...Array(5).fill(1050), 2500],
};
function RateLimiterSim({ p }: { p: Record<string, number> }) {
  const [algo, setAlgo] = useState<"token bucket" | "sliding window" | "fixed window">("token bucket");
  const [pattern, setPattern] = useState<keyof typeof PATTERNS>("burst");
  const [limit, setLimit] = useState(p.capacity ?? 5);
  const [rate, setRate] = useState(p.rate ?? 2);
  const times = PATTERNS[pattern];
  const d = algo === "token bucket" ? tokenBucket(times, limit, rate) : algo === "sliding window" ? slidingWindow(times, limit, 1000) : fixedWindow(times, limit, 1000);
  const W = 540, x = (ms: number) => 20 + (ms / 3000) * (W - 40);
  return (
    <Frame title="rate limiters"
      controls={<>
        <Seg label="Algorithm" value={algo} options={["token bucket", "sliding window", "fixed window"] as typeof algo[]} onChange={setAlgo} />
        <Seg label="Traffic" value={pattern} options={Object.keys(PATTERNS) as (keyof typeof PATTERNS)[]} onChange={setPattern} />
        <Slider label={algo === "token bucket" ? "Bucket size" : "Limit per second"} value={limit} min={1} max={10} onChange={setLimit} />
        {algo === "token bucket" && <Slider label="Refill" value={rate} min={1} max={10} onChange={setRate} unit="/s" />}
      </>}
      stats={<><b className="text-ok">{allowedCount(d)}</b> allowed, <b className="text-bad">{d.length - allowedCount(d)}</b> rejected of {d.length} requests.
        {algo === "fixed window" && pattern === "boundary" && allowedCount(d) > limit + 1 && " Two windows meet at 1,000 ms, so a burst straddling the boundary gets twice the limit through."}
        {algo === "token bucket" && pattern === "burst" && " The bucket lets a burst through up to its size, then allows the refill rate."}</>}>
      <svg width={W} height={90} role="img" aria-label="Requests over three seconds, allowed in green and rejected in red">
        <line x1={20} x2={W - 20} y1={60} y2={60} className="stroke-line-strong" />
        {[0, 1000, 2000, 3000].map((ms) => <g key={ms}><line x1={x(ms)} x2={x(ms)} y1={56} y2={64} className="stroke-line-strong" /><text x={x(ms)} y={78} textAnchor="middle" className="fill-faint text-[10px]">{ms / 1000}s</text></g>)}
        {d.map((r, i) => {
          const same = d.slice(0, i).filter((q) => q.t === r.t).length;
          return <circle key={i} cx={x(r.t) + (same % 2 ? 4 : 0)} cy={48 - same * 7} r={4} className={r.allowed ? "fill-ok" : "fill-bad"}><title>{r.t} ms: {r.allowed ? "allowed" : "rejected"}</title></circle>;
        })}
      </svg>
    </Frame>
  );
}

// ---------------------------------------------------------------- sharding
function ShardingSim({ p }: { p: Record<string, number> }) {
  const [scheme, setScheme] = useState<"hash" | "range">("range");
  const [shards, setShards] = useState(p.shards ?? 4);
  const [load, setLoad] = useState<"uniform" | "newest IDs" | "one celebrity">("newest IDs");
  const n = 1000, maxKey = 10000;
  const keys = useMemo(() => {
    if (load === "uniform") return Array.from({ length: n }, (_, i) => Math.floor(hash01(`u${i}`) * maxKey));
    if (load === "newest IDs") return Array.from({ length: n }, (_, i) => maxKey - n + i);
    return Array.from({ length: n }, (_, i) => (i % 2 ? 4242 : Math.floor(hash01(`c${i}`) * maxKey)));
  }, [load]);
  const per = shardLoad(keys, shards, scheme, maxKey);
  const top = Math.max(...per);
  return (
    <Frame title="sharding"
      controls={<>
        <Seg label="Scheme" value={scheme} options={["range", "hash"] as ("range" | "hash")[]} onChange={setScheme} />
        <Seg label="Workload" value={load} options={["uniform", "newest IDs", "one celebrity"] as typeof load[]} onChange={setLoad} />
        <Slider label="Shards" value={shards} min={2} max={8} onChange={setShards} />
      </>}
      stats={<>The busiest shard takes <b className={top / n > 2 / shards ? "text-bad" : "text-ok"}>{pct(top / n)}</b> of requests; a perfect spread would be {pct(1 / shards)}.
        {load === "newest IDs" && scheme === "range" && " Sequential IDs all fall in the last range: one shard takes every new write."}
        {load === "one celebrity" && " Half the requests are for one key. No scheme can split a single key; cache it or split it into sub-keys."}</>}>
      <div className="flex h-36 items-end gap-2" role="img" aria-label={`Requests per shard: ${per.join(", ")}`}>
        {per.map((v, i) => (
          <div key={i} className="flex w-12 flex-col items-center gap-1">
            <span className="font-mono text-[10px] text-muted">{v}</span>
            <div className={cx("w-full rounded-t", v === top && v / n > 2 / shards ? "bg-bad/70" : "bg-accent/60")} style={{ height: Math.max(2, (v / n) * 110) }} />
            <span className="font-mono text-[10px] text-faint">s{i}</span>
          </div>
        ))}
      </div>
    </Frame>
  );
}

// ---------------------------------------------------------------- queues
function QueueSim({ p }: { p: Record<string, number> }) {
  const [rate, setRate] = useState(p.rate ?? 100);
  const [partitions, setPartitions] = useState(p.partitions ?? 4);
  const [consumers, setConsumers] = useState(p.consumers ?? 2);
  const per = p.per_consumer ?? 40;
  const ticks = simulateQueue(rate, partitions, consumers, per, 30);
  const last = ticks[ticks.length - 1];
  const maxLag = Math.max(10, ...ticks.map((t) => t.lag));
  const W = 360, H = 110;
  const active = Math.min(consumers, partitions);
  return (
    <Frame title="queues and consumer groups"
      controls={<>
        <Slider label="Produced" value={rate} min={20} max={300} step={10} onChange={setRate} unit="/s" />
        <Slider label="Partitions" value={partitions} min={1} max={8} onChange={setPartitions} />
        <Slider label="Consumers" value={consumers} min={1} max={10} onChange={setConsumers} />
      </>}
      stats={<>Each consumer handles {per} messages a second, so {active} active consumer{active === 1 ? "" : "s"} handle {active * per}/s against {rate}/s produced.
        {last.lag > 0 ? <> Lag after 30 s: <b className="text-bad">{last.lag.toLocaleString()}</b> messages and growing.</> : <> The queue keeps up: <b className="text-ok">no lag</b>.</>}
        {last.idle > 0 && <> {last.idle} consumer{last.idle === 1 ? " sits" : "s sit"} idle: a partition goes to one consumer at a time, so more consumers than partitions doesn't help.</>}</>}>
      <div className="flex flex-wrap items-start gap-6">
        <div className="flex flex-col gap-1">
          {Array.from({ length: partitions }, (_, i) => (
            <div key={i} className="flex items-center gap-2 font-mono text-xs">
              <span className="w-8 text-faint">p{i}</span>
              <span className="rounded border border-line-strong bg-raised px-2 py-0.5">→ consumer {i % Math.max(1, active)}</span>
            </div>
          ))}
          {last.idle > 0 && <span className="font-mono text-xs text-warn">{last.idle} idle</span>}
        </div>
        <svg width={W} height={H + 20} role="img" aria-label={`Consumer lag over 30 seconds, ending at ${last.lag}`}>
          <line x1={30} x2={W} y1={H} y2={H} className="stroke-line-strong" />
          <line x1={30} x2={30} y1={0} y2={H} className="stroke-line-strong" />
          <text x={0} y={10} className="fill-faint text-[9px]">{maxLag}</text>
          <text x={W} y={H + 14} textAnchor="end" className="fill-faint text-[9px]">30 s</text>
          <text x={34} y={H + 14} className="fill-faint text-[9px]">lag</text>
          <polyline fill="none" strokeWidth={2} className={last.lag > 0 ? "stroke-bad" : "stroke-ok"}
            points={ticks.map((t) => `${30 + (t.t / 30) * (W - 30)},${H - (t.lag / maxLag) * (H - 6)}`).join(" ")} />
        </svg>
      </div>
    </Frame>
  );
}

// ---------------------------------------------------------------- quorums
function QuorumSim({ p }: { p: Record<string, number> }) {
  const [n, setN] = useState(p.n ?? 3);
  const [w, setW] = useState(p.w ?? 2);
  const [r, setR] = useState(p.r ?? 2);
  const [down, setDown] = useState(0);
  const W = Math.min(w, n), R = Math.min(r, n);
  const groups = quorumGroups(n, W, R);
  const fresh = quorumFresh(n, W, R);
  const alive = n - Math.min(down, n);
  return (
    <Frame title="quorums"
      controls={<>
        <Slider label="N replicas" value={n} min={1} max={5} onChange={setN} />
        <Slider label="W acks" value={W} min={1} max={n} onChange={setW} />
        <Slider label="R replies" value={R} min={1} max={n} onChange={setR} />
        <Slider label="Down" value={down} min={0} max={n} onChange={setDown} />
      </>}
      stats={<>W + R = {W + R} {W + R > n ? ">" : "≤"} N = {n}: <b className={fresh === 1 ? "text-ok" : "text-bad"}>{pct(fresh)}</b> of possible read groups include a replica with the latest write.
        {" "}With {Math.min(down, n)} replica{down === 1 ? "" : "s"} down, writes {alive >= W ? <b className="text-ok">still succeed</b> : <b className="text-bad">fail</b>} and reads {alive >= R ? <b className="text-ok">still succeed</b> : <b className="text-bad">fail</b>}.</>}>
      <div className="flex flex-col gap-3">
        <div className="flex gap-2" role="img" aria-label={`Replicas 1 to ${W} have the new value; the rest still have the old one`}>
          {Array.from({ length: n }, (_, i) => (
            <div key={i} className={cx("flex w-16 flex-col items-center rounded-lg border px-2 py-1 font-mono text-xs",
              i >= n - down ? "border-line opacity-40" : i < W ? "border-ok/60 bg-ok/10" : "border-line-strong bg-raised")}>
              <span className="text-faint">r{i + 1}</span><span>{i < W ? "v2" : "v1"}</span>
            </div>
          ))}
        </div>
        <div className="flex flex-wrap gap-1.5">
          {groups.slice(0, 20).map((g, i) => (
            <span key={i} className={cx("rounded border px-1.5 py-0.5 font-mono text-[11px]", g.fresh ? "border-ok/50 text-ok" : "border-bad/50 text-bad")}>
              {`{${g.group.map((x) => `r${x + 1}`).join(",")}}`} {g.fresh ? "v2" : "v1"}
            </span>
          ))}
        </div>
      </div>
    </Frame>
  );
}

// ---------------------------------------------------------------- load balancing
function LbSim({ p }: { p: Record<string, number> }) {
  const [policy, setPolicy] = useState<LbPolicy>("round robin");
  const [slow, setSlow] = useState(Math.round((p.slow ?? 0.1) * 100));
  const [gap, setGap] = useState(p.gap ?? 10);
  const servers = p.servers ?? 4;
  const res = useMemo(() => (["round robin", "random", "least connections"] as LbPolicy[]).map((pol) => ({ pol, ...simulateLb(pol, servers, 2000, gap, slow / 100, p.seed ?? 7) })), [gap, slow, servers, p.seed]);
  const cur = res.find((x) => x.pol === policy)!;
  const max = Math.max(...res.map((x) => x.p99), 1);
  return (
    <Frame title="load balancing"
      controls={<>
        <Seg label="Algorithm" value={policy} options={["round robin", "random", "least connections"] as LbPolicy[]} onChange={setPolicy} />
        <Slider label="Slow requests" value={slow} min={0} max={30} onChange={setSlow} unit="%" />
        <Slider label="Arrival gap" value={gap} min={8} max={20} onChange={setGap} unit=" ms" />
      </>}
      stats={<>{servers} servers, one request at a time each. Fast requests take 10 ms, slow ones 200 ms. With <b>{policy}</b>, the 99th-percentile wait is <b className={cur.p99 > 300 ? "text-bad" : "text-ok"}>{cur.p99} ms</b> (mean {cur.mean.toFixed(0)} ms).
        {policy !== "least connections" && cur.p99 > res[2].p99 * 1.5 && " Requests keep landing behind slow ones; least connections steers around busy servers."}</>}>
      <div className="flex flex-col gap-1.5" role="img" aria-label={res.map((x) => `${x.pol}: p99 ${x.p99} ms`).join("; ")}>
        {res.map((x) => (
          <div key={x.pol} className="flex items-center gap-2 text-xs">
            <span className={cx("w-32", x.pol === policy ? "text-ink" : "text-muted")}>{x.pol}</span>
            <div className={cx("h-3 rounded", x.pol === policy ? "bg-accent/70" : "bg-line-strong")} style={{ width: Math.max(3, (x.p99 / max) * 260) }} />
            <span className="font-mono text-muted">{x.p99} ms</span>
          </div>
        ))}
      </div>
    </Frame>
  );
}

// ---------------------------------------------------------------- CAP
function CapSim() {
  const [mode, setMode] = useState<CapMode>("CP");
  const [partitioned, setPartitioned] = useState(true);
  const ops = simulateCap(mode, partitioned);
  const read = ops[ops.length - 1];
  return (
    <Frame title="CAP during a partition"
      controls={<>
        <Seg label="Network" value={partitioned ? "partitioned" : "healthy"} options={["healthy", "partitioned"]} onChange={(v) => setPartitioned(v === "partitioned")} />
        <Seg label="Choice" value={mode} options={["CP", "AP"] as CapMode[]} onChange={setMode} />
      </>}
      stats={!partitioned ? <>No partition: B received both writes, so the read is <b className="text-ok">consistent and available</b>. CAP only forces a choice when the network splits.</>
        : mode === "CP" ? <>Consistency first: B can't confirm it has the latest value, so it <b className="text-bad">refuses</b>. Nobody reads stale data, but this side is unavailable.</>
        : <>Availability first: B answers with what it has, <b className="text-bad">a stale {read.result.replace("returns ", "")}</b>. Every request gets a reply, and the replicas reconcile after the partition heals.</>}>
      <div className="flex items-center gap-4 font-mono text-xs" role="img" aria-label={`Replica A and replica B, ${partitioned ? "partitioned" : "connected"}`}>
        <div className="rounded-lg border border-line-strong bg-raised px-3 py-2">A</div>
        <div className={cx("h-0.5 w-24", partitioned ? "border-t-2 border-dashed border-bad" : "bg-ok")} />
        <div className="rounded-lg border border-line-strong bg-raised px-3 py-2">B</div>
        <ol className="ml-4 flex flex-col gap-0.5">
          {ops.map((o, i) => <li key={i} className={o.ok ? (o.stale ? "text-bad" : "text-ink") : "text-bad"}>{o.op} {o.value ?? ""} on {o.node}: {o.result}</li>)}
        </ol>
      </div>
    </Frame>
  );
}

// ---------------------------------------------------------------- fan-out
function FanoutSim({ p }: { p: Record<string, number> }) {
  const [mode, setMode] = useState<FanoutMode>("push");
  const [followers, setFollowers] = useState(3);
  const th = p.threshold ?? 10_000;
  const sizes = [200, 2_000, 50_000, 1_000_000, 50_000_000];
  const f = sizes[followers];
  const following = p.following ?? 300, celebs = p.celebs ?? 3;
  const c = fanoutCost(mode, f, following, celebs, th);
  return (
    <Frame title="feed fan-out"
      controls={<>
        <Seg label="Strategy" value={mode} options={["push", "pull", "hybrid"] as FanoutMode[]} onChange={setMode} />
        <Seg label="Author's followers" value={followers} options={[0, 1, 2, 3, 4]} onChange={setFollowers} show={(i) => sizes[i].toLocaleString()} />
      </>}
      stats={<>One post costs <b className={c.writes > 100_000 ? "text-bad" : "text-ok"}>{c.writes.toLocaleString()}</b> timeline write{c.writes === 1 ? "" : "s"}; one feed load (following {following}, {celebs} of them celebrities) reads <b className={c.reads > 50 ? "text-bad" : "text-ok"}>{c.reads.toLocaleString()}</b> place{c.reads === 1 ? "" : "s"}.
        {mode === "hybrid" && ` Authors over ${th.toLocaleString()} followers aren't pushed; their posts are merged in at read time.`}</>}>
      <div className="flex flex-col gap-1.5 text-xs" role="img" aria-label={`Writes ${c.writes}, reads ${c.reads}`}>
        {[["writes per post", c.writes], ["reads per feed load", c.reads]].map(([l, v]) => (
          <div key={l as string} className="flex items-center gap-2">
            <span className="w-32 text-muted">{l}</span>
            <div className="h-3 rounded bg-accent/60" style={{ width: Math.max(3, (Math.log10(Number(v) + 1) / 8) * 260) }} />
            <span className="font-mono">{Number(v).toLocaleString()}</span>
          </div>
        ))}
        <span className="text-faint">Bars use a log scale.</span>
      </div>
    </Frame>
  );
}

// ---------------------------------------------------------------- geospatial
function GeoSim({ p }: { p: Record<string, number> }) {
  const [index, setIndex] = useState<"grid" | "quadtree">("grid");
  const [cap, setCap] = useState(p.capacity ?? 8);
  const pts = useMemo(() => cityPoints(p.points ?? 400, p.dense ?? 0.5, p.seed ?? 5), [p.points, p.dense, p.seed]);
  const cells = p.cells ?? 8;
  const grid = gridCounts(pts, cells);
  const leaves = quadtree(pts, cap);
  const S = 240;
  const worst = index === "grid" ? Math.max(...grid) : Math.max(...leaves.map((l) => l.count));
  return (
    <Frame title="geospatial indexing"
      controls={<>
        <Seg label="Index" value={index} options={["grid", "quadtree"] as ("grid" | "quadtree")[]} onChange={setIndex} />
        {index === "quadtree" && <Slider label="Max per cell" value={cap} min={2} max={40} onChange={setCap} />}
      </>}
      stats={index === "grid" ? <>A fixed {cells}×{cells} grid (like geohash at one precision): the downtown cell holds <b className="text-bad">{worst}</b> drivers while most cells hold a handful, so a nearby search there scans far too many.</>
        : <>The quadtree splits any cell with more than {cap} points: {leaves.length} leaves, none holding more than <b className="text-ok">{worst}</b>. Dense areas get small cells, empty areas stay coarse.</>}>
      <svg width={S} height={S} role="img" aria-label={`${pts.length} points indexed by a ${index}; busiest cell holds ${worst}`} className="rounded border border-line">
        {index === "grid"
          ? grid.map((c, i) => <rect key={i} x={(i % cells) * (S / cells)} y={Math.floor(i / cells) * (S / cells)} width={S / cells} height={S / cells} className="stroke-line" fill={c === worst ? "rgba(248,113,113,0.25)" : "transparent"} />)
          : leaves.map((l, i) => <rect key={i} x={l.x * S} y={l.y * S} width={l.size * S} height={l.size * S} className="stroke-line" fill="transparent" />)}
        {pts.map((q, i) => <circle key={i} cx={q.x * S} cy={q.y * S} r={1.6} fill="#38bdf8" />)}
      </svg>
    </Frame>
  );
}

// ---------------------------------------------------------------- Bloom filter
function BloomSim({ p }: { p: Record<string, number> }) {
  const [bpi, setBpi] = useState(p.bits_per_item ?? 10);
  const [k, setK] = useState(p.k ?? 7);
  const n = p.items ?? 200;
  const t = useMemo(() => bloomTrial(bpi * n, k, n), [bpi, k, n]);
  const shown = Array.from(t.bits.slice(0, 400));
  return (
    <Frame title="Bloom filter"
      controls={<>
        <Slider label="Bits per item" value={bpi} min={1} max={20} onChange={setBpi} />
        <Slider label="Hash functions" value={k} min={1} max={12} onChange={setK} />
      </>}
      stats={<>{n} items in {(bpi * n).toLocaleString()} bits ({pct(t.fill)} set). Testing 2,000 items that were never added: <b className={t.fpRate > 0.05 ? "text-bad" : "text-ok"}>{(t.fpRate * 100).toFixed(1)}%</b> wrongly say "maybe present" (theory: {(t.expected * 100).toFixed(1)}%). Items that were added always say "present".</>}>
      <div className="grid w-fit gap-px" style={{ gridTemplateColumns: "repeat(40, 6px)" }} role="img" aria-label={`First 400 bits, ${pct(t.fill)} set`}>
        {shown.map((b, i) => <div key={i} className={cx("h-1.5 w-1.5", b ? "bg-accent" : "bg-line")} />)}
      </div>
    </Frame>
  );
}

// ---------------------------------------------------------------- clocks
function ClocksSim({ p }: { p: Record<string, number> }) {
  const [skew, setSkew] = useState(p.skew ?? 200);
  const [gap, setGap] = useState(p.gap ?? 50);
  const c = clockRace(skew, gap);
  return (
    <Frame title="clocks and ordering"
      controls={<>
        <Slider label="Node 2 clock behind by" value={skew} min={0} max={500} step={10} onChange={setSkew} unit=" ms" />
        <Slider label="Real gap A → B" value={gap} min={10} max={500} step={10} onChange={setGap} unit=" ms" />
      </>}
      stats={<>B really happened after A (node 2 had already seen A). Last write wins by wall clock keeps <b className={c.wallWinner === "B" ? "text-ok" : "text-bad"}>{c.wallWinner}</b>{c.wallWinner === "A" && ", silently dropping the newer write, because the skew is larger than the gap"}. Lamport clocks keep <b className="text-ok">{c.lamportWinner}</b>: receiving A pushed node 2's counter past it.</>}>
      <table className="font-mono text-xs">
        <thead><tr className="text-faint"><th className="pr-4 text-left">write</th><th className="pr-4 text-left">node</th><th className="pr-4 text-right">wall clock</th><th className="text-right">Lamport</th></tr></thead>
        <tbody>
          <tr><td className="pr-4">A</td><td className="pr-4">1</td><td className="pr-4 text-right">{c.wallA}</td><td className="text-right">{c.lamportA}</td></tr>
          <tr><td className="pr-4">B</td><td className="pr-4">2</td><td className={cx("pr-4 text-right", c.wallB < c.wallA && "text-bad")}>{c.wallB}</td><td className="text-right">{c.lamportB}</td></tr>
        </tbody>
      </table>
    </Frame>
  );
}
