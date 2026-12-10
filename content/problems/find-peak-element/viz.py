def visualize(v, nums):
    v.array("nums", nums)
    l, r = 0, len(nums) - 1
    out = {}
    v.step(at="l, r = 0, len(nums) - 1  # some peak lies in nums[l..r]",
           say="Think of the values as a mountain range with -∞ beyond both ends. Any range that starts going up from its left edge and comes down to its right edge holds a peak. The whole list qualifies.",
           pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]})
    while l < r:
        mid = (l + r) // 2
        if nums[mid] < nums[mid + 1]:
            for k in range(l, mid + 1):
                out[k] = "skip"
            v.step(at="l = mid + 1  # uphill to the right: a peak is ahead",
                   say=f"nums[{mid}] = {nums[mid]} < nums[{mid + 1}] = {nums[mid + 1]}: walking right goes uphill, and the slope must come down again before the -∞ at the end. A peak is in [{mid + 1}..{r}].",
                   pointers={"nums": {"l": l, "mid": mid, "r": r}}, ranges={"nums": [mid + 1, r]}, marks={"nums": dict(out)})
            l = mid + 1
        else:
            for k in range(mid + 1, r + 1):
                out[k] = "skip"
            v.step(at="r = mid  # downhill: mid or something left of it is a peak",
                   say=f"nums[{mid}] = {nums[mid]} > nums[{mid + 1}] = {nums[mid + 1]}: it's downhill to the right, so going left from {mid} must reach a peak (possibly {mid} itself). Keep [{l}..{mid}].",
                   pointers={"nums": {"l": l, "mid": mid, "r": r}}, ranges={"nums": [l, mid]}, marks={"nums": dict(out)})
            r = mid
    v.step(at="return l", say=f"One index left: nums[{l}] = {nums[l]} is bigger than its neighbours. It's a peak.",
           marks={"nums": {**out, l: "match"}})
    return l
