def visualize(v, nums):
    v.array("nums", nums)
    lo, mid, hi = 0, 0, len(nums) - 1
    names = {0: "red (0)", 1: "white (1)", 2: "blue (2)"}

    def marks():
        m = {k: "done" for k in range(lo)}
        m.update({k: "done" for k in range(hi + 1, len(nums))})
        return {"nums": m}

    v.step(at="lo, mid, hi = 0, 0, len(nums) - 1",
           say="Three zones: [0, lo) holds 0s, [lo, mid) holds 1s, (hi, end] holds 2s. Everything in [mid, hi] is still unchecked.",
           pointers={"nums": {"lo": lo, "mid": mid, "hi": hi}})
    while mid <= hi:
        p = {"nums": {"lo": lo, "mid": mid, "hi": hi}}
        x = nums[mid]
        if x == 0:
            v.step(at="nums[lo], nums[mid] = nums[mid], nums[lo]",
                   say=f"nums[{mid}] is {names[0]}: swap it to the end of the 0-zone (index {lo}). What comes back from lo is a 1 (or itself), already checked, so both lo and mid advance.",
                   pointers=p, ranges={"nums": [mid, hi]}, marks={"nums": {**marks()["nums"], mid: "active", lo: "insert"}}, vars={"lo": lo, "mid": mid, "hi": hi})
            nums[lo], nums[mid] = nums[mid], nums[lo]
            lo += 1
            mid += 1
        elif x == 2:
            v.step(at="nums[mid], nums[hi] = nums[hi], nums[mid]",
                   say=f"nums[{mid}] is {names[2]}: swap it to index {hi}, the front of the 2-zone. The value coming back from hi = {nums[hi]} hasn't been checked yet, so mid stays.",
                   pointers=p, ranges={"nums": [mid, hi]}, marks={"nums": {**marks()["nums"], mid: "active", hi: "insert"}}, vars={"lo": lo, "mid": mid, "hi": hi})
            nums[mid], nums[hi] = nums[hi], nums[mid]
            hi -= 1
        else:
            v.step(at="mid += 1  # a 1 stays in the middle",
                   say=f"nums[{mid}] is {names[1]}: it already belongs right after the 0s. Just move mid on.",
                   pointers=p, ranges={"nums": [mid, hi]}, marks={"nums": {**marks()["nums"], mid: "skip"}}, vars={"lo": lo, "mid": mid, "hi": hi})
            mid += 1
    v.step(at="while mid <= hi:", say=f"mid passed hi: nothing is unchecked. Sorted in one pass: {nums}.",
           marks={"nums": {k: "done" for k in range(len(nums))}})
    return nums
