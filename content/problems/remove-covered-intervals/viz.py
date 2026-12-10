def visualize(v, intervals):
    srt = sorted(intervals, key=lambda iv: (iv[0], -iv[1]))
    I = "intervals (by start, longest first on ties)"
    v.intervals(I, srt)
    remaining = 0
    max_end = float("-inf")
    v.step(at="intervals = sorted(intervals, key=lambda iv: (iv[0], -iv[1]))", say="Sort by start; on equal starts, longest "
           "first. Then every earlier interval starts no later than the current one, so the current one is covered exactly "
           "when some earlier interval reaches at least as far right.")
    kept = {}
    budget = [60]
    for i, (start, end) in enumerate(srt):
        if end > max_end:
            remaining += 1
            prev = max_end
            max_end = end
            kept[i] = "done"
            say = (f"[{start}, {end}] reaches past every earlier interval (furthest end so far: "
                   f"{'none' if prev == float('-inf') else prev}): not covered. Keep it; furthest end is now {end}.")
            at, mark = "remaining += 1", "insert"
        else:
            say = f"[{start}, {end}] ends at {end} ≤ {max_end}, and an earlier interval starting no later reaches {max_end}: covered."
            at, mark = "if end > max_end:", "skip"
        if budget[0] > 0:
            budget[0] -= 1
            v.step(at=at, say=say, pointers={I: {"t": max_end}}, marks={I: {**kept, i: mark}}, vars={"remaining": remaining})
    v.step(at="return remaining", say=f"{remaining} interval(s) are not covered by any other.", marks={I: kept}, vars={"remaining": remaining})
    return remaining
