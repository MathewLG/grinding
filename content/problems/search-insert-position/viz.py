def visualize(v, nums, target):
    v.array("nums", nums)
    l, r = 0, len(nums)
    out = {}
    v.step(at="l, r = 0, len(nums)  # the answer is somewhere in [l, r]",
           say=f"We want the first index whose value is ≥ {target}. It could be anywhere from 0 to {len(nums)} (past the end), so the range is [{l}, {r}].",
           pointers={"nums": {"l": l}}, vars={"l": l, "r": r})
    while l < r:
        mid = (l + r) // 2
        if nums[mid] < target:
            for k in range(l, mid + 1):
                out[k] = "skip"
            v.step(at="l = mid + 1  # target goes after mid",
                   say=f"mid = {mid}: nums[{mid}] = {nums[mid]} < {target}, so {target} belongs after it. l = {mid + 1}.",
                   pointers={"nums": {"l": l, "mid": mid}}, ranges={"nums": [l, r - 1]}, marks={"nums": dict(out)}, vars={"l": mid + 1, "r": r, "mid": mid})
            l = mid + 1
        else:
            for k in range(mid + 1, r):
                out[k] = "skip"
            v.step(at="r = mid  # mid could be the answer",
                   say=f"mid = {mid}: nums[{mid}] = {nums[mid]} ≥ {target}, so index {mid} works, but an earlier one might too. Keep it: r = {mid}.",
                   pointers={"nums": {"l": l, "mid": mid}}, ranges={"nums": [l, r - 1]}, marks={"nums": {**out, mid: "hit"}}, vars={"l": l, "r": mid, "mid": mid})
            r = mid
    where = (f"nums[{l}] = {nums[l]} is the first value ≥ {target}" if l < len(nums) else f"every value is smaller than {target}, so it goes at the end")
    v.step(at="return l", say=f"l == r = {l}: {where}. {'Found' if l < len(nums) and nums[l] == target else 'Insert'} at index {l}.",
           pointers={"nums": {"l": min(l, len(nums) - 1)}}, marks={"nums": {**out, **({l: "match"} if l < len(nums) else {})}}, vars={"l": l, "r": r})
    return l
