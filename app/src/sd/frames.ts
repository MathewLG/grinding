import type { Case, Failure, Flow } from "./types";
import type { DiagramState } from "./Diagram";

export interface SdFrame { state: DiagramState; say: string; title?: string; banner?: string; latency?: number }

/** The set of components after every stage. */
export function finalSet(c: Case): Set<string> {
  const s = new Set<string>();
  for (const st of c.stages) { st.add?.forEach((x) => s.add(x)); st.remove?.forEach((x) => s.delete(x)); }
  return s;
}

/** Staged evolution: each stage adds components, with the problem that forced the change. */
export function stageFrames(c: Case): SdFrame[] {
  const visible = new Set<string>();
  return c.stages.map((st, i) => {
    st.add?.forEach((x) => visible.add(x));
    st.remove?.forEach((x) => visible.delete(x));
    return { state: { visible: new Set(visible), added: i > 0 ? new Set(st.add ?? []) : undefined }, say: st.say,
      title: `v${i + 1}: ${st.title}`, banner: st.trigger };
  });
}

/** A request travelling hop by hop. Async hops don't add to the latency the caller waits for. */
export function flowFrames(c: Case, f: Flow): SdFrame[] {
  const visible = finalSet(c);
  let total = 0;
  return f.steps.map((st, i) => {
    if (!st.async) total += st.ms ?? 0;
    return { state: { visible, active: { from: st.from, to: st.to, async: st.async, step: i } }, say: st.say,
      title: f.title, latency: total };
  });
}

/** Failure injection: the healthy design, then the same design with components down. */
export function failureFrames(c: Case, f: Failure): SdFrame[] {
  const visible = finalSet(c);
  return [
    { state: { visible }, say: "Everything is up. Press Next to take the component down.", title: f.title },
    { state: { visible, killed: new Set(f.kill) }, say: f.say, title: f.title },
  ];
}
