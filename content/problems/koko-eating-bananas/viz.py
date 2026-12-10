def visualize(v, piles, h):
    v.array("piles", piles)
    l, r = 1, max(piles)
    v.step(at="l, r = 1, max(piles)",
           say=f"Search the answer itself: a speed k between 1 and {r}. At k = {r} every pile takes 1 hour, and "
               f"{len(piles)} ≤ {h}, so {r} always works. Faster speeds only use fewer hours: the yes/no answers are monotonic.",
           vars={"l": l, "r": r})
    while l < r:
        k = (l + r) // 2
        per = [(p + k - 1) // k for p in piles]
        hours = sum(per)
        v.step(at="hours = sum((p + k - 1) // k for p in piles)",
               say=f"Try k = ({l} + {r}) // 2 = {k}: hours per pile = {per} → {hours} hours in total (limit {h}).",
               marks={"piles": {i: ("match" if hours <= h else "miss") for i in range(len(piles))}},
               vars={"l": l, "r": r, "k": k, "hours": hours})
        if hours <= h:
            r = k
            v.step(at="r = k", say=f"{hours} ≤ {h}: speed {k} works, so the minimum is {k} or lower. r = {k}.",
                   vars={"l": l, "r": r, "k": k})
        else:
            l = k + 1
            v.step(at="l = k + 1", say=f"{hours} > {h}: speed {k} is too slow, and so is anything slower. l = {k + 1}.",
                   vars={"l": l, "r": r, "k": k})
    v.step(at="return l", say=f"l = r = {l}: the slowest speed that finishes within {h} hours.", vars={"answer": l})
    return l
