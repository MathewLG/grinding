class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], False


def visualize(v, s):
    v.array("s", list(s))
    path = []
    v.array("path", path)
    out = []
    v.array("out", out)
    root = _Call("|" + s)
    C = "calls (pieces | rest)"
    v.calls(C, root)
    v.step(at="backtrack(0)", say="Choose the first piece: any prefix that is a palindrome. Then split the rest the same way. "
           "Each call's label shows the pieces cut so far, then | and what's left.", pointers={C: {"call": root}})
    budget = [120]

    def step(**kw):
        if budget[0] > 0:
            budget[0] -= 1
            v.step(**kw)

    def bt(start, node):
        if start == len(s):
            out.append(path[:])
            node.ok = True
            step(at="out.append(path[:])", say=f"Nothing left: {' | '.join(path)} is a split into palindromes. Record it.",
                 pointers={C: {"call": node}}, marks={"out": {len(out) - 1: "insert"}})
            return
        for end in range(start + 1, len(s) + 1):
            piece = s[start:end]
            rng = {"s": [start, end - 1]}
            if piece != piece[::-1]:
                step(at="if piece == piece[::-1]:", say=f"'{piece}' reads '{piece[::-1]}' backwards: not a palindrome, so it can't be a piece.",
                     pointers={C: {"call": node}}, ranges=rng, marks={"s": {start: "miss", end - 1: "miss"}})
                continue
            path.append(piece)
            kid = _Call(",".join(path) + "|" + s[end:])
            node.kids.append(kid)
            step(at="backtrack(end)  # split what's left", say=f"'{piece}' is a palindrome: cut it off and split '{s[end:]}'." if end < len(s)
                 else f"'{piece}' is a palindrome and reaches the end.", pointers={C: {"call": kid}}, ranges=rng,
                 marks={"path": {len(path) - 1: "push"}})
            bt(end, kid)
            path.pop()

    bt(0, root)
    v.step(at="return out", say=f"{len(out)} way(s) to split '{s}'.", marks={"out": {j: "done" for j in range(len(out))}})
    return out
