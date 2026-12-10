def visualize(v, nums, k):
    v.array("nums", nums)
    count = v.map("count", {0: 1})
    total = 0
    found = 0
    v.step(at="count = {0: 1}  # the empty prefix",
           say=f"count[s] = how many prefixes so far sum to s. The empty prefix (before index 0) sums to 0, so count starts as {{0: 1}}.",
           vars={"k": k, "total": total, "found": found})
    for i, x in enumerate(nums):
        total += x
        need = total - k
        hits = count.get(need, 0)
        found += hits
        if hits:
            say = (f"Prefix sum up to index {i} is {total}. A subarray ending here sums to {k} when an earlier prefix sums to "
                   f"{total} - {k} = {need}. There are {hits} such prefix(es): found = {found}.")
        else:
            say = (f"Prefix sum up to index {i} is {total}. We'd need an earlier prefix summing to {total} - {k} = {need}; "
                   "none yet.")
        v.step(at="found += count.get(total - k, 0)", say=say, pointers={"nums": {"i": i}},
               marks={"nums": {i: "hit" if hits else "miss"}, **({"count": {need: "hit"}} if hits else {})},
               vars={"k": k, "total": total, "found": found})
        count[total] = count.get(total, 0) + 1
        v.step(at="count[total] = count.get(total, 0) + 1",
               say=f"Record this prefix: count[{total}] = {count[total]}.", pointers={"nums": {"i": i}},
               marks={"count": {total: "insert"}}, vars={"k": k, "total": total, "found": found})
    v.step(at="return found", say=f"{found} subarray(s) sum to {k}. One pass with a hash map: O(n).", vars={"found": found})
    return found
