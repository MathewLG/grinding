def visualize(v, x, n):
    x0, n0 = x, n
    if n < 0:
        x, n = 1 / x, -n
        v.step(at="x, n = 1 / x, -n  # x to the -n is (1 / x) to the n", say=f"The exponent is negative: x^{n0} = "
               f"(1 / {x0})^{n}, so work with base {x:g} and exponent {n}.", vars={"x": round(x, 6), "n": n})
    B = f"bits of {n} (lowest first)"
    bits = [int(b) for b in bin(n)[2:][::-1]] if n else []
    v.array(B, bits)
    result = 1.0
    v.step(at="result = 1.0", say=f"{n} in binary is {bin(n)[2:] if n else '0'}. x^{n} is the product of x^(2^k) for "
           "every set bit k, so we square x once per bit and multiply in the powers whose bit is set.",
           vars={"result": result, "x": round(x, 6)})
    k = 0
    while n:
        power = 2 ** k
        if n & 1:
            result *= x
            say = f"Bit {k} is 1: multiply result by x^{power} = {x:.6g}. result = {result:.6g}."
        else:
            say = f"Bit {k} is 0: x^{power} isn't part of the product."
        x *= x
        n >>= 1
        v.step(at="x *= x  # x, x², x⁴, x⁸, …: one squaring per bit", say=say + f" Square: x^{2 * power} = {x:.6g}.",
               pointers={B: {"k": k}}, marks={B: {k: "hit" if bits[k] else "skip"}},
               vars={"result": round(result, 6), "x": round(x, 6)})
        k += 1
    v.step(at="return result", say=f"{len(bits)} squarings instead of {abs(n0)} multiplications: {x0}^{n0} = "
           f"{result:.6g}.", vars={"result": round(result, 6)})
    return result
