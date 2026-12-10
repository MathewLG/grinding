def visualize(v, nums):
    nums = v.array("nums", sorted(nums))
    out = v.array("out", [])
    v.step(at="nums.sort()",
           say=f"Sort first: {nums}. Sorted order lets us skip duplicates and steer two pointers by the sum.")
    n = len(nums)
    for i in range(n - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            v.step(at="if i > 0 and nums[i] == nums[i - 1]",
                   say=f"nums[{i}] = {nums[i]} is the same as the previous first number. It would find the same "
                       "triplets again, so skip it.",
                   pointers={"nums": {"i": i}}, marks={"nums": {i: "skip"}}, vars={"i": i})
            continue
        l, r = i + 1, n - 1
        v.step(at="l, r = i + 1, len(nums) - 1",
               say=f"Fix nums[{i}] = {nums[i]}. Now we need two numbers to its right that sum to {-nums[i]}: "
                   "that's Two Sum II on a sorted range.",
               pointers={"nums": {"i": i, "l": l, "r": r}}, ranges={"nums": [l, r]}, marks={"nums": {i: "active"}},
               vars={"i": i, "l": l, "r": r})
        while l < r:
            total = nums[i] + nums[l] + nums[r]
            ptr = {"nums": {"i": i, "l": l, "r": r}}
            if total < 0:
                v.step(at="if total < 0",
                       say=f"{nums[i]} + {nums[l]} + {nums[r]} = {total} < 0: too small. Move l right to a bigger number.",
                       pointers=ptr, ranges={"nums": [l, r]}, marks={"nums": {i: "active", l: "miss"}},
                       vars={"i": i, "l": l, "r": r, "total": total})
                l += 1
            elif total > 0:
                v.step(at="elif total > 0",
                       say=f"{nums[i]} + {nums[l]} + {nums[r]} = {total} > 0: too big. Move r left to a smaller number.",
                       pointers=ptr, ranges={"nums": [l, r]}, marks={"nums": {i: "active", r: "miss"}},
                       vars={"i": i, "l": l, "r": r, "total": total})
                r -= 1
            else:
                out.append([nums[i], nums[l], nums[r]])
                v.step(at="out.append([nums[i], nums[l], nums[r]])",
                       say=f"{nums[i]} + {nums[l]} + {nums[r]} = 0. Record the triplet.",
                       pointers=ptr, ranges={"nums": [l, r]}, marks={"nums": {i: "match", l: "match", r: "match"},
                                                                       "out": {len(out) - 1: "insert"}},
                       vars={"i": i, "l": l, "r": r, "total": total})
                l += 1
                skipped = []
                while l < r and nums[l] == nums[l - 1]:
                    skipped.append(l)
                    l += 1
                if skipped:
                    v.step(at="l += 1  # skip repeated second numbers",
                           say=f"Move l past the repeated {nums[l - 1]}s, or we'd record [{nums[i]}, {nums[l - 1]}, …] again.",
                           pointers={"nums": {"i": i, "l": l, "r": r}}, marks={"nums": {i: "active", **{k: "skip" for k in skipped}}},
                           vars={"i": i, "l": l, "r": r})
    v.step(at="return out", say=f"Done: {len(out)} unique triplet(s). O(n²): n choices of i, each with a linear two-pointer scan.")
    return [list(t) for t in out]
