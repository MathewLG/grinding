def visualize(v, a, b):
    mask = 0xFFFFFFFF
    a0, b0 = a, b
    a, b = a & mask, b & mask
    w = max(8, (a | b).bit_length() + 1) if a0 >= 0 and b0 >= 0 else 32

    def bits(x):
        return format(x & ((1 << w) - 1), f"0{w}b")

    B, rows, labels = "columns", [a, b], ["a", "b"]
    v.bits(B, rows, labels=labels, width=w)
    v.step(at="a, b = a & mask, b & mask", say=f"Work on 32-bit patterns: a = {bits(a)}, b = {bits(b)}"
           + (" (negative numbers become their two's-complement pattern)" if a0 < 0 or b0 < 0 else "") + ".",
           vars={"a": bits(a), "b": bits(b)})
    while b:
        s, c = (a ^ b) & mask, ((a & b) << 1) & mask
        rows[:], labels[:] = [a, b, s, a & b, c], ["a", "b", "a ^ b (sum)", "a & b", "carry << 1"]
        v.step(at="a, b = (a ^ b) & mask, ((a & b) << 1) & mask  # XOR adds without carrying; AND shifted left is the carry",
               say=f"a ^ b = {bits(s)} adds each column ignoring carries. a & b = {bits(a & b)} marks columns where both "
                   f"are 1; shifted left, " + (f"{bits(c)} is the carry to add next." if c or not (a & b) else
                   "the carry falls off bit 31 and the mask drops it, just like a 32-bit machine."), vars={"a": bits(s), "b": bits(c)})
        a, b = s, c
    result = a if a <= 0x7FFFFFFF else ~(a ^ mask)
    rows[:], labels[:] = [a, b], ["a", "b"]
    v.step(at="return a if a <= 0x7FFFFFFF else ~(a ^ mask)  # top bit set means negative: convert back",
           say=f"No carry left. " + (f"The top bit is set, so the pattern means {result}." if a > 0x7FFFFFFF else
           f"The result is {result}.") + f" {a0} + {b0} = {result}.", vars={"result": result})
    return result
