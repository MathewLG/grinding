def visualize(v, cost):
    n = len(cost)
    v.array("cost", cost)
    best = [0, 0]
    v.dp("best[i] (cheapest way to stand on step i)", best)
    prev, cur = 0, 0
    v.step(at="prev, cur = 0, 0", say="You may start on step 0 or step 1 for free, so both cost 0 to stand on.",
           vars={"prev": prev, "cur": cur})
    for i in range(2, n + 1):
        one = cur + cost[i - 1]
        two = prev + cost[i - 2]
        prev, cur = cur, min(one, two)
        best.append(cur)
        where = "the top" if i == n else f"step {i}"
        v.step(at="prev, cur = cur, min(", say=f"To reach {where}: from step {i - 1} costs {best[i - 1]} + "
               f"{cost[i - 1]} = {one}; from step {i - 2} costs {best[i - 2]} + {cost[i - 2]} = {two}. Keep {cur}.",
               vars={"prev": prev, "cur": cur},
               marks={"best[i] (cheapest way to stand on step i)": {i: "insert"},
                      "cost": {(i - 1 if one <= two else i - 2): "active"}},
               deps={"best[i] (cheapest way to stand on step i)": {i: [i - 1 if one <= two else i - 2]}})
    v.step(at="return cur  # step", say=f"The top (step {n}) costs {cur} at the least.", vars={"prev": prev, "cur": cur},
           marks={"best[i] (cheapest way to stand on step i)": {n: "match"}})
    return cur
