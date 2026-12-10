def visualize(v, n):
    B = "bits[i]"
    bits = [0] * (n + 1)
    v.array(B, bits)
    v.step(at="bits = [0] * (n + 1)", say="bits[0] = 0. Every other i is i // 2 shifted left, plus its last bit, so its "
           "count comes from a number we've already done.")
    for i in range(1, n + 1):
        bits[i] = bits[i >> 1] + (i & 1)
        v.step(at="bits[i] = bits[i >> 1] + (i & 1)  # i has the bits of i // 2 (already known) plus its own last bit",
               say=f"{i} = {format(i, 'b')}: drop the last bit to get {i >> 1} = {format(i >> 1, 'b') if i > 1 else '0'} "
                   f"with {bits[i >> 1]} one" + ("" if bits[i >> 1] == 1 else "s") + f", plus last bit {i & 1}: "
                   f"bits[{i}] = {bits[i]}.", pointers={B: {"i": i, "i>>1": i >> 1}}, marks={B: {i: "insert"}})
    v.step(at="return bits", say=f"All {n + 1} counts in one pass, each in O(1).")
    return bits
