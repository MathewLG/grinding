class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], False


def _lbl(path):
    return "[" + ",".join(map(str, path)) + "]"


def visualize(v, n, k):
    path = []
    v.array("path", path)
    out = []
    v.array("out", out)
    C = "calls (label = path)"
    root = _Call("[]")
    v.calls(C, root)
    v.step(at="backtrack(1)", say=f"Choose {k} of the numbers 1..{n}. Build each combination in increasing order, so "
           f"[1,2] is made once and [2,1] never.", pointers={C: {"call": root}})

    def bt(start, node):
        if len(path) == k:
            node.ok = True
            out.append(path[:])
            v.step(at="out.append(path[:])", say=f"{k} numbers chosen: record {_lbl(path)}.",
                   pointers={C: {"call": node}}, marks={"out": {len(out) - 1: "insert"}})
            return
        need = k - len(path)
        last = n - need + 1
        if last < n:
            v.step(at="need = k - len(path)", say=f"path = {_lbl(path)} needs {need} more number(s). Starting at x > {last} "
                   f"would leave fewer than {need - 1} bigger numbers after x, so x only goes from {start} to {last}.",
                   pointers={C: {"call": node}}, vars={"start": start, "need": need, "last x": last})
        for x in range(start, last + 1):
            path.append(x)
            kid = _Call(_lbl(path))
            node.kids.append(kid)
            v.step(at="path.append(x)", say=f"Try x = {x}: path = {_lbl(path)}; the next number must be at least {x + 1}.",
                   pointers={C: {"call": kid}}, marks={"path": {len(path) - 1: "push"}}, vars={"x": x})
            bt(x + 1, kid)
            path.pop()
            v.step(at="path.pop()  # undo", say=f"Undo {x}: path is {_lbl(path)} again.", pointers={C: {"call": node}}, vars={"x": x})

    bt(1, root)
    v.step(at="return out", say=f"{len(out)} combinations, each built once in increasing order.",
           marks={"out": {j: "done" for j in range(len(out))}})
    return out
