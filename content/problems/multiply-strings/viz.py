def visualize(v, num1, num2):
    A, B, P = "num1", "num2", "prod"
    v.array(A, num1)
    v.array(B, num2)
    if num1 == "0" or num2 == "0":
        v.step(at='return "0"', say="One factor is 0, so the product is 0.")
        return "0"
    prod = [0] * (len(num1) + len(num2))
    v.array(P, prod)
    v.step(at="prod = [0] * (len(num1) + len(num2))  # the product has at most this many digits",
           say=f"A {len(num1)}-digit number times a {len(num2)}-digit number has at most {len(prod)} digits. "
               "Digit i of num1 times digit j of num2 lands at position i + j + 1, carrying into i + j.")
    for i in range(len(num1) - 1, -1, -1):
        for j in range(len(num2) - 1, -1, -1):
            a, b = int(num1[i]), int(num2[j])
            before = prod[i + j + 1]
            total = before + a * b
            prod[i + j + 1] = total % 10
            prod[i + j] += total // 10
            v.step(at="prod[i + j] += total // 10  # carry into the position on its left",
                   say=f"{a} × {b} = {a * b}, plus the {before} already at position {i + j + 1}, is {total}: keep "
                       f"{total % 10} there and carry {total // 10} to position {i + j}.",
                   pointers={A: {"i": i}, B: {"j": j}}, marks={P: {i + j + 1: "insert", i + j: "active"}})
    start = 0
    while prod[start] == 0:
        start += 1
    out = "".join(map(str, prod[start:]))
    v.step(at='return "".join(map(str, prod[start:]))', say=("Drop the leading 0: " if start else "No leading zero: ")
           + f"{num1} × {num2} = {out}.", marks={P: {k: "done" for k in range(start, len(prod))}})
    return out
