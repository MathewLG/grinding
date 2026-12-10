def visualize(v, nums):
    v.array("nums", nums)
    l, r = 0, len(nums) - 1
    gone = {}
    v.step(at="l, r = 0, len(nums) - 1",
           say="A rotated sorted list is two increasing runs, and the minimum is where the second run starts. "
               "Compare the middle with the RIGHT end to see which side the drop is on.",
           pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]}, vars={"l": l, "r": r})
    while l < r:
        mid = (l + r) // 2
        if nums[mid] > nums[r]:
            for i in range(l, mid + 1):
                gone[i] = "skip"
            v.step(at="l = mid + 1",
                   say=f"nums[mid] = {nums[mid]} > nums[r] = {nums[r]}: values go down somewhere between mid and r, "
                       f"so the minimum is right of mid. l = {mid + 1}.",
                   pointers={"nums": {"l": l, "mid": mid, "r": r}}, ranges={"nums": [l, r]}, marks={"nums": dict(gone)},
                   vars={"l": mid + 1, "r": r, "mid": mid})
            l = mid + 1
        else:
            for i in range(mid + 1, r + 1):
                gone[i] = "skip"
            v.step(at="r = mid",
                   say=f"nums[mid] = {nums[mid]} ≤ nums[r] = {nums[r]}: nums[mid..r] is increasing, so nothing right of mid "
                       f"beats nums[mid]. Keep mid: r = {mid}.",
                   pointers={"nums": {"l": l, "mid": mid, "r": r}}, ranges={"nums": [l, r]}, marks={"nums": dict(gone)},
                   vars={"l": l, "r": mid, "mid": mid})
            r = mid
    v.step(at="return nums[l]", say=f"l = r = {l}: the minimum is {nums[l]}.",
           pointers={"nums": {"l": l}}, marks={"nums": {**gone, l: "match"}})
    return nums[l]
