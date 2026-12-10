def visualize(v, nums):
    N = "nums"
    v.array(N, nums)
    acc = 0
    w = max(4, max(abs(x) for x in nums).bit_length() + 1)

    def b(x):
        return format(x & ((1 << w) - 1), f"0{w}b")

    B, rows, labels = "acc ^ x, column by column", [0], ["acc"]
    v.bits(B, rows, labels=labels, width=w)
    v.step(at="acc = 0", say="XOR every number into acc. x ^ x = 0 and x ^ 0 = x, and the order doesn't matter, so "
           "each pair cancels out wherever its two copies are.", vars={"acc": 0})
    for i, x in enumerate(nums):
        old = acc
        acc ^= x
        rows[:], labels[:] = [old, x, acc], ["acc", f"x = nums[{i}]", "acc ^ x"]
        v.step(at="acc ^= x  # pairs cancel (x ^ x = 0), and order doesn't matter, so only the single one survives",
               say=f"acc = {old} ^ {x}: {b(old)} ^ {b(x)} = {b(acc)}, which is {acc}.", pointers={N: {"i": i}},
               marks={N: {i: "active"}, B: {2: "insert"}}, vars={"acc": acc})
    rows[:], labels[:] = [acc], ["acc"]
    v.step(at="return acc", say=f"Every pair cancelled; {acc} appears once.",
           marks={N: {i: "match" for i, x in enumerate(nums) if x == acc}}, vars={"acc": acc})
    return acc
