def visualize(v, intervals):
    I = "intervals sorted by end"
    srt = sorted(intervals, key=lambda iv: iv[1])
    v.intervals(I, srt)
    removed = 0
    prev_end = srt[0][1]
    v.step(at="prev_end = intervals[0][1]  # end of the last interval we kept",
           say=f"Sort by end. [{srt[0][0]}, {srt[0][1]}] ends first; keeping it leaves the most room for the rest, so keep it.",
           marks={I: {0: "match"}}, pointers={I: {"prev_end": prev_end}}, vars={"prev_end": prev_end, "removed": 0})
    for i in range(1, len(srt)):
        a, b = srt[i]
        if a < prev_end:
            removed += 1
            v.step(at="removed += 1", say=f"[{a}, {b}] starts at {a} < {prev_end}: it overlaps the last kept interval, "
                   f"which ends no later than {b}. Dropping this one is never worse.", pointers={I: {"prev_end": prev_end}},
                   marks={I: {i: "skip"}}, vars={"prev_end": prev_end, "removed": removed})
        else:
            old, prev_end = prev_end, b
            v.step(at="prev_end = end  # no overlap (touching is fine): keep it", say=f"[{a}, {b}] starts at {a} ≥ {old}, "
                   f"the last kept end: no overlap. Keep it; prev_end = {b}.", pointers={I: {"prev_end": prev_end}},
                   marks={I: {i: "match"}}, vars={"prev_end": prev_end, "removed": removed})
    v.step(at="return removed", say=f"{len(srt) - removed} intervals kept, {removed} removed.",
           vars={"removed": removed})
    return removed
