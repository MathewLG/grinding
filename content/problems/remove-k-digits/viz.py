def visualize(v, num, k):
    v.array("num", num)
    stack = v.stack("stack", [])
    v.step(at="stack = []", say=f"Build the answer left to right on a stack. The leftmost digits matter most, so whenever a smaller digit arrives, spend removals (k = {k}) to drop bigger digits before it.",
           vars={"k": k})
    for i, d in enumerate(num):
        while k and stack and stack[-1] > d:
            v.step(at="stack.pop()  # a smaller digit can move left",
                   say=f"'{d}' < '{stack[-1]}': removing '{stack[-1]}' lets '{d}' take a more significant place. k: {k} → {k - 1}.",
                   pointers={"num": {"i": i}}, marks={"stack": {len(stack) - 1: "skip"}, "num": {i: "active"}}, vars={"k": k - 1})
            stack.pop()
            k -= 1
        stack.append(d)
        v.step(at="stack.append(d)", say=f"Keep '{d}'. The stack is non-decreasing: {''.join(stack)}.",
               pointers={"num": {"i": i}}, marks={"stack": {len(stack) - 1: "push"}}, vars={"k": k})
    if k:
        v.step(at="stack = stack[:-k]  # still removals left: cut the largest tail",
               say=f"{k} removal(s) left. The stack is non-decreasing, so its last {k} digit(s) are the largest: drop them.",
               marks={"stack": {j: "skip" for j in range(len(stack) - k, len(stack))}}, vars={"k": k})
        for _ in range(k):
            stack.pop()
    res = "".join(stack).lstrip("0") or "0"
    v.step(at='return "".join(stack).lstrip("0") or "0"', say=f"Strip leading zeros (and use \"0\" if nothing is left): {res}.")
    return res
