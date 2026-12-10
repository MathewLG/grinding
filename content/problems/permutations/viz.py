class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], False


def _lbl(path):
    return "[" + ",".join(map(str, path)) + "]"


def visualize(v, nums):
    v.array("nums", nums)
    used = [False] * len(nums)
    path = []
    v.array("path", path)
    out = []
    v.array("out", out)
    root = _Call("[]")
    C = "calls (label = path)"
    v.calls(C, root)
    v.step(at="used = [False] * len(nums)", say=f"Build each order position by position. Any unused value may go next, so the "
           f"first position has {len(nums)} options, the next {max(0, len(nums) - 1)}, and so on: {len(nums)}! orders in total. "
           "used[] remembers which values are already in path.", pointers={C: {"call": root}})
    budget = [120]

    def step(**kw):
        if budget[0] > 0:
            budget[0] -= 1
            v.step(**kw)

    def bt(node):
        if len(path) == len(nums):
            out.append(path[:])
            node.ok = True
            step(at="out.append(path[:])", say=f"All {len(nums)} values are placed: record {_lbl(path)}.",
                 pointers={C: {"call": node}}, marks={"out": {len(out) - 1: "insert"}})
            return
        for j in range(len(nums)):
            if used[j]:
                continue
            used[j] = True
            path.append(nums[j])
            kid = _Call(_lbl(path))
            node.kids.append(kid)
            step(at="path.append(nums[j])", say=f"Place {nums[j]} at position {len(path) - 1}. path = {_lbl(path)}.",
                 pointers={C: {"call": kid}, "nums": {"j": j}},
                 marks={"nums": {k: "skip" for k in range(len(nums)) if used[k]}, "path": {len(path) - 1: "push"}})
            bt(kid)
            path.pop()
            used[j] = False
            step(at="used[j] = False", say=f"Back up: remove {nums[j]} and mark it unused, so it can take a later position in other orders.",
                 pointers={C: {"call": node}, "nums": {"j": j}},
                 marks={"nums": {k: "skip" for k in range(len(nums)) if used[k]}})

    bt(root)
    v.step(at="return out", say=f"{len(out)} orders, one per leaf.", marks={"out": {j: "done" for j in range(len(out))}})
    return out
