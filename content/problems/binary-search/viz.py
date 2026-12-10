def visualize(v, nums, target):
    v.array("nums", nums)
    l, r = 0, len(nums) - 1
    out = {}
    v.step(at="l, r = 0, len(nums) - 1",
           say=f"Looking for {target}. If it's present, it's somewhere in nums[{l}..{r}]: the whole list for now.",
           pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]}, vars={"l": l, "r": r})
    while l <= r:
        mid = (l + r) // 2
        v.step(at="mid = (l + r) // 2",
               say=f"Check the middle of the range: mid = ({l} + {r}) // 2 = {mid}, nums[{mid}] = {nums[mid]}.",
               pointers={"nums": {"l": l, "mid": mid, "r": r}}, ranges={"nums": [l, r]}, marks={"nums": dict(out)},
               vars={"l": l, "r": r, "mid": mid})
        if nums[mid] == target:
            v.step(at="return mid", say=f"nums[{mid}] = {target}. Found it at index {mid}.",
                   pointers={"nums": {"mid": mid}}, marks={"nums": {**out, mid: "match"}}, vars={"l": l, "r": r, "mid": mid})
            return mid
        if nums[mid] < target:
            for k in range(l, mid + 1):
                out[k] = "skip"
            v.step(at="l = mid + 1",
                   say=f"{nums[mid]} < {target}. The list is sorted, so nums[{l}..{mid}] are all too small. "
                       f"Discard that half: l = {mid + 1}.",
                   pointers={"nums": {"l": mid + 1, "r": r}}, ranges={"nums": [mid + 1, r]} if mid + 1 <= r else None,
                   marks={"nums": dict(out)}, vars={"l": mid + 1, "r": r, "mid": mid})
            l = mid + 1
        else:
            for k in range(mid, r + 1):
                out[k] = "skip"
            v.step(at="r = mid - 1",
                   say=f"{nums[mid]} > {target}. Everything from index {mid} to {r} is too big. Discard it: r = {mid - 1}.",
                   pointers={"nums": {"l": l, "r": mid - 1}}, ranges={"nums": [l, mid - 1]} if l <= mid - 1 else None,
                   marks={"nums": dict(out)}, vars={"l": l, "r": mid - 1, "mid": mid})
            r = mid - 1
    v.step(at="return -1", say=f"The range is empty (l = {l} > r = {r}): {target} isn't in the list.",
           marks={"nums": dict(out)}, vars={"l": l, "r": r})
    return -1
