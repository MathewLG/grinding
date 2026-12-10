def visualize(v, intervals):
    I, M = "sorted intervals", "merged"
    srt = sorted(intervals)
    v.intervals(I, srt)
    merged = [list(srt[0])]
    shown = merged
    v.intervals(M, merged)
    v.step(at="intervals = sorted(intervals)", say="Sort by start. Now an interval can only overlap the merged "
           f"interval just before it. Start with [{srt[0][0]}, {srt[0][1]}].", pointers={I: {"start": srt[0][0]}},
           marks={M: {0: "insert"}})
    for i in range(1, len(srt)):
        a, b = srt[i]
        last = merged[-1]
        if a <= last[1]:
            old = last[1]
            last[1] = max(last[1], b)
            v.step(at="merged[-1][1] = max(merged[-1][1], end)", say=f"[{a}, {b}] starts at {a} ≤ {old}, the end of the "
                   f"last merged interval: they overlap. " + (f"Extend it to {last[1]}." if last[1] > old else
                   f"It ends inside, so the end stays {old}."), pointers={I: {"start": a}},
                   marks={I: {i: "active"}, M: {len(shown) - 1: "insert"}})
        else:
            merged.append([a, b])
            v.step(at="merged.append([start, end])  # a gap: start a new merged interval",
                   say=f"[{a}, {b}] starts at {a} > {last[1]}: there's a gap. Every later interval starts at {a} or "
                       "more, so the previous merged interval is final. Start a new one.",
                   pointers={I: {"start": a}}, marks={I: {i: "active"}, M: {len(shown) - 1: "push"}})
    v.step(at="return merged", say=f"{len(merged)} merged interval" + ("" if len(merged) == 1 else "s") + ".",
           marks={M: {k: "done" for k in range(len(shown))}})
    return merged
