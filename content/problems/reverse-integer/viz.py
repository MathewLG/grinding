def visualize(v, x):
    x0 = x
    sign = -1 if x < 0 else 1
    x = abs(x)
    v.step(at="x = abs(x)  # reverse the digits of the magnitude; the sign goes back on at the end",
           say=(f"{x0} is negative: reverse {x} and put the minus sign back at the end." if sign < 0 else
                f"Reverse the digits of {x}."), vars={"x": x, "out": 0})
    out = 0
    while x:
        x, d = divmod(x, 10)
        old = out
        out = out * 10 + d
        v.step(at="out = out * 10 + d  # move the last digit of x to the end of out",
               say=f"Take the last digit {d} off x (x becomes {x}) and append it: {old} × 10 + {d} = {out}.",
               vars={"x": x, "out": out})
    out *= sign
    ok = -2**31 <= out <= 2**31 - 1
    v.step(at="return out if -2**31 <= out <= 2**31 - 1 else 0  # outside the 32-bit range: return 0",
           say=(f"{out} fits in 32 bits, so the answer is {out}." if ok else
                f"{out} doesn't fit in a 32-bit signed integer (−2147483648 to 2147483647), so the answer is 0."),
           vars={"result": out if ok else 0})
    return out if ok else 0
