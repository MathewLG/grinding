def visualize(v, numbers, target):
    v.array("numbers", numbers)
    l, r = 0, len(numbers) - 1
    out = {}
    v.step(at="l, r = 0, len(numbers) - 1",
           say=f"The list is sorted. Start with the smallest value (l) and the largest (r) and look for a sum of {target}.",
           pointers={"numbers": {"l": l, "r": r}}, vars={"l": l, "r": r})
    while l < r:
        total = numbers[l] + numbers[r]
        if total == target:
            v.step(at="return [l + 1, r + 1]",
                   say=f"{numbers[l]} + {numbers[r]} = {target}. Found it. The answer is 1-indexed: [{l + 1}, {r + 1}].",
                   pointers={"numbers": {"l": l, "r": r}}, marks={"numbers": {**out, l: "match", r: "match"}},
                   vars={"l": l, "r": r, "total": total})
            return [l + 1, r + 1]
        if total < target:
            v.step(at="l += 1",
                   say=f"{numbers[l]} + {numbers[r]} = {total} < {target}: too small. Even the largest partner, {numbers[r]}, "
                       f"isn't enough for {numbers[l]}, so {numbers[l]} can't be in any pair. Move l right.",
                   pointers={"numbers": {"l": l, "r": r}}, marks={"numbers": {**out, l: "miss"}},
                   vars={"l": l, "r": r, "total": total})
            out[l] = "skip"
            l += 1
        else:
            v.step(at="r -= 1",
                   say=f"{numbers[l]} + {numbers[r]} = {total} > {target}: too big. Even the smallest partner, {numbers[l]}, "
                       f"overshoots with {numbers[r]}, so {numbers[r]} is out. Move r left.",
                   pointers={"numbers": {"l": l, "r": r}}, marks={"numbers": {**out, r: "miss"}},
                   vars={"l": l, "r": r, "total": total})
            out[r] = "skip"
            r -= 1
    return []
