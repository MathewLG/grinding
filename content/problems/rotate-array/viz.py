def visualize(v, nums, k):
    v.array("nums", nums)
    n = len(nums)
    k0 = k
    k %= n
    v.step(at="k %= n", say=(f"Rotating {n} values by {k0} is the same as rotating by {k0} mod {n} = {k}." if k0 != k
                             else f"Rotate right by k = {k}: the last {k} values must move to the front."), vars={"k": k})

    def rev(l, r, at, say):
        v.step(at=at, say=say, ranges={"nums": [l, r]} if l <= r else None, vars={"k": k})
        a, b = l, r
        while a < b:
            nums[a], nums[b] = nums[b], nums[a]
            a += 1
            b -= 1
        v.step(at="nums[l], nums[r] = nums[r], nums[l]", say=f"After reversing [{l}..{r}]: {nums}.",
               marks={"nums": {i: "done" for i in range(max(0, l), r + 1)}})

    rev(0, n - 1, "reverse(0, n - 1)  # the last k values move to the front, backwards",
        f"Reverse everything. The last {k} values land at the front, but in backwards order.")
    rev(0, k - 1, "reverse(0, k - 1)  # fix the order of the first k",
        f"Reverse the first {k} values to put them back in their original order." if k else "k is 0: the first block is empty.")
    rev(k, n - 1, "reverse(k, n - 1)  # fix the order of the rest",
        f"Reverse the remaining {n - k} values too. Done: {n} swaps at most, O(1) extra space.")
    return nums
