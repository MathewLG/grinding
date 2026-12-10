class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], False


def _lbl(path, rem):
    return "[" + ",".join(map(str, path)) + f"] {rem}"


def visualize(v, candidates, target):
    candidates = sorted(candidates)
    v.array("candidates (sorted)", candidates)
    K = "candidates (sorted)"
    path = []
    v.array("path", path)
    out = []
    v.array("out", out)
    root = _Call(_lbl(path, target))
    C = "calls (path, remaining)"
    v.calls(C, root)
    v.step(at="candidates = sorted(candidates)", say=f"Sort the candidates so that, once one is bigger than what's left, "
           f"all later ones are too. Each call picks the next value from index start on; picking the same index again "
           f"allows reuse, and never going back to smaller indices avoids listing one combination in several orders.",
           pointers={C: {"call": root}}, vars={"remaining": target})
    budget = [120]

    def step(**kw):
        if budget[0] > 0:
            budget[0] -= 1
            v.step(**kw)

    def bt(start, rem, node):
        if rem == 0:
            out.append(path[:])
            node.ok = True
            step(at="out.append(path[:])", say=f"Nothing left to reach: {' + '.join(map(str, path))} = {target}. Record it.",
                 pointers={C: {"call": node}}, marks={"out": {len(out) - 1: "insert"}}, vars={"remaining": rem})
            return
        for j in range(start, len(candidates)):
            c = candidates[j]
            if c > rem:
                step(at="break  # sorted", say=f"{c} > remaining {rem}, and every later candidate is even bigger: stop this loop.",
                     pointers={C: {"call": node}, K: {"j": j}}, marks={K: {j: "miss"}}, vars={"remaining": rem})
                break
            path.append(c)
            kid = _Call(_lbl(path, rem - c))
            node.kids.append(kid)
            step(at="backtrack(j, remaining - c)", say=f"Take {c} (index {j}); {rem} − {c} = {rem - c} left. Recurse from index {j}, "
                 f"so {c} may be taken again.", pointers={C: {"call": kid}, K: {"j": j}}, marks={"path": {len(path) - 1: "push"}},
                 vars={"remaining": rem - c})
            bt(j, rem - c, kid)
            path.pop()

    bt(0, target, root)
    v.step(at="return out", say=(f"{len(out)} combination(s) sum to {target}." if out else f"No combination sums to {target}."),
           marks={"out": {j: "done" for j in range(len(out))}})
    return out
