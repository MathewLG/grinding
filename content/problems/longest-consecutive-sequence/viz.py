def visualize(v, nums):
    v.array("nums", nums)
    seen = v.set("seen", set(nums))
    best = 0
    v.step(at="seen = set(nums)",
           say="Put every number in a set, so 'is y present?' costs O(1). Duplicates disappear, which is fine.",
           vars={"best": best})
    for x in list(seen):
        if x - 1 in seen:
            v.step(at="if x - 1 in seen",
                   say=f"{x - 1} is present, so {x} is in the middle of a run. Skip it: the run will be counted from its start.",
                   marks={"seen": {x: "skip", x - 1: "hit"}}, vars={"x": x, "best": best})
            continue
        length = 1
        v.step(at="length = 1",
               say=f"{x - 1} is missing, so {x} starts a run. Count upward from here.",
               marks={"seen": {x: "active", x - 1: "miss"}}, vars={"x": x, "length": length, "best": best})
        while x + length in seen:
            length += 1
            v.step(at="length += 1", say=f"{x + length - 1} is present: the run {x}..{x + length - 1} has length {length}.",
                   marks={"seen": {**{x + j: "match" for j in range(length)}}},
                   vars={"x": x, "length": length, "best": best})
        prev = best
        best = max(best, length)
        v.step(at="best = max(best, length)",
               say=f"{x + length} is missing, so the run ends at length {length}. "
                   + (f"New best: {best}." if best > prev else f"Best stays {best}."),
               marks={"seen": {**{x + j: "done" for j in range(length)}, x + length: "miss"}},
               vars={"x": x, "length": length, "best": best})
    v.step(at="return best",
           say=f"Each number was counted at most once (only from run starts), so this was O(n). Longest run: {best}.",
           vars={"best": best})
    return best
