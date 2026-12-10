def visualize(v, nums):
    v.array("nums", nums)
    candidate, count = None, 0
    v.step(at="candidate, count = None, 0",
           say="Keep one candidate and a counter. Matching values add a vote, other values cancel one.",
           vars={"candidate": candidate, "count": count})
    for i, x in enumerate(nums):
        if count == 0:
            candidate = x
            v.step(at="candidate = x",
                   say=f"The counter is 0, so every earlier vote has cancelled out. nums[{i}] = {x} becomes the new candidate.",
                   pointers={"nums": {"i": i}}, marks={"nums": {i: "active"}}, vars={"candidate": candidate, "count": count})
        if x == candidate:
            count += 1
            v.step(at="count += 1 if x == candidate else -1",
                   say=f"{x} matches the candidate: count goes up to {count}.",
                   pointers={"nums": {"i": i}}, marks={"nums": {i: "match"}}, vars={"candidate": candidate, "count": count})
        else:
            count -= 1
            v.step(at="count += 1 if x == candidate else -1",
                   say=f"{x} differs from {candidate}: one vote for {candidate} cancels against it. count drops to {count}.",
                   pointers={"nums": {"i": i}}, marks={"nums": {i: "mismatch"}}, vars={"candidate": candidate, "count": count})
    v.step(at="return candidate",
           say=f"The majority value appears more than n/2 times, so it can't be cancelled out completely. The survivor is {candidate}.",
           vars={"candidate": candidate, "count": count})
    return candidate
