def visualize(v, nums):
    v.array("nums", nums)
    out = v.stack("out", [])
    l = 0
    v.step(at="l = 0", say="l marks where the current run of consecutive numbers starts.", pointers={"nums": {"l": 0}} if nums else None)
    for r in range(len(nums)):
        if r + 1 == len(nums) or nums[r + 1] != nums[r] + 1:
            text = str(nums[l]) if l == r else f"{nums[l]}->{nums[r]}"
            why = "it's the last number" if r + 1 == len(nums) else f"the next number is {nums[r + 1]}, not {nums[r] + 1}"
            out.append(text)
            v.step(at="out.append(str(nums[l]) if l == r else f\"{nums[l]}->{nums[r]}\")",
                   say=f"The run ends at nums[{r}] = {nums[r]} because {why}. Record \"{text}\".",
                   pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]}, marks={"out": {len(out) - 1: "push"}}, vars={"l": l, "r": r})
            l = r + 1
        else:
            v.step(at="if r + 1 == len(nums) or nums[r + 1] != nums[r] + 1",
                   say=f"nums[{r + 1}] = {nums[r + 1]} follows {nums[r]} directly, so the run keeps going.",
                   pointers={"nums": {"l": l, "r": r}}, ranges={"nums": [l, r]}, vars={"l": l, "r": r})
    v.step(at="return out", say=f"{len(out)} range(s): {out}.")
    return list(out)
