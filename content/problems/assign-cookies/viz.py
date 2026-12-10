def visualize(v, g, s):
    g, s = sorted(g), sorted(s)
    v.array("g (sorted greed)", g)
    v.array("s (sorted sizes)", s)
    G, S = "g (sorted greed)", "s (sorted sizes)"
    v.step(at="g, s = sorted(g), sorted(s)", say=f"Sort both. Hand out cookies from smallest to largest; each one goes to the least "
           "greedy child still waiting, if it's big enough. A cookie too small for that child is too small for everyone left.")
    child = 0
    for k, cookie in enumerate(s):
        if child < len(g) and cookie >= g[child]:
            v.step(at="child += 1  # the smallest cookie", say=f"Cookie {cookie} ≥ greed {g[child]}: child {child} is content. "
                   "Using the smallest cookie that works keeps bigger ones for greedier children.",
                   pointers={G: {"child": child}, S: {"k": k}}, marks={G: {child: "match"}, S: {k: "match"}})
            child += 1
        elif child < len(g):
            v.step(at="for cookie in s:  # smallest cookies first", say=f"Cookie {cookie} < greed {g[child]}: too small for every "
                   "child still waiting (they're all at least this greedy). Skip it.",
                   pointers={G: {"child": child}, S: {"k": k}}, marks={S: {k: "skip"}})
        else:
            break
    v.step(at="return child", say=f"{child} child(ren) content.", marks={G: {i: "done" for i in range(child)}})
    return child
