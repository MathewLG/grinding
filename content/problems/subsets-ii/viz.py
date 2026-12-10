class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], True


def _lbl(path):
    return "[" + ",".join(map(str, path)) + "]"


def visualize(v, nums):
    nums = sorted(nums)
    K = "nums (sorted)"
    v.array(K, nums)
    path = []
    v.array("path", path)
    out = []
    v.array("out", out)
    root = _Call("[]")
    C = "calls (every node is a subset)"
    v.calls(C, root)
    v.step(at="nums = sorted(nums)", say="Sort so equal values sit together. Here every call's path is itself a subset: record it, "
           "then extend it with one later value at a time.", pointers={C: {"call": root}})
    budget = [120]

    def step(**kw):
        if budget[0] > 0:
            budget[0] -= 1
            v.step(**kw)

    def bt(start, node):
        out.append(path[:])
        step(at="out.append(path[:])  # every path", say=f"Record {_lbl(path)}.", pointers={C: {"call": node}},
             marks={"out": {len(out) - 1: "insert"}})
        for j in range(start, len(nums)):
            if j > start and nums[j] == nums[j - 1]:
                step(at="continue  # this value was already tried", say=f"nums[{j}] = {nums[j]} equals the value just tried at this "
                     f"position; extending {_lbl(path)} with it again would repeat the same subsets. Skip.",
                     pointers={C: {"call": node}, K: {"j": j}}, marks={K: {j: "skip"}})
                continue
            path.append(nums[j])
            kid = _Call(_lbl(path))
            node.kids.append(kid)
            step(at="path.append(nums[j])", say=f"Extend with nums[{j}] = {nums[j]}: path = {_lbl(path)}.",
                 pointers={C: {"call": kid}, K: {"j": j}}, marks={"path": {len(path) - 1: "push"}})
            bt(j + 1, kid)
            path.pop()

    bt(0, root)
    v.step(at="return out", say=f"{len(out)} distinct subsets.", marks={"out": {j: "done" for j in range(len(out))}})
    return out
