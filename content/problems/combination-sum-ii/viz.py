class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], False


def _lbl(path, rem):
    return "[" + ",".join(map(str, path)) + f"] {rem}"


def visualize(v, candidates, target):
    candidates = sorted(candidates)
    K = "candidates (sorted)"
    v.array(K, candidates)
    path = []
    v.array("path", path)
    out = []
    v.array("out", out)
    root = _Call(_lbl(path, target))
    C = "calls (path, remaining)"
    v.calls(C, root)
    v.step(at="candidates = sorted(candidates)", say="Sort so equal values sit next to each other. Each index may be used once; "
           "and at any one position of the combination, each distinct value is tried only once.",
           pointers={C: {"call": root}}, vars={"remaining": target})
    budget = [130]

    def step(**kw):
        if budget[0] > 0:
            budget[0] -= 1
            v.step(**kw)

    def bt(start, rem, node):
        if rem == 0:
            out.append(path[:])
            node.ok = True
            step(at="out.append(path[:])", say=f"{' + '.join(map(str, path))} = {target}: record it.",
                 pointers={C: {"call": node}}, marks={"out": {len(out) - 1: "insert"}}, vars={"remaining": rem})
            return
        for j in range(start, len(candidates)):
            c = candidates[j]
            if j > start and c == candidates[j - 1]:
                step(at="continue  # this value was already tried", say=f"candidates[{j}] = {c} equals the value just tried at this "
                     f"position. Choosing it here would rebuild the same combinations: skip it.",
                     pointers={C: {"call": node}, K: {"j": j}}, marks={K: {j: "skip"}}, vars={"remaining": rem})
                continue
            if c > rem:
                step(at="break  # sorted", say=f"{c} > {rem}: this and every later candidate are too big.",
                     pointers={C: {"call": node}, K: {"j": j}}, marks={K: {j: "miss"}}, vars={"remaining": rem})
                break
            path.append(c)
            kid = _Call(_lbl(path, rem - c))
            node.kids.append(kid)
            step(at="backtrack(j + 1, remaining - c)", say=f"Take candidates[{j}] = {c}; {rem - c} left. Continue from index {j + 1}: "
                 "this copy can't be used twice.", pointers={C: {"call": kid}, K: {"j": j}},
                 marks={"path": {len(path) - 1: "push"}}, vars={"remaining": rem - c})
            bt(j + 1, rem - c, kid)
            path.pop()

    bt(0, target, root)
    v.step(at="return out", say=(f"{len(out)} distinct combination(s)." if out else "No combination works."),
           marks={"out": {j: "done" for j in range(len(out))}})
    return out
