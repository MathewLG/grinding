def visualize(v, a, b):
    v.array("a", list(a))
    v.array("b", list(b))
    out = []
    v.array("out (right to left)", out)
    i, j = len(a) - 1, len(b) - 1
    carry = 0
    v.step(at="i, j = len(a) - 1, len(b) - 1", say="Add like on paper: start at the rightmost digits, which line up even "
           "when the strings have different lengths, and carry into the next column.", vars={"carry": 0})
    budget = [60]
    while i >= 0 or j >= 0 or carry:
        total = carry
        parts = [f"carry {carry}"]
        pa, pb = i, j
        if i >= 0:
            total += int(a[i])
            parts.append(f"a[{i}] = {a[i]}")
            i -= 1
        if j >= 0:
            total += int(b[j])
            parts.append(f"b[{j}] = {b[j]}")
            j -= 1
        out.append(str(total % 2))
        carry = total // 2
        if budget[0] > 0:
            budget[0] -= 1
            ptr = {}
            if pa >= 0:
                ptr["a"] = {"i": pa}
            if pb >= 0:
                ptr["b"] = {"j": pb}
            v.step(at="out.append(str(total % 2))", say=" + ".join(parts) + f" = {total}: write {total % 2}, carry {carry}.",
                   pointers=ptr, marks={"out (right to left)": {len(out) - 1: "push"}}, vars={"carry": carry})
    ans = "".join(reversed(out))
    v.step(at='return "".join(reversed(out))', say=f"The digits came out right to left; reversed, the sum is {ans}.", vars={"carry": carry})
    return ans
