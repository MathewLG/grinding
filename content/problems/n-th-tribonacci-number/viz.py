def visualize(v, n):
    T = "T[i]"
    vals = [0, 1, 1][: n + 1]
    v.dp(T, vals)
    if n < 3:
        v.step(at="return [0, 1, 1][n]", say=f"T(0) = 0, T(1) = 1, T(2) = 1 are given: T({n}) = {vals[n]}.", marks={T: {n: "match"}})
        return vals[n]
    a, b, c = 0, 1, 1
    v.step(at="a, b, c = 0, 1, 1", say="Each value is the sum of the three before it, so only the last three need to be kept: "
           "a, b, c = T(0), T(1), T(2).", vars={"a": a, "b": b, "c": c})
    for i in range(3, n + 1):
        a, b, c = b, c, a + b + c
        vals.append(c)
        v.step(at="a, b, c = b, c, a + b + c", say=f"T({i}) = T({i - 3}) + T({i - 2}) + T({i - 1}) = {vals[i - 3]} + "
               f"{vals[i - 2]} + {vals[i - 1]} = {c}. Slide the window: drop T({i - 3}).",
               vars={"a": a, "b": b, "c": c}, marks={T: {i: "insert"}}, deps={T: {i: [i - 3, i - 2, i - 1]}})
    v.step(at="return c", say=f"T({n}) = {c}.", marks={T: {n: "match"}}, vars={"a": a, "b": b, "c": c})
    return c
