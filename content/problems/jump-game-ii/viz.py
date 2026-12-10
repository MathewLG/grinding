def visualize(v, nums):
    N = "nums"
    v.array(N, nums)
    jumps = 0
    start = end = far = 0
    v.step(at="end = far = 0", say="With 0 jumps we can only be on index 0, so the current level is [0, 0].",
           ranges={N: [0, 0]}, vars={"jumps": 0, "end": 0, "far": 0})
    for i in range(len(nums) - 1):
        old = far
        far = max(far, i + nums[i])
        say = (f"From index {i} one more jump reaches up to {i + nums[i]}"
               + (f", so far = {far}." if far > old else f"; far stays {far}."))
        v.step(at="far = max(far, i + nums[i])", say=say, pointers={N: {"i": i}}, ranges={N: [start, end]},
               marks={N: {i: "active"}}, vars={"jumps": jumps, "end": end, "far": far})
        if i == end:
            jumps += 1
            start, end = end + 1, far
            v.step(at="end = far  # the next jump can land anywhere up to far",
                   say=f"Index {i} closes the level reachable with {jumps - 1} jump" + ("" if jumps == 2 else "s")
                       + f". Jump number {jumps} can land anywhere in [{start}, {min(end, len(nums) - 1)}].",
                   pointers={N: {"i": i}}, ranges={N: [start, min(end, len(nums) - 1)]},
                   vars={"jumps": jumps, "end": end, "far": far})
    v.step(at="return jumps", say=f"The last index {len(nums) - 1} lies in the level for {jumps} jump"
           + ("" if jumps == 1 else "s") + f", so {jumps} is the fewest.",
           marks={N: {len(nums) - 1: "match"}}, vars={"jumps": jumps})
    return jumps
