def visualize(v, nums):
    N = "nums"
    v.array(N, nums)
    best = cur = nums[0]
    start = bs = be = 0
    v.step(at="best = cur = nums[0]", say=f"The best subarray ending at index 0 is just [{nums[0]}], so cur = best = {nums[0]}.",
           pointers={N: {"i": 0}}, ranges={N: [0, 0]}, vars={"cur": cur, "best": best})
    for i in range(1, len(nums)):
        x = nums[i]
        px = f"({x})" if x < 0 else f"{x}"
        if cur + x >= x:
            why = (f"cur {cur} ≥ 0, so carrying the run helps: cur = {cur} + {px} = {cur + x}." if cur >= 0 else
                   f"cur {cur} is negative but {cur} + {px} = {cur + x} still ties or beats {x} alone.")
            cur = cur + x
        else:
            why = f"cur {cur} is negative, so the run only drags {x} down: start fresh at index {i}, cur = {x}."
            cur = x
            start = i
        new_best = cur > best
        if new_best:
            best, bs, be = cur, start, i
        v.step(at="cur = max(x, cur + x)", say=why + (f" That beats the old best, so best = {best}." if new_best else
               f" best stays {best}."), pointers={N: {"i": i}}, ranges={N: [start, i]},
               marks={N: {i: "active"}}, vars={"cur": cur, "best": best})
    v.step(at="return best", say=f"The largest sum is {best}, from index {bs} to {be}.", ranges={N: [bs, be]},
           marks={N: {k: "match" for k in range(bs, be + 1)}}, vars={"best": best})
    return best
