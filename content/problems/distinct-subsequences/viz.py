def visualize(v, s, t):
    v.array("s", list(s))
    ways = [1] + [0] * len(t)
    W = "ways[j] (ways to pick t[:j] so far)"
    v.array(W, ways)
    v.step(at="ways = [1] + [0] * len(t)", say=f'Count how many ways each prefix of t = "{t}" can be picked from the letters '
           f"read so far. The empty prefix: one way (pick nothing).")
    for i, ch in enumerate(s):
        changed = []
        for j in range(len(t), 0, -1):
            if t[j - 1] == ch:
                if ways[j - 1]:
                    changed.append((j, ways[j - 1]))
                ways[j] += ways[j - 1]
        say = (f'Read s[{i}] = {ch}. ' + (
            f"It can be letter " + ", ".join(f"{j} of t (adding the {k} way{'' if k == 1 else 's'} to pick t[:{j - 1}])" for j, k in changed)
            + ". Updating from the right keeps this letter from being used twice in one subsequence."
            if changed else "It doesn't extend any prefix of t that's already possible."))
        v.step(at="ways[j] += ways[j - 1]", say=say, pointers={"s": {"ch": i}}, marks={W: {j: "insert" for j, _ in changed}})
    v.step(at="return ways[len(t)]", say=f'"{t}" appears as a subsequence of "{s}" in {ways[-1]} way'
           + ("" if ways[-1] == 1 else "s") + ".", marks={W: {len(t): "match"}})
    return ways[-1]
