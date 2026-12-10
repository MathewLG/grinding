def visualize(v, stones):
    total = sum(stones)
    half = total // 2
    reachable = [True] + [False] * half
    R = "reachable[s] (some group weighs s)"
    shown = ["✓"] + [""] * half
    v.array("stones", stones)
    v.dp(R, shown)
    v.step(at="half = total // 2", say=f"Every smash subtracts one stone from another, so in the end the stones split into two "
           f"groups and what's left is the difference of their weights. Total = {total}: make one group as close to "
           f"{total} / 2 as possible, i.e. find the largest reachable group weight ≤ {half}.")
    for i, w in enumerate(stones):
        new = []
        for s in range(half, w - 1, -1):
            if reachable[s - w] and not reachable[s]:
                reachable[s] = True
                shown[s] = "✓"
                new.append(s)
        v.step(at="reachable[s] = True", say=f"Stone {w}: add it to every group weight already reachable (going downward so it's "
               f"used once). New weights: {sorted(new) if new else 'none'}.", pointers={"stones": {"i": i}},
               marks={R: {s: "insert" for s in new}})
    best = max(s for s in range(half + 1) if reachable[s])
    v.step(at="return total - 2 * best", say=f"The best group weighs {best}; the other weighs {total - best}. They cancel down "
           f"to {total - best} − {best} = {total - 2 * best}.", marks={R: {best: "match"}})
    return total - 2 * best
