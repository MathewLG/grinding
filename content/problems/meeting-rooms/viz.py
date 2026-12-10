def visualize(v, intervals):
    I = "meetings sorted by start"
    srt = sorted(intervals)
    v.array(I, [f"[{a}, {b}]" for a, b in srt])
    v.step(at="intervals = sorted(intervals)", say="Sort by start. If two meetings clash, then some meeting clashes with "
           "the one right before it in this order, so checking neighbours is enough.")
    for i in range(1, len(srt)):
        (pa, pb), (a, b) = srt[i - 1], srt[i]
        if a < pb:
            v.step(at="return False", say=f"[{a}, {b}] starts at {a}, before [{pa}, {pb}] ends at {pb}: you can't be in "
                   "both.", pointers={I: {"i": i}}, marks={I: {i - 1: "mismatch", i: "mismatch"}})
            return False
        v.step(at="if intervals[i][0] < intervals[i - 1][1]:  # starts before the previous meeting ends",
               say=f"[{a}, {b}] starts at {a} ≥ {pb}, when [{pa}, {pb}] ends: no clash.", pointers={I: {"i": i}},
               marks={I: {i - 1: "done", i: "active"}})
    v.step(at="return True", say="No neighbours clash, so every meeting can be attended.",
           marks={I: {k: "match" for k in range(len(srt))}})
    return True
