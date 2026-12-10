def visualize(v, nums, k):
    v.array("nums", nums)
    count = v.map("count", {})
    v.step(at="count = Counter(nums)",
           say=f"We need the {k} most frequent values. First count how often each value appears.")
    for i, x in enumerate(nums):
        count[x] = count.get(x, 0) + 1
        v.step(at="count = Counter(nums)", say=f"nums[{i}] = {x}: seen {count[x]} time(s) so far.",
               pointers={"nums": {"i": i}}, marks={"count": {x: "insert"}}, vars={"x": x})
    buckets = v.array("buckets", [[] for _ in range(len(nums) + 1)])
    v.step(at="buckets = [[] for _ in range(len(nums) + 1)]",
           say=f"No value can appear more than {len(nums)} times, so make buckets 0..{len(nums)}. "
               "Bucket f will hold the values that appear exactly f times. No sorting needed.")
    for x, f in count.items():
        buckets[f].append(x)
        v.step(at="buckets[f].append(x)", say=f"{x} appears {f} time(s): drop it into bucket {f}.",
               marks={"count": {x: "hit"}, "buckets": {f: "insert"}}, vars={"x": x, "f": f})
    out = v.array("out", [])
    for f in range(len(nums), 0, -1):
        if not buckets[f]:
            continue
        for x in buckets[f]:
            out.append(x)
            v.step(at="out.append(x)",
                   say=f"Walking buckets from the highest count down: bucket {f} gives {x}. "
                       f"We have {len(out)} of {k}.",
                   pointers={"buckets": {"f": f}}, marks={"buckets": {f: "active"}, "out": {len(out) - 1: "insert"}},
                   vars={"f": f, "x": x})
            if len(out) == k:
                v.step(at="if len(out) == k:", say=f"That's {k} values, the most frequent ones: {out}.",
                       marks={"out": {j: "match" for j in range(len(out))}})
                return list(out)
    return list(out)
