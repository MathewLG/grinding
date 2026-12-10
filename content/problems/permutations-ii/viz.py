class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], False


def _lbl(path):
    return "[" + ",".join(map(str, path)) + "]"


def visualize(v, nums):
    nums = sorted(nums)
    v.array("nums (sorted)", nums)
    used = [False] * len(nums)
    path = []
    v.array("path", path)
    out = []
    v.array("out", out)
    C = "calls (label = path)"
    root = _Call("[]")
    v.calls(C, root)
    N = "nums (sorted)"
    v.step(at="nums = sorted(nums)", say=f"Sort first: {nums}. Equal values now sit next to each other, which makes copies "
           "easy to recognize.", pointers={C: {"call": root}})

    budget = [300]  # big inputs: keep the first frames, the search still runs to the end

    def step(**kw):
        if budget[0] > 0:
            budget[0] -= 1
            v.step(**kw)

    def used_marks():
        return {j: "done" for j in range(len(nums)) if used[j]}

    def bt(node):
        if len(path) == len(nums):
            node.ok = True
            out.append(path[:])
            step(at="out.append(path[:])", say=f"All values placed: record {_lbl(path)}.",
                   pointers={C: {"call": node}}, marks={"out": {len(out) - 1: "insert"}, N: used_marks()})
            return
        for j in range(len(nums)):
            if used[j]:
                continue
            if j > 0 and nums[j] == nums[j - 1] and not used[j - 1]:
                step(at="continue  # equal copies", say=f"nums[{j}] = {nums[j]} is a copy of nums[{j - 1}], which is not in "
                       f"path. Placing this copy here would repeat orders the first copy already produces: skip it.",
                       pointers={C: {"call": node}, N: {"j": j}}, marks={N: {**used_marks(), j: "skip"}})
                continue
            used[j] = True
            path.append(nums[j])
            kid = _Call(_lbl(path))
            node.kids.append(kid)
            step(at="path.append(nums[j])", say=f"Place nums[{j}] = {nums[j]}: path = {_lbl(path)}.",
                   pointers={C: {"call": kid}, N: {"j": j}}, marks={N: used_marks(), "path": {len(path) - 1: "push"}})
            bt(kid)
            path.pop()
            used[j] = False
            step(at="used[j] = False", say=f"Undo: take {nums[j]} back out; path = {_lbl(path)}.",
                   pointers={C: {"call": node}, N: {"j": j}}, marks={N: used_marks()})

    bt(root)
    v.step(at="return out", say=f"{len(out)} distinct orders, none repeated, so no set was needed.",
           marks={"out": {i: "done" for i in range(len(out))}})
    return out
