def visualize(v, nums1, m, nums2, n):
    v.array("nums1", nums1)
    v.array("nums2", nums2)
    i, j, k = m - 1, n - 1, m + n - 1
    v.step(at="i, j, k = m - 1, n - 1, m + n - 1",
           say=f"Fill nums1 from the back, where the {n} free slots are. i and j point at the largest unplaced value of each list; k is the next slot to fill.",
           pointers={"nums1": {"i": i, "k": k} if i >= 0 else {"k": k}, "nums2": {"j": j} if j >= 0 else {}}, vars={"i": i, "j": j, "k": k})
    while j >= 0:
        if i >= 0 and nums1[i] > nums2[j]:
            nums1[k] = nums1[i]
            v.step(at="nums1[k] = nums1[i]",
                   say=f"nums1[{i}] = {nums1[i]} > nums2[{j}] = {nums2[j]}: the larger one goes to slot {k}.",
                   pointers={"nums1": {"i": i, "k": k}, "nums2": {"j": j}}, marks={"nums1": {k: "insert"}}, vars={"i": i, "j": j, "k": k})
            i -= 1
        else:
            nums1[k] = nums2[j]
            why = "nums1 has nothing left to place" if i < 0 else f"nums2[{j}] = {nums2[j]} ≥ nums1[{i}] = {nums1[i]}"
            v.step(at="nums1[k] = nums2[j]", say=f"{why}: put {nums2[j]} in slot {k}.",
                   pointers={"nums1": {"i": i, "k": k} if i >= 0 else {"k": k}, "nums2": {"j": j}}, marks={"nums1": {k: "insert"}, "nums2": {j: "done"}}, vars={"i": i, "j": j, "k": k})
            j -= 1
        k -= 1
    v.step(at="while j >= 0:", say="nums2 is used up. Whatever is left at the front of nums1 is already in place.")
    return nums1
