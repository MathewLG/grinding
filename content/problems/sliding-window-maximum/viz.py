def visualize(v, nums, k):
    v.array("nums", nums)
    dq = v.array("dq", [])
    out = v.array("out", [])
    v.step(at="dq = deque()",
           say=f"Window size k = {k}. dq holds indices of values that could still become a window maximum, "
               "with values decreasing from front to back. The front is always the current maximum.")
    for r, x in enumerate(nums):
        popped = []
        while dq and nums[dq[-1]] <= x:
            popped.append(dq.pop())
        if popped:
            v.step(at="dq.pop()",
                   say=f"nums[{r}] = {x} arrives. Remove {', '.join(str(nums[i]) for i in popped)} from the back: they're ≤ {x} and leave the window "
                       f"before it, so they can never be a maximum again.",
                   pointers={"nums": {"r": r}}, marks={"nums": {i: "skip" for i in popped}},
                   ranges={"nums": [max(0, r - k + 1), r]}, vars={"r": r, "x": x})
        dq.append(r)
        v.step(at="dq.append(r)", say=f"Append index {r} (value {x}) to the back of dq.",
               pointers={"nums": {"r": r}}, marks={"dq": {len(dq) - 1: "push"}},
               ranges={"nums": [max(0, r - k + 1), r]}, vars={"r": r, "x": x})
        if dq[0] <= r - k:
            gone = dq.pop(0)
            v.step(at="dq.popleft()",
                   say=f"The front index {gone} is outside the window [{r - k + 1}, {r}]. Drop it from the front.",
                   pointers={"nums": {"r": r}}, marks={"nums": {gone: "skip"}},
                   ranges={"nums": [r - k + 1, r]}, vars={"r": r, "x": x})
        if r >= k - 1:
            out.append(nums[dq[0]])
            v.step(at="out.append(nums[dq[0]])",
                   say=f"Window nums[{r - k + 1}..{r}] is complete. Its maximum is at the front of dq: nums[{dq[0]}] = {nums[dq[0]]}.",
                   pointers={"nums": {"r": r}}, ranges={"nums": [r - k + 1, r]},
                   marks={"nums": {dq[0]: "match"}, "dq": {0: "hit"}, "out": {len(out) - 1: "insert"}},
                   vars={"r": r, "x": x})
    v.step(at="return out", say=f"Each index was appended once and removed at most once: O(n). Maxima: {list(out)}.")
    return list(out)
