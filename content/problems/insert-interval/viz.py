def visualize(v, intervals, newInterval):
    I, O = "intervals", "out"
    v.intervals(I, intervals)
    result = []
    shown = result
    v.intervals(O, result)
    start, end = newInterval
    cur = [[start, end]]
    v.intervals("new interval", cur)
    v.step(at="start, end = newInterval", say=f"The new interval is [{start}, {end}]. The list is sorted and disjoint, so "
           "it splits into three runs: before it, overlapping it, after it.", vars={"start": start, "end": end})

    def keep(a, b):
        result.append([a, b])

    i, n = 0, len(intervals)
    while i < n and intervals[i][1] < start:
        a, b = intervals[i]
        keep(a, b)
        v.step(at="out.append(intervals[i])", say=f"[{a}, {b}] ends at {b} < {start}, before the new interval starts: "
               "copy it.", pointers={I: {"start": a}}, marks={I: {i: "skip"}}, vars={"start": start, "end": end})
        i += 1
    while i < n and intervals[i][0] <= end:
        a, b = intervals[i]
        old = end
        start, end = min(start, a), max(end, b)
        cur[0] = [start, end]
        v.step(at="end = max(end, intervals[i][1])", say=f"[{a}, {b}] starts at {a} ≤ {old}, so it overlaps: absorb "
               f"it. The merged interval is now [{start}, {end}].", pointers={I: {"start": a}}, marks={I: {i: "insert"}},
               vars={"start": start, "end": end})
        i += 1
    keep(start, end)
    v.step(at="out.append([start, end])", say=(f"[{intervals[i][0]}, {intervals[i][1]}] starts at {intervals[i][0]} > "
           f"{end}, so it and everything after it lie past the new interval. " if i < n else "No intervals left. ") + f"Add the merged [{start}, {end}].",
           marks={O: {len(shown) - 1: "match"}}, vars={"start": start, "end": end})
    if i < n:
        for a, b in intervals[i:]:
            keep(a, b)
        v.step(at="out.extend(intervals[i:])", say=(f"The remaining interval starts after {end}: copy it unchanged." if n - i == 1 else
               f"The remaining {n - i} intervals start after {end}: copy them unchanged."), marks={I: {k: "skip" for k in range(i, n)}})
    v.step(at="return out", say=f"{len(result)} interval" + ("" if len(result) == 1 else "s") + ", still sorted and "
           "disjoint.")
    return result
