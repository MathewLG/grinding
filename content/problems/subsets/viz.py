class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], False


def _lbl(path):
    return "[" + ",".join(map(str, path)) + "]"


def visualize(v, nums):
    v.array("nums", nums)
    path = []
    v.array("path", path)
    out = []
    v.array("out", out)
    root = _Call("[]")
    v.calls("calls (label = path)", root)
    C = "calls (label = path)"
    v.step(at="backtrack(0)", say=f"Each element is either in a subset or not: {len(nums)} yes/no decisions, so "
           f"2^{len(nums)} = {2 ** len(nums)} subsets. Walk the decisions as a tree, one level per element.",
           pointers={C: {"call": root}})

    def bt(i, node):
        if i == len(nums):
            out.append(path[:])
            node.ok = True
            v.step(at="out.append(path[:])", say=f"Every element is decided: record {_lbl(path)} (a copy, because path will keep changing).",
                   pointers={C: {"call": node}}, marks={"out": {len(out) - 1: "insert"}})
            return
        path.append(nums[i])
        kid = _Call(_lbl(path))
        node.kids.append(kid)
        v.step(at="path.append(nums[i])", say=f"Decide nums[{i}] = {nums[i]}: first take it. path = {_lbl(path)}.",
               pointers={C: {"call": kid}, "nums": {"i": i}}, marks={"path": {len(path) - 1: "push"}})
        bt(i + 1, kid)
        path.pop()
        kid2 = _Call(_lbl(path))
        node.kids.append(kid2)
        v.step(at="backtrack(i + 1)  # choice 2", say=f"Undo: pop {nums[i]} so path is {_lbl(path)} again, then decide the rest without it.",
               pointers={C: {"call": kid2}, "nums": {"i": i}})
        bt(i + 1, kid2)

    bt(0, root)
    v.step(at="return out", say=f"All {len(out)} subsets are recorded, one per leaf of the tree.",
           marks={"out": {j: "done" for j in range(len(out))}})
    return out
