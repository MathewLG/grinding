def visualize(v, nums):
    v.array("nums", nums)
    nodes = [ListNode(i) for i in range(len(nums))]
    for i, x in enumerate(nums):
        nodes[i].next = nodes[x]
    v.linked("index → nums[index]", nodes)
    L = "index → nums[index]"
    slow = fast = 0
    v.step(at="slow = fast = 0",
           say=f"Read nums as a linked list: index i points to index nums[i] (bottom). Values are 1..{len(nums) - 1} but there "
               f"are {len(nums)} indexes, so two indexes point to the same place: that place is where a cycle starts. "
               "Nothing points to index 0, so start there.",
           pointers={"nums": {"slow": slow, "fast": fast}, L: {"slow": nodes[slow], "fast": nodes[fast]}})
    while True:
        slow = nums[slow]
        fast = nums[nums[fast]]
        if slow == fast:
            v.step(at="break  # they met",
                   say=f"slow and fast meet at index {slow}. That's inside the cycle, but not necessarily its entrance.",
                   pointers={"nums": {"slow": slow, "fast": fast}, L: {"slow": nodes[slow], "fast": nodes[fast]}},
                   marks={L: {nodes[slow]: "match"}})
            break
        v.step(at="fast = nums[nums[fast]]", say=f"slow takes one step (to index {slow}), fast two (to index {fast}).",
               pointers={"nums": {"slow": slow, "fast": fast}, L: {"slow": nodes[slow], "fast": nodes[fast]}})
    start = 0
    v.step(at="start = 0",
           say="Phase 2: a new pointer starts at index 0. Moving both one step at a time, they meet exactly at the cycle's "
               "entrance (Floyd's theorem: the head-to-entrance distance equals the meeting-point-to-entrance distance, mod the cycle).",
           pointers={"nums": {"start": start, "slow": slow}, L: {"start": nodes[start], "slow": nodes[slow]}})
    while start != slow:
        start = nums[start]
        slow = nums[slow]
        v.step(at="slow = nums[slow]  # phase 2", say=f"start → index {start}, slow → index {slow}.",
               pointers={"nums": {"start": start, "slow": slow}, L: {"start": nodes[start], "slow": nodes[slow]}})
    into = [i for i, x in enumerate(nums) if x == slow]
    v.step(at="return slow  # the cycle's",
           say=f"They meet at index {slow}. Indexes {into} all point to it, so {slow} appears more than once: it's the duplicate.",
           pointers={"nums": {"slow": slow}, L: {"slow": nodes[slow]}},
           marks={"nums": {i: "hit" for i in into}, L: {nodes[slow]: "match"}})
    return slow
