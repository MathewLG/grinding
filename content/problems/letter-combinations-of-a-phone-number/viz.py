class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], False


def visualize(v, digits):
    keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
    v.array("digits", list(digits))
    out = []
    v.array("out", out)
    if not digits:
        v.step(at="return []  # no digits", say="No digits were pressed, so there is no combination at all (not even an empty one).")
        return out
    root = _Call('""')
    C = "calls (letters so far)"
    v.calls(C, root)
    path = []
    total = 1
    for d in digits:
        total *= len(keys[d])
    v.step(at="backtrack(0)", say=f"Pick one letter for each digit, left to right: "
           f"{' × '.join(str(len(keys[d])) for d in digits)} = {total} combinations.", pointers={C: {"call": root}})
    budget = [110]

    def bt(i, node):
        if i == len(digits):
            out.append("".join(path))
            node.ok = True
            if budget[0] > 0:
                budget[0] -= 1
                v.step(at='out.append("".join(path))', say=f"Every digit has a letter: record '{''.join(path)}'.",
                       pointers={C: {"call": node}}, marks={"out": {len(out) - 1: "insert"}})
            return
        for ch in keys[digits[i]]:
            path.append(ch)
            kid = _Call("".join(path))
            node.kids.append(kid)
            if budget[0] > 0:
                budget[0] -= 1
                v.step(at="path.append(ch)", say=f"Digit {digits[i]} can be {', '.join(keys[digits[i]])}. Try '{ch}'.",
                       pointers={C: {"call": kid}, "digits": {"i": i}})
            bt(i + 1, kid)
            path.pop()

    bt(0, root)
    v.step(at="return out", say=f"All {len(out)} combinations.", marks={"out": {j: "done" for j in range(len(out))}})
    return out
