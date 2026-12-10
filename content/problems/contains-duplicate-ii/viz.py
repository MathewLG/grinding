def visualize(v, nums, k):
    v.array("nums", nums)
    window = v.set("window", set())
    v.step(at="window = set()", say=f"Keep a set of the last {k} values only. A duplicate found in it is at most {k} positions back.", vars={"k": k})
    for i, x in enumerate(nums):
        lo = max(0, i - k)
        if x in window:
            j = max(t for t in range(lo, i) if nums[t] == x)
            v.step(at="return True  # a copy within the last k positions",
                   say=f"nums[{i}] = {x} is already in the window: it appeared at index {j}, and {i} - {j} = {i - j} ≤ {k}.",
                   pointers={"nums": {"i": i}}, ranges={"nums": [lo, i]}, marks={"nums": {i: "match", j: "match"}, "window": {x: "hit"}}, vars={"i": i})
            return True
        window.add(x)
        v.step(at="window.add(x)", say=f"nums[{i}] = {x} isn't among the last {k} values. Add it.",
               pointers={"nums": {"i": i}}, ranges={"nums": [lo, i]}, marks={"window": {x: "insert"}}, vars={"i": i})
        if len(window) > k:
            old = nums[i - k]
            window.remove(old)
            v.step(at="window.remove(nums[i - k])  # slid out of range",
                   say=f"The window now holds {k + 1} values. nums[{i - k}] = {old} is too far back for any later index: drop it.",
                   pointers={"nums": {"i": i}}, marks={"nums": {i - k: "skip"}}, vars={"i": i})
    v.step(at="return False", say=f"No value repeats within {k} positions.")
    return False
