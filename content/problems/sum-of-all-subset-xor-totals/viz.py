class _Call:
    def __init__(self, label):
        self.label, self.kids, self.ok = label, [], False


def visualize(v, nums):
    v.array("nums", nums)
    path = []
    v.array("subset", path)
    C = "calls (label = XOR so far)"
    root = _Call("x=0")
    v.calls(C, root)
    total = [0]
    v.step(at="return backtrack(0, 0)", say=f"{len(nums)} values, each in or out: 2^{len(nums)} = {2 ** len(nums)} subsets. "
           "Walk the take/skip tree and carry the XOR of the taken values down as x.",
           pointers={C: {"call": root}}, vars={"total": 0})

    def bt(i, x, node):
        if i == len(nums):
            node.ok = True
            total[0] += x
            shown = "{" + ", ".join(map(str, path)) + "}"
            v.step(at="return x  # every element is decided", say=f"Leaf: subset {shown} has XOR total {x}. "
                   f"Running sum of leaves: {total[0]}.", pointers={C: {"call": node}}, vars={"x": x, "total": total[0]})
            return x
        path.append(nums[i])
        kid = _Call(f"x={x ^ nums[i]}")
        node.kids.append(kid)
        v.step(at="take = backtrack(i + 1, x ^ nums[i])", say=f"Take nums[{i}] = {nums[i]}: x becomes {x} XOR {nums[i]} = {x ^ nums[i]}.",
               pointers={C: {"call": kid}, "nums": {"i": i}}, marks={"subset": {len(path) - 1: "push"}},
               vars={"x": x ^ nums[i], "total": total[0]})
        take = bt(i + 1, x ^ nums[i], kid)
        path.pop()
        kid2 = _Call(f"x={x}")
        node.kids.append(kid2)
        v.step(at="skip = backtrack(i + 1, x)", say=f"Undo the take, then skip nums[{i}] = {nums[i]}: x stays {x}.",
               pointers={C: {"call": kid2}, "nums": {"i": i}}, vars={"x": x, "total": total[0]})
        skip = bt(i + 1, x, kid2)
        return take + skip

    ans = bt(0, 0, root)
    v.step(at="return take + skip", say=f"Each call returns the sum of the leaves below it; the root's sum is the answer, {ans}.",
           pointers={C: {"call": root}}, vars={"total": ans})
    return ans
