def visualize(v, s1, s2):
    k = len(s1)
    v.array("s2", s2)
    counts = {}
    for ch in s1:
        counts[ch] = counts.get(ch, 0) + 1
    need = v.map("need", dict(sorted(counts.items())))
    v.step(at="need = Counter(s1)",
           say=f"A permutation of {s1!r} is any {k}-letter string with exactly these letter counts. "
               f"So slide a window of length {k} over s2 and compare counts.")
    window = v.map("window", {})
    for ch in s2[:k]:
        window[ch] = window.get(ch, 0) + 1
    ok = all(window.get(c, 0) == need[c] for c in need) and sum(window.values()) == k and len(s2) >= k
    v.step(at="window = Counter(s2[:k])",
           say=f"Count the first window s2[0..{min(k, len(s2)) - 1}] = {s2[:k]!r}. "
               + ("Its counts match: found one." if ok else "Counts differ."),
           ranges={"s2": [0, min(k, len(s2)) - 1]} if s2 else None,
           marks={"s2": {i: "match" for i in range(k)}} if ok else None)
    if ok:
        return True
    for r in range(k, len(s2)):
        add, gone = s2[r], s2[r - k]
        window[add] = window.get(add, 0) + 1
        window[gone] -= 1
        if window[gone] == 0:
            del window[gone]
        ok = window == {c: n for c, n in need.items()}
        v.step(at="window[s2[r - k]] -= 1",
               say=f"Slide right: {add!r} enters, {gone!r} leaves. That's two count updates, not a recount. "
                   f"Window s2[{r - k + 1}..{r}] = {s2[r - k + 1:r + 1]!r}: "
                   + ("same counts as s1. Found a permutation." if ok else "counts differ."),
               pointers={"s2": {"r": r}}, ranges={"s2": [r - k + 1, r]},
               marks={"window": {add: "insert", **({gone: "skip"} if gone in window and gone != add else {})},
                      **({"s2": {i: "match" for i in range(r - k + 1, r + 1)}} if ok else {})})
        if ok:
            return True
    v.step(at="return False", say="No window of length len(s1) had matching counts.")
    return False
