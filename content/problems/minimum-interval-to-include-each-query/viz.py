import heapq


def visualize(v, intervals, queries):
    I, Q, H = "intervals by left end", "queries (sorted)", "heap (size, right end)"
    srt = sorted(intervals)
    qs = sorted(set(queries))
    v.array(I, [f"[{a}, {b}]" for a, b in srt])
    v.array(Q, qs)
    heap = []
    v.heap(H, heap, show=lambda e: f"{e[0]} (to {e[1]})")
    v.step(at="for q in sorted(set(queries)):  # answer queries from left to right", say="Sort intervals by left end "
           "and answer queries from smallest to largest. A min-heap keyed by size holds the intervals that have started.")
    best = {}
    i = 0
    for k, q in enumerate(qs):
        added = []
        while i < len(srt) and srt[i][0] <= q:
            l, r = srt[i]
            heapq.heappush(heap, (r - l + 1, r))
            added.append(i)
            i += 1
        if added:
            v.step(at="heapq.heappush(heap, (r - l + 1, r))", say=f"Query {q}: " + ", ".join(
                   f"[{srt[j][0]}, {srt[j][1]}]" for j in added) + (" starts" if len(added) == 1 else " start") + f" at or before {q}, so push "
                   + ("it" if len(added) == 1 else "them") + " with " + ("its" if len(added) == 1 else "their")
                   + " size.", pointers={Q: {"q": k}}, marks={I: {j: "push" for j in added}})
        dropped = []
        while heap and heap[0][1] < q:
            dropped.append(heapq.heappop(heap))
        if dropped:
            v.step(at="heapq.heappop(heap)", say=f"Query {q}: the top " + ("interval ends" if len(dropped) == 1 else
                   f"{len(dropped)} intervals in a row end") + f" before {q} (" + ", ".join(f"size {s} to {r}" for s, r in dropped)
                   + f"). Queries only grow, so " + ("it can" if len(dropped) == 1 else "they can")
                   + " never be used again: pop.", pointers={Q: {"q": k}})
        best[q] = heap[0][0] if heap else -1
        v.step(at="best[q] = heap[0][0] if heap else -1", say=(f"The top has size {heap[0][0]} and reaches {heap[0][1]} "
               f"≥ {q}: it contains {q} and nothing smaller does. Answer {best[q]}." if heap else
               f"No interval contains {q}: answer -1."), pointers={Q: {"q": k}},
               marks={Q: {k: "match" if heap else "miss"}, H: {0: "match"} if heap else {}}, vars={"answer": best[q]})
    out = [best[q] for q in queries]
    v.step(at="return [best[q] for q in queries]  # back to the original order", say=f"Put the answers back in the "
           f"queries' original order: {out}.", vars={"result": out})
    return out
