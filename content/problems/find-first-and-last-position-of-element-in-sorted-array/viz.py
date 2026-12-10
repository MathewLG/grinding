def visualize(v, nums, target):
    v.array("nums", nums)

    def first_at_least(t, label):
        l, r = 0, len(nums)
        v.step(at="l, r = 0, len(nums)", say=f"{label}: find the first index whose value is ≥ {t}. It's somewhere in [0, {len(nums)}].",
               vars={"t": t, "l": l, "r": r})
        while l < r:
            mid = (l + r) // 2
            if nums[mid] < t:
                v.step(at="l = mid + 1", say=f"nums[{mid}] = {nums[mid]} < {t}: the answer is after {mid}.",
                       pointers={"nums": {"l": l, "mid": mid}}, ranges={"nums": [l, r - 1]}, marks={"nums": {mid: "miss"}}, vars={"t": t, "l": mid + 1, "r": r})
                l = mid + 1
            else:
                v.step(at="r = mid", say=f"nums[{mid}] = {nums[mid]} ≥ {t}: {mid} is a candidate; look further left.",
                       pointers={"nums": {"l": l, "mid": mid}}, ranges={"nums": [l, r - 1]}, marks={"nums": {mid: "hit"}}, vars={"t": t, "l": l, "r": mid})
                r = mid
        return l

    start = first_at_least(target, "First copy")
    if start == len(nums) or nums[start] != target:
        v.step(at="return [-1, -1]  # target isn't there",
               say=f"The first value ≥ {target} is {'past the end' if start == len(nums) else nums[start]}, not {target}: it isn't in the list.")
        return [-1, -1]
    v.step(at="start = first_at_least(target)", say=f"The first {target} is at index {start}. Now the last one: it's right before the first value ≥ {target + 1}.",
           marks={"nums": {start: "match"}})
    end = first_at_least(target + 1, "Last copy") - 1
    v.step(at="end = first_at_least(target + 1) - 1  # last copy is just before the first bigger value",
           say=f"The first value ≥ {target + 1} is at index {end + 1}, so the last {target} is at {end}. Two binary searches: O(log n), even if {target} repeats a lot.",
           ranges={"nums": [start, end]}, marks={"nums": {k: "match" for k in range(start, end + 1)}})
    return [start, end]
