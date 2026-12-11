def visualize(v, nums, target):
    ways = [1] + [0] * target
    W = "ways[t] (ordered sequences summing to t)"
    v.dp(W, ways)
    v.array("nums", nums)
    v.step(at="ways = [1] + [0] * target", say=f"ways[0] = 1: the empty sequence. For each total t, a sequence ends with one of "
           f"{nums}; if it ends with x, what comes before is any sequence for t − x.")
    for t in range(1, target + 1):
        parts, deps = [], []
        for x in nums:
            if x <= t:
                ways[t] += ways[t - x]
                parts.append(f"end with {x}: ways[{t - x}] = {ways[t - x]}")
                deps.append(t - x)
        v.step(at="ways[t] += ways[t - x]", say=f"t = {t}: " + ("; ".join(parts) if parts else "every number is bigger than t")
               + f". Total {ways[t]}.", marks={W: {t: "insert" if ways[t] else "miss"}}, deps={W: {t: deps}} if deps else None)
    v.step(at="return ways[target]", say=f"{ways[target]} ordered sequence{'s' if ways[target] != 1 else ''} add up to {target}.",
           marks={W: {target: "match"}})
    return ways[target]
