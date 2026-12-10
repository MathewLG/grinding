def visualize(v, nums):
    v.array("nums", nums)
    best = []
    v.dp("best (first i + 1 houses)", best)
    prev, cur = 0, 0
    v.step(at="prev, cur = 0, 0", say="With no houses, the loot is 0.", vars={"prev": prev, "cur": cur})
    for i, x in enumerate(nums):
        skip, take = cur, prev + x
        prev, cur = cur, max(skip, take)
        best.append(cur)
        v.step(at="prev, cur = cur, max(cur, prev + x)", say=f"House {i} holds {x}. Skip it: keep {skip}. Rob it: {x} plus "
               f"the best that avoids house {i - 1}, {take - x}, so {take}. "
               + (f"Robbing wins: {cur}." if take > skip else f"Skipping is at least as good: {cur}."),
               pointers={"nums": {"i": i}}, vars={"prev": prev, "cur": cur},
               marks={"nums": {i: "hit" if take > skip else "skip"}, "best (first i + 1 houses)": {i: "insert"}},
               deps={"best (first i + 1 houses)": {i: [j for j in (i - 1, i - 2) if j >= 0]}})
    v.step(at="return cur", say=f"The most you can take from all {len(nums)} houses is {cur}.", vars={"prev": prev, "cur": cur})
    return cur
