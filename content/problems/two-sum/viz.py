def visualize(v, nums, target):
    v.array("nums", nums)
    seen = v.map("seen", {})
    v.step(at="seen = {}", say=f"We want two numbers that add up to {target}. Start with an empty map: value → index.")
    for i, x in enumerate(nums):
        need = target - x
        v.step(at="need = target - x",
               say=f"nums[{i}] = {x}. To reach {target} we need {target} − {x} = {need}. Have we seen {need} already?",
               pointers={"nums": {"i": i}}, vars={"i": i, "x": x, "need": need})
        if need in seen:
            j = seen[need]
            v.step(at="return [seen[need], i]",
                   say=f"Yes. {need} was stored at index {j}. nums[{j}] + nums[{i}] = {need} + {x} = {target}. Answer: [{j}, {i}].",
                   pointers={"nums": {"i": i}}, marks={"nums": {j: "match", i: "match"}, "seen": {need: "hit"}},
                   vars={"i": i, "x": x, "need": need})
            return [j, i]
        v.step(at="if need in seen",
               say=f"No, {need} isn't in the map yet.",
               pointers={"nums": {"i": i}}, marks={"seen": {need: "miss"}} if seen else None,
               vars={"i": i, "x": x, "need": need})
        seen[x] = i
        v.step(at="seen[x] = i",
               say=f"Remember {x} → {i}. A later number that needs {x} will find it in O(1).",
               pointers={"nums": {"i": i}}, marks={"seen": {x: "insert"}}, vars={"i": i, "x": x, "need": need})
    return []
