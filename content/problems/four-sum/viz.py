def visualize(v, nums, target):
    nums = v.array("nums", sorted(nums))
    out = v.array("out", [])
    n = len(nums)
    v.step(at="nums.sort()",
           say=f"Sort first: {nums}. Equal values become neighbours (easy to skip), and the sum can steer two pointers.",
           vars={"target": target})
    for i in range(n - 3):
        if i > 0 and nums[i] == nums[i - 1]:
            v.step(at="continue  # same first number",
                   say=f"nums[{i}] = {nums[i]} was already tried as the first number. Skip it.",
                   pointers={"nums": {"i": i}}, marks={"nums": {i: "skip"}}, vars={"i": i})
            continue
        for j in range(i + 1, n - 2):
            if j > i + 1 and nums[j] == nums[j - 1]:
                v.step(at="continue  # same second number",
                       say=f"nums[{j}] = {nums[j]} was already tried as the second number after {nums[i]}. Skip it.",
                       pointers={"nums": {"i": i, "j": j}}, marks={"nums": {i: "active", j: "skip"}}, vars={"i": i, "j": j})
                continue
            l, r = j + 1, n - 1
            need = target - nums[i] - nums[j]
            v.step(at="l, r = j + 1, n - 1",
                   say=f"Fix {nums[i]} and {nums[j]}. Two numbers to the right must add up to {target} - {nums[i]} - {nums[j]} = {need}: a Two Sum II scan.",
                   pointers={"nums": {"i": i, "j": j, "l": l, "r": r}}, ranges={"nums": [l, r]},
                   marks={"nums": {i: "active", j: "active"}}, vars={"i": i, "j": j, "l": l, "r": r})
            while l < r:
                total = nums[i] + nums[j] + nums[l] + nums[r]
                ptr = {"nums": {"i": i, "j": j, "l": l, "r": r}}
                vs = {"i": i, "j": j, "l": l, "r": r, "total": total}
                if total < target:
                    v.step(at="if total < target:", say=f"Sum {total} < {target}: too small. Move l right.",
                           pointers=ptr, ranges={"nums": [l, r]}, marks={"nums": {i: "active", j: "active", l: "miss"}}, vars=vs)
                    l += 1
                elif total > target:
                    v.step(at="elif total > target:", say=f"Sum {total} > {target}: too big. Move r left.",
                           pointers=ptr, ranges={"nums": [l, r]}, marks={"nums": {i: "active", j: "active", r: "miss"}}, vars=vs)
                    r -= 1
                else:
                    out.append([nums[i], nums[j], nums[l], nums[r]])
                    v.step(at="out.append([nums[i], nums[j], nums[l], nums[r]])",
                           say=f"{nums[i]} + {nums[j]} + {nums[l]} + {nums[r]} = {target}. Record it.",
                           pointers=ptr, ranges={"nums": [l, r]},
                           marks={"nums": {i: "match", j: "match", l: "match", r: "match"}, "out": {len(out) - 1: "insert"}}, vars=vs)
                    l += 1
                    skipped = []
                    while l < r and nums[l] == nums[l - 1]:
                        skipped.append(l)
                        l += 1
                    if skipped:
                        v.step(at="l += 1  # skip repeated third numbers",
                               say=f"Move l past the repeated {nums[l - 1]}s so the same quadruplet isn't recorded twice.",
                               pointers={"nums": {"i": i, "j": j, "l": l, "r": r}},
                               marks={"nums": {i: "active", j: "active", **{k: "skip" for k in skipped}}}, vars={"l": l})
    v.step(at="return out", say=f"Done: {len(out)} unique quadruplet(s). O(n³): n² choices of (i, j), each with a linear scan.")
    return [list(t) for t in out]
