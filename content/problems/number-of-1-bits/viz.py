def visualize(v, n):
    width = max(8, n.bit_length())

    def bits(x):
        return list(format(x, f"0{width}b"))

    B = "n in binary"
    rows, labels = [n], ["n"]
    v.bits(B, rows, labels=labels, width=width)
    count = 0
    v.step(at="count = 0", say=f"n = {n} = {format(n, 'b')} in binary. Instead of testing all 32 positions, clear one 1 "
           "per round until n is 0.", vars={"n": n, "count": 0})
    while n:
        low = (n & -n).bit_length() - 1
        before = n
        n &= n - 1
        count += 1
        rows[:], labels[:] = [before, before - 1, n], ["n", "n − 1", "n & (n − 1)"]
        v.step(at="n &= n - 1  # n - 1 flips the lowest 1 and the 0s below it, so the AND clears exactly that 1",
               say=f"{format(before, 'b')} − 1 = {format(before - 1, 'b').zfill(before.bit_length())}. AND-ing them "
                   f"clears the lowest 1 (bit {low}): one more bit counted, count = {count}.",
               marks={B: {(2, low): "skip", (0, low): "active"}}, pointers={B: {"lowest 1": low}},
               vars={"n": n, "count": count})
    rows[:], labels[:] = [n], ["n"]
    v.step(at="return count", say=f"n is 0: " + ("1 bit was" if count == 1 else f"{count} bits were") + " set. The "
           "loop ran once per 1, not once per position.", vars={"count": count})
    return count
