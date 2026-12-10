def visualize(v, nums, target):
    v.array("nums", nums)
    l, r = 0, len(nums) - 1
    gone = {}
    v.step(at="l, r = 0, len(nums) - 1",
           say=f"Looking for {target}. Whatever mid is, at least one of the halves nums[l..mid] and nums[mid..r] is sorted. "
               "Find that half and ask whether the target is inside its range.",
           pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]}, vars={"l": l, "r": r})
    while l <= r:
        mid = (l + r) // 2
        ptr = {"nums": {"l": l, "mid": mid, "r": r}}
        if nums[mid] == target:
            v.step(at="return mid", say=f"nums[{mid}] = {target}. Found it.", pointers=ptr,
                   marks={"nums": {**gone, mid: "match"}}, vars={"l": l, "r": r, "mid": mid})
            return mid
        if nums[l] <= nums[mid]:
            inside = nums[l] <= target < nums[mid]
            v.step(at="if nums[l] <= nums[mid]",
                   say=f"nums[l] = {nums[l]} ≤ nums[mid] = {nums[mid]}: the left half is sorted, covering values {nums[l]}..{nums[mid]}. "
                       + (f"{target} is in that range, so search left." if inside else f"{target} isn't in that range, so search right."),
                   pointers=ptr, ranges={"nums": [l, mid]}, marks={"nums": dict(gone)}, vars={"l": l, "r": r, "mid": mid})
            if inside:
                for i in range(mid, r + 1):
                    gone[i] = "skip"
                r = mid - 1
            else:
                for i in range(l, mid + 1):
                    gone[i] = "skip"
                l = mid + 1
        else:
            inside = nums[mid] < target <= nums[r]
            v.step(at="if nums[mid] < target <= nums[r]",
                   say=f"nums[l] = {nums[l]} > nums[mid] = {nums[mid]}, so the drop is in the left half and the RIGHT half is sorted, covering "
                       f"{nums[mid]}..{nums[r]}. " + (f"{target} is in that range, so search right." if inside else f"{target} isn't, so search left."),
                   pointers=ptr, ranges={"nums": [mid, r]}, marks={"nums": dict(gone)}, vars={"l": l, "r": r, "mid": mid})
            if inside:
                for i in range(l, mid + 1):
                    gone[i] = "skip"
                l = mid + 1
            else:
                for i in range(mid, r + 1):
                    gone[i] = "skip"
                r = mid - 1
    v.step(at="return -1", say=f"The range is empty: {target} isn't in the list.", marks={"nums": dict(gone)})
    return -1
