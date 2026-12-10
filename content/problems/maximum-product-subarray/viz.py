def visualize(v, nums):
    v.array("nums", nums)
    best = hi = lo = nums[0]
    v.step(at="best = hi = lo = nums[0]", say=f"Track two products for subarrays ending at the current index: the largest "
           f"(hi) and the smallest (lo). A negative number can turn the smallest into the largest. Start at {nums[0]}.",
           pointers={"nums": {"i": 0}}, vars={"hi": hi, "lo": lo, "best": best})
    for i in range(1, len(nums)):
        x = nums[i]
        c = (x, hi * x, lo * x)
        new_hi, new_lo = max(c), min(c)
        why = ("x is negative, so the old smallest becomes the new largest" if x < 0 else
               "x is 0: every subarray ending here has product 0" if x == 0 else "x is positive")
        hi, lo = new_hi, new_lo
        old = best
        best = max(best, hi)
        v.step(at="hi, lo = max(candidates), min(candidates)", say=f"x = {x}: candidates are x alone ({c[0]}), "
               f"hi × x ({c[1]}) and lo × x ({c[2]}); {why}. hi = {hi}, lo = {lo}."
               + (f" New best {best}." if best > old else ""),
               pointers={"nums": {"i": i}}, vars={"hi": hi, "lo": lo, "best": best},
               marks={"nums": {i: "active"}})
    v.step(at="return best", say=f"The largest product of a contiguous subarray is {best}.", vars={"hi": hi, "lo": lo, "best": best})
    return best
