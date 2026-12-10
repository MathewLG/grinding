def visualize(v, nums1, nums2):
    A, B = nums1, nums2
    swapped = len(A) > len(B)
    if swapped:
        A, B = B, A
    a = v.array("A (shorter)", list(A))
    b = v.array("B", list(B))
    total = len(A) + len(B)
    half = (total + 1) // 2
    l, r = 0, len(A)
    v.step(at="half = (total + 1) // 2",
           say=(f"{'nums1 is longer, so swap: ' if swapped else ''}We binary search the shorter array A (length {len(A)}). "
                f"There are {total} values, so the left half of the merged order holds {half}. "
                f"We look for how many of those come from A: somewhere between 0 and {len(A)}."),
           vars={"total": total, "half": half, "l": l, "r": r})
    inf = float("inf")
    while l <= r:
        i = (l + r) // 2
        j = half - i
        a_left = A[i - 1] if i > 0 else -inf
        a_right = A[i] if i < len(A) else inf
        b_left = B[j - 1] if j > 0 else -inf
        b_right = B[j] if j < len(B) else inf
        ranges = {}
        if i > 0:
            ranges["A (shorter)"] = [0, i - 1]
        if j > 0:
            ranges["B"] = [0, j - 1]
        left = {"A (shorter)": {k: "insert" for k in range(i)}, "B": {k: "insert" for k in range(j)}}
        fmt = lambda x: "−∞" if x == -inf else ("∞" if x == inf else str(x))
        v.step(at="j = half - i",
               say=f"Try taking i = {i} from A and j = {half} − {i} = {j} from B for the left half (highlighted). Around the cut: "
                   f"A gives {fmt(a_left)} | {fmt(a_right)}, B gives {fmt(b_left)} | {fmt(b_right)}.",
               pointers={"A (shorter)": {"i": i} if i < len(A) else {}, "B": {"j": j} if j < len(B) else {}},
               marks=left, ranges=ranges, vars={"l": l, "r": r, "i": i, "j": j})
        if a_left <= b_right and b_left <= a_right:
            if total % 2:
                ans = float(max(a_left, b_left))
                v.step(at="return float(max(a_left, b_left))",
                       say=f"Valid cut: {fmt(a_left)} ≤ {fmt(b_right)} and {fmt(b_left)} ≤ {fmt(a_right)}, so every left value ≤ every right value. "
                           f"The total {total} is odd, so the median is the largest left value: max({fmt(a_left)}, {fmt(b_left)}) = {ans}.",
                       marks=left, ranges=ranges, vars={"i": i, "j": j, "median": ans})
            else:
                ans = (max(a_left, b_left) + min(a_right, b_right)) / 2
                v.step(at="return (max(a_left, b_left) + min(a_right, b_right)) / 2",
                       say=f"Valid cut: every left value ≤ every right value. The total {total} is even, so average the largest left "
                           f"({max(a_left, b_left)}) and the smallest right ({min(a_right, b_right)}): {ans}.",
                       marks=left, ranges=ranges, vars={"i": i, "j": j, "median": ans})
            return ans
        if a_left > b_right:
            v.step(at="r = i - 1",
                   say=f"A's left side ends with {fmt(a_left)}, bigger than {fmt(b_right)} on B's right side: we took too many from A. Search i < {i}.",
                   marks={"A (shorter)": {**left["A (shorter)"], i - 1: "mismatch"}, "B": left["B"]}, ranges=ranges, vars={"l": l, "r": i - 1})
            r = i - 1
        else:
            v.step(at="l = i + 1",
                   say=f"B's left side ends with {fmt(b_left)}, bigger than {fmt(a_right)} on A's right side: we took too few from A. Search i > {i}.",
                   marks={"A (shorter)": left["A (shorter)"], "B": {**left["B"], j - 1: "mismatch"}}, ranges=ranges, vars={"l": i + 1, "r": r})
            l = i + 1
    return 0.0
