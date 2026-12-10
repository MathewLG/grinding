def visualize(v, nums, k):
    v.array("nums", nums)

    def parts_needed(limit):
        parts, total = 1, 0
        for x in nums:
            if total + x > limit:
                parts += 1
                total = 0
            total += x
        return parts

    l, r = max(nums), sum(nums)
    v.step(at="l, r = max(nums), sum(nums)",
           say=f"Guess the answer instead: 'can every part's sum stay ≤ L?' L is at least {l} (the biggest value sits in some part) and at most {r} (one part). Bigger L is never harder, so binary search it.",
           vars={"l": l, "r": r, "k": k})
    while l < r:
        mid = (l + r) // 2
        need = parts_needed(mid)
        if need <= k:
            v.step(at="r = mid  # mid is achievable; try smaller",
                   say=f"L = {mid}: cutting greedily whenever the next value would push a part past {mid} gives {need} part(s) ≤ {k}. Achievable (extra parts can be split off). r = {mid}.",
                   vars={"l": l, "r": mid, "mid": mid, "parts": need})
            r = mid
        else:
            v.step(at="l = mid + 1", say=f"L = {mid}: it needs {need} parts > {k}. Too small. l = {mid + 1}.",
                   vars={"l": mid + 1, "r": r, "mid": mid, "parts": need})
            l = mid + 1
    v.step(at="return l", say=f"The smallest possible largest part sum is {l}.", vars={"l": l})
    return l
