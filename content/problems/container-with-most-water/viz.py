def visualize(v, height):
    v.array("height", height)
    l, r = 0, len(height) - 1
    best = 0
    v.step(at="l, r = 0, len(height) - 1",
           say="Start with the widest container: the two outermost walls. Any other container is narrower, "
               "so it can only win by being taller.",
           pointers={"height": {"l": l, "r": r}}, vars={"l": l, "r": r, "best": best})
    while l < r:
        area = (r - l) * min(height[l], height[r])
        v.step(at="area = (r - l) * min(height[l], height[r])",
               say=f"Width {r - l} × the shorter wall min({height[l]}, {height[r]}) = {min(height[l], height[r])} → area {area}.",
               pointers={"height": {"l": l, "r": r}}, ranges={"height": [l, r]},
               vars={"l": l, "r": r, "area": area, "best": best})
        prev = best
        best = max(best, area)
        if best > prev:
            v.step(at="best = max(best, area)", say=f"New best: {best}.",
                   pointers={"height": {"l": l, "r": r}}, ranges={"height": [l, r]}, marks={"height": {l: "match", r: "match"}},
                   vars={"l": l, "r": r, "area": area, "best": best})
        if height[l] < height[r]:
            v.step(at="l += 1",
                   say=f"The left wall ({height[l]}) is shorter. Every narrower container using it is capped at height "
                       f"{height[l]} and is narrower, so none can beat {area}. Discard it: move l.",
                   pointers={"height": {"l": l, "r": r}}, marks={"height": {l: "skip"}},
                   vars={"l": l, "r": r, "best": best})
            l += 1
        else:
            v.step(at="r -= 1",
                   say=f"The right wall ({height[r]}) is no taller than the left. By the same argument it can't do better "
                       "with any closer partner. Discard it: move r.",
                   pointers={"height": {"l": l, "r": r}}, marks={"height": {r: "skip"}},
                   vars={"l": l, "r": r, "best": best})
            r -= 1
    v.step(at="return best", say=f"The pointers met. Every discarded wall was provably useless, so the best is {best}.",
           vars={"best": best})
    return best
