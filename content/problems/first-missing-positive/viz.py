def visualize(v, nums):
    v.array("nums", nums)
    n = len(nums)
    v.step(at="n = len(nums)",
           say=f"The answer is between 1 and {n + 1}: {n} values can cover at most 1..{n}. So use the array itself as a checklist: value x belongs at index x - 1.")
    for i in range(n):
        moved = False
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            j = nums[i] - 1
            v.step(at="nums[i], nums[j] = nums[j], nums[i]",
                   say=f"nums[{i}] = {nums[i]} belongs at index {j}, which holds {nums[j]}. Swap them; {nums[i]} is now home, and we look at what arrived at index {i}.",
                   pointers={"nums": {"i": i, "j": j}}, marks={"nums": {i: "active", j: "insert"}}, vars={"i": i, "j": j})
            nums[i], nums[j] = nums[j], nums[i]
            moved = True
        x = nums[i]
        if not (1 <= x <= n):
            why = f"{x} is outside 1..{n}, so it can't be the answer's competition. Leave it."
        elif x == i + 1:
            why = f"{x} is home." if not moved else f"{x} arrived and is home."
        else:
            why = f"{x}'s home (index {x - 1}) already holds a {x}. This copy is a duplicate: leave it."
        v.step(at="while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:",
               say=f"Index {i}: {why}", pointers={"nums": {"i": i}}, marks={"nums": {i: "done" if x == i + 1 else "skip"}}, vars={"i": i})
    for i in range(n):
        if nums[i] != i + 1:
            v.step(at="return i + 1  # first slot without its value",
                   say=f"Scan for the first index whose value isn't home: index {i} should hold {i + 1} but holds {nums[i]}. So {i + 1} is missing.",
                   pointers={"nums": {"i": i}}, marks={"nums": {**{k: "match" for k in range(i)}, i: "miss"}})
            return i + 1
    v.step(at="return n + 1", say=f"Every value 1..{n} is home, so the first missing one is {n + 1}.",
           marks={"nums": {k: "match" for k in range(n)}})
    return n + 1
