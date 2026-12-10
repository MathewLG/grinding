def visualize(v, nums):
    v.array("nums", nums)
    ones = twos = 0
    width = max(4, max(abs(x) for x in nums).bit_length() + 1)
    B = "bits"
    v.bits(B, lambda: [x_now[0], ones, twos], labels=["x", "ones", "twos"], width=width)
    x_now = [0]
    v.step(at="ones = twos = 0", say="Count, for every bit position separately, how many numbers had that bit set, modulo 3. "
           "A count of 1 is stored in ones, a count of 2 in twos; a third hit clears both. Bits of numbers that appear "
           "three times end at 0; the single number's bits end in ones.")
    budget = [60]
    for k, x in enumerate(nums):
        x_now[0] = x
        ones = (ones ^ x) & ~twos
        twos = (twos ^ x) & ~ones
        if budget[0] > 0:
            budget[0] -= 1
            v.step(at="twos = (twos ^ x) & ~ones", say=f"Add {x}: each of its set bits moves one step 0 → once → twice → 0. "
                   f"Now ones = {ones}, twos = {twos}.", pointers={"nums": {"k": k}})
    v.step(at="return ones", say=f"Every number seen three times has cycled out. What's left in ones is the single number: {ones}.")
    return ones
