def visualize(v, nums):
    v.array("nums", nums)
    seen = v.set("seen", set())
    v.step(at="seen = set()", say="Start with an empty set. It will hold every value we've already passed.")
    for i, x in enumerate(nums):
        v.step(at="for x in nums", say=f"Look at nums[{i}] = {x}. Is {x} already in the set?",
               pointers={"nums": {"i": i}}, vars={"x": x})
        if x in seen:
            first = nums.index(x)
            v.step(at="return True",
                   say=f"Yes. {x} appeared before at index {first}, so there's a duplicate. Return True right away.",
                   pointers={"nums": {"i": i}}, marks={"nums": {first: "match", i: "match"}, "seen": {x: "hit"}},
                   vars={"x": x})
            return True
        seen.add(x)
        v.step(at="seen.add(x)", say=f"No. Add {x} to the set, an O(1) operation, and move on.",
               pointers={"nums": {"i": i}}, marks={"seen": {x: "insert"}}, vars={"x": x})
    v.step(at="return False", say="We reached the end without a repeat: every value is distinct. Return False.")
    return False
