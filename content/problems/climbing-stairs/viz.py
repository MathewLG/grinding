def visualize(v, n):
    ways = [1, 1][: n + 1]
    v.dp("ways[i] (ways to reach step i)", ways)
    prev, cur = 1, 1
    v.step(at="prev, cur = 1, 1", say="There's 1 way to be at step 0 (don't move) and 1 way to reach step 1 (one stair).",
           vars={"prev": prev, "cur": cur})
    for i in range(2, n + 1):
        prev, cur = cur, prev + cur
        ways.append(cur)
        v.step(at="prev, cur = cur, prev + cur", say=f"The last move to step {i} was either one stair from step {i - 1} "
               f"({ways[i - 1]} ways) or two stairs from step {i - 2} ({ways[i - 2]} ways): {ways[i - 1]} + "
               f"{ways[i - 2]} = {cur}.", vars={"prev": prev, "cur": cur},
               marks={"ways[i] (ways to reach step i)": {i: "insert"}},
               deps={"ways[i] (ways to reach step i)": {i: [i - 1, i - 2]}})
    v.step(at="return cur", say=f"{cur} ways to climb {n} step" + ("" if n == 1 else "s") + ".",
           vars={"prev": prev, "cur": cur}, marks={"ways[i] (ways to reach step i)": {n: "match"}})
    return cur
