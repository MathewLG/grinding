def visualize(v, nums, k):
    v.array("nums", nums)
    l = 0
    zeros = 0
    best = 0
    v.step(at="zeros = 0", say=f"Rephrase: the longest window containing at most k = {k} zeros (those are the ones we flip).", vars={"k": k})
    for r, x in enumerate(nums):
        if x == 0:
            zeros += 1
            v.step(at="zeros += 1", say=f"nums[{r}] is a 0: it needs a flip. Zeros in the window: {zeros} of {k} allowed.",
                   pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]}, marks={"nums": {r: "miss"}}, vars={"zeros": zeros, "best": best})
        while zeros > k:
            if nums[l] == 0:
                zeros -= 1
                v.step(at="zeros -= 1  # one flip is given back", say=f"Too many zeros. nums[{l}] is a 0 leaving the window: its flip is freed ({zeros} now).",
                       pointers={"nums": {"l": l, "r": r}}, marks={"nums": {l: "skip"}}, vars={"zeros": zeros, "best": best})
            else:
                v.step(at="l += 1", say=f"Still too many zeros. nums[{l}] is a 1; dropping it doesn't free a flip, keep shrinking.",
                       pointers={"nums": {"l": l, "r": r}}, marks={"nums": {l: "skip"}}, vars={"zeros": zeros, "best": best})
            l += 1
        best = max(best, r - l + 1)
        v.step(at="best = max(best, r - l + 1)", say=f"Window [{l}..{r}] has {zeros} zero(s) ≤ {k}: after flipping them it's {r - l + 1} ones. best = {best}.",
               pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]}, vars={"zeros": zeros, "best": best})
    v.step(at="return best", say=f"The longest run of 1s after at most {k} flips has length {best}.", vars={"best": best})
    return best
