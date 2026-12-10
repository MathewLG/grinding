def visualize(v, n):
    N, O = "n (32 bits)", "out"
    nb = list(format(n, "032b"))
    ob = []
    v.array(N, nb)
    v.array(O, ob)
    out = 0
    v.step(at="out = 0", say=f"n = {n}. Take bits off the right end of n and append them to the right end of out: the "
           "first bit taken ends up leftmost after 32 shifts.")
    for k in range(32):
        bit = n & 1
        out = (out << 1) | bit
        n >>= 1
        ob.append(str(bit))
        nb[:] = list(format(n, "032b"))
        v.step(at="out = (out << 1) | (n & 1)  # append n's lowest bit to the end of out",
               say=f"Step {k + 1}: n's lowest bit is {bit}. Shift out left and append it."
               + (" n is 0 now, but its leading zeros still have to be placed." if n == 0 and k < 31 and bit else ""),
               marks={O: {len(ob) - 1: "insert" if bit else "skip"}}, vars={"out": out})
    v.step(at="return out", say=f"After all 32 steps, the bit that was at position k sits at position 31 − k: out = {out}.",
           vars={"out": out})
    return out
