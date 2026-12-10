from bisect import bisect_left


def visualize(v, nums):
    v.array("nums", nums)
    tails = []
    T = "tails[k] (smallest end of a length-(k + 1) subsequence)"
    v.array(T, tails)
    v.step(at="tails = []", say="tails[k] will hold the smallest number that ends an increasing subsequence of length "
           "k + 1. Small endings are better: more numbers can follow them.")
    for i, x in enumerate(nums):
        k = bisect_left(tails, x)
        if k == len(tails):
            tails.append(x)
            say = (f"{x} is bigger than every tail, so it extends the longest subsequence: length {len(tails)} now "
                   f"ends at {x}." if k else f"{x} starts the first subsequence, of length 1.")
            mk = "push"
        else:
            old = tails[k]
            tails[k] = x
            say = (f"{x} can't extend the longest, but binary search finds tails[{k}] = {old} ≥ {x}: a subsequence of "
                   f"length {k + 1} can end at {x} instead of {old}. Same length, smaller ending.")
            mk = "insert"
        v.step(at="k = bisect_left(tails, x)", say=say, pointers={"nums": {"x": i}},
               marks={T: {k: mk}, "nums": {i: "active"}}, vars={"length": len(tails)})
    v.step(at="return len(tails)", say=f"tails has {len(tails)} entries, so the longest strictly increasing "
           f"subsequence has length {len(tails)}. (tails itself isn't necessarily such a subsequence.)",
           vars={"length": len(tails)})
    return len(tails)
