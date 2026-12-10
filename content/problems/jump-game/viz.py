def visualize(v, nums):
    N = "nums"
    v.array(N, nums)
    reach = 0
    v.step(at="reach = 0", say="We start on index 0, so for now the farthest index we can stand on is 0.",
           ranges={N: [0, 0]}, vars={"reach": 0})
    for i, step in enumerate(nums):
        if i > reach:
            v.step(at="return False  # a gap: no earlier index can jump this far",
                   say=f"Index {i} is past reach = {reach}. Every index we could stand on jumps at most to {reach}, "
                       f"so we're stuck: the end can't be reached.",
                   pointers={N: {"i": i}}, ranges={N: [0, reach]}, marks={N: {i: "miss"}}, vars={"reach": reach})
            return False
        old = reach
        reach = max(reach, i + step)
        say = (f"Index {i} is within reach. Jumping up to {step} from here lands as far as {i + step}"
               + (f", farther than {old}: reach = {reach}." if reach > old else f", no farther than {old}: reach stays {reach}."))
        v.step(at="reach = max(reach, i + step)", say=say, pointers={N: {"i": i}},
               ranges={N: [0, min(reach, len(nums) - 1)]}, marks={N: {i: "active"}}, vars={"reach": reach})
    v.step(at="return True", say=f"Every index, including the last one ({len(nums) - 1}), was within reach.",
           ranges={N: [0, len(nums) - 1]}, marks={N: {len(nums) - 1: "match"}}, vars={"reach": reach})
    return True
