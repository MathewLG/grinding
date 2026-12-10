def visualize(v, x):
    l, r = 0, x
    v.step(at="l, r = 0, x  # the answer is in [l, r]",
           say=f"We want the largest k with k·k ≤ {x}. It's at least 0 and at most {x}, so search [0, {x}].", vars={"l": l, "r": r})
    while l < r:
        mid = (l + r + 1) // 2
        if mid * mid <= x:
            v.step(at="l = mid", say=f"mid = {mid}: {mid}² = {mid * mid} ≤ {x}, so {mid} works and the answer is at least {mid}. l = {mid}.",
                   vars={"l": mid, "r": r, "mid": mid})
            l = mid
        else:
            v.step(at="r = mid - 1", say=f"mid = {mid}: {mid}² = {mid * mid} > {x}, too big, and so is everything above it. r = {mid - 1}.",
                   vars={"l": l, "r": mid - 1, "mid": mid})
            r = mid - 1
    v.step(at="return l", say=f"l == r = {l}: {l}² = {l * l} ≤ {x} < {(l + 1) * (l + 1)} = {l + 1}². The square root rounded down is {l}.",
           vars={"l": l, "r": r})
    return l
