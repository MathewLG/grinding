def visualize(v, fruits):
    v.array("fruits", fruits)
    count = v.map("count", {})
    l = 0
    best = 0
    v.step(at="count = {}", say="Find the longest stretch with at most 2 fruit types. count[type] = how many of that type are in the window.")
    for r, f in enumerate(fruits):
        count[f] = count.get(f, 0) + 1
        v.step(at="count[f] = count.get(f, 0) + 1", say=f"Pick fruits[{r}] = {f}. Types in the window: {sorted(count)}.",
               pointers={"fruits": {"l": l, "r": r}}, ranges={"fruits": [l, r]}, marks={"fruits": {r: "insert"}, "count": {f: "insert"}},
               vars={"best": best})
        while len(count) > 2:
            g = fruits[l]
            count[g] -= 1
            gone = count[g] == 0
            if gone:
                del count[g]
            v.step(at="del count[g]  # that type left the window" if gone else "count[g] -= 1",
                   say=(f"3 types is too many. Drop fruits[{l}] = {g}" + (f": no {g} is left, so only 2 types remain." if gone else f"; there are still {count[g]} of type {g}, keep shrinking.")),
                   pointers={"fruits": {"l": l, "r": r}}, marks={"fruits": {l: "skip"}}, vars={"best": best})
            l += 1
        best = max(best, r - l + 1)
        v.step(at="best = max(best, r - l + 1)", say=f"Window [{l}..{r}] has {r - l + 1} fruits of {len(count)} type(s). best = {best}.",
               pointers={"fruits": {"l": l, "r": r}}, ranges={"fruits": [l, r]}, vars={"best": best})
    v.step(at="return best", say=f"The longest stretch with at most 2 types has {best} fruits.", vars={"best": best})
    return best
