def visualize(v, nums):
    N = "nums"
    v.array(N, nums)
    n = len(nums)
    acc = n
    v.step(at="acc = len(nums)  # n is never an index, so start with it", say=f"XOR together every index 0..{n - 1}, "
           f"every value, and {n}. Each number from 0 to {n} appears twice except the missing one, and pairs cancel.",
           vars={"acc": acc})
    for i, x in enumerate(nums):
        old = acc
        acc ^= i ^ x
        v.step(at="acc ^= i ^ x  # each number in 0..n shows up twice (as an index and as a value) except the missing one",
               say=f"Fold in index {i} and value {x}: {old} ^ {i} ^ {x} = {acc}.", pointers={N: {"i": i}},
               marks={N: {i: "active"}}, vars={"acc": acc})
    v.step(at="return acc", say=f"Everything paired off except {acc}, so {acc} is missing.", vars={"acc": acc})
    return acc
