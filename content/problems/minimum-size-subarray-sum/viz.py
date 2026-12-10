def visualize(v, target, nums):
    v.array("nums", nums)
    l = 0
    total = 0
    best = len(nums) + 1
    v.step(at="best = len(nums) + 1", say=f"Find the shortest window with sum ≥ {target}. best starts as 'impossible' ({len(nums) + 1}).",
           vars={"target": target, "best": "none"})
    for r, x in enumerate(nums):
        total += x
        v.step(at="total += x", say=f"Grow: add nums[{r}] = {x}. Window [{l}..{r}] sums to {total}.",
               pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]}, marks={"nums": {r: "insert"}},
               vars={"total": total, "best": best if best <= len(nums) else "none"})
        while total >= target:
            best = min(best, r - l + 1)
            v.step(at="best = min(best, r - l + 1)",
                   say=f"{total} ≥ {target}: window [{l}..{r}] works with length {r - l + 1}. best = {best}. All values are positive, so drop nums[{l}] = {nums[l]} and see if a shorter one still works.",
                   pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]}, marks={"nums": {l: "skip"}},
                   vars={"total": total, "best": best})
            total -= nums[l]
            l += 1
    ans = best if best <= len(nums) else 0
    v.step(at="return best if best <= len(nums) else 0",
           say=(f"The shortest window has length {ans}." if ans else f"Even the whole array sums to less than {target}: return 0."),
           vars={"best": ans})
    return ans
