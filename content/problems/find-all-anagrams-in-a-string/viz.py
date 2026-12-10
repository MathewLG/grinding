def visualize(v, s, p):
    m = len(p)
    v.array("s", s)
    need_d, have_d = {}, {}
    for ch in p:
        need_d[ch] = need_d.get(ch, 0) + 1
    need = v.map("need", dict(sorted(need_d.items())))
    have = v.map("have", {})
    out = v.array("out", [])
    v.step(at="need[ord(ch) - 97] += 1", say=f"An anagram of \"{p}\" has exactly these letter counts. Slide a window of length {m} over s and compare counts.")
    for r, ch in enumerate(s):
        have[ch] = have.get(ch, 0) + 1
        lo = max(0, r - m + 1)
        if r >= m:
            old = s[r - m]
            have[old] -= 1
            if have[old] == 0:
                del have[old]
            v.step(at="have[ord(s[r - m]) - 97] -= 1  # the letter that left the window",
                   say=f"Add s[{r}] = '{ch}' and drop s[{r - m}] = '{old}', which just left the window. The window is s[{lo}..{r}] = \"{s[lo:r + 1]}\".",
                   pointers={"s": {"l": lo, "r": r}}, ranges={"s": [lo, r]}, marks={"s": {r: "insert", r - m: "skip"}})
        else:
            v.step(at="have[ord(ch) - 97] += 1", say=f"Add s[{r}] = '{ch}'. The window is still filling: \"{s[lo:r + 1]}\".",
                   pointers={"s": {"l": lo, "r": r}}, ranges={"s": [lo, r]}, marks={"s": {r: "insert"}})
        if have == need_d:
            out.append(lo)
            v.step(at="out.append(r - m + 1)", say=f"Counts match: \"{s[lo:r + 1]}\" is an anagram of \"{p}\". Record start {lo}.",
                   pointers={"s": {"l": lo, "r": r}}, ranges={"s": [lo, r]}, marks={"s": {k: "match" for k in range(lo, r + 1)}, "out": {len(out) - 1: "insert"}})
    v.step(at="return out", say=f"{len(out)} anagram start(s). Each step changed two counts, and comparing 26 counts is O(1): O(n) overall.")
    return list(out)
