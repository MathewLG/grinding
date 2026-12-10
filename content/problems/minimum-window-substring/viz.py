def visualize(v, s, t):
    v.array("s", s)
    counts = {}
    for ch in t:
        counts[ch] = counts.get(ch, 0) + 1
    need = v.map("need", counts)
    missing = len(t)
    l = 0
    start, size = 0, None
    v.step(at="need = Counter(t)",
           say=f"need[c] = how many more c's the window still needs. Right now we need all {len(t)} letters of {t!r}.",
           vars={"missing": missing})
    for r, ch in enumerate(s):
        useful = need.get(ch, 0) > 0
        if useful:
            missing -= 1
        need[ch] = need.get(ch, 0) - 1
        v.step(at="need[ch] -= 1",
               say=f"Add s[{r}] = {ch!r}. " + (f"t needed it: {missing} letter(s) still missing."
                                                if useful else "t doesn't need another one: it's spare."),
               pointers={"s": {"l": l, "r": r}}, ranges={"s": [l, r]},
               marks={"need": {ch: "hit" if useful else "skip"}}, vars={"missing": missing})
        while missing == 0:
            if size is None or r - l + 1 < size:
                start, size = l, r - l + 1
                v.step(at="start, size = l, r - l + 1",
                       say=f"The window s[{l}..{r}] = {s[l:r + 1]!r} covers t. Shortest so far: length {size}. Now try to shrink it.",
                       pointers={"s": {"l": l, "r": r}}, ranges={"s": [l, r]},
                       marks={"s": {i: "match" for i in range(l, r + 1)}}, vars={"missing": missing, "size": size})
            gone = s[l]
            need[gone] += 1
            if need[gone] > 0:
                missing += 1
                v.step(at="missing += 1",
                       say=f"Dropping s[{l}] = {gone!r} loses a letter t needs, so the window stops covering t. Grow r again.",
                       pointers={"s": {"l": l + 1, "r": r}}, ranges={"s": [l + 1, r]},
                       marks={"need": {gone: "miss"}}, vars={"missing": missing, "size": size})
            else:
                v.step(at="need[s[l]] += 1",
                       say=f"Drop s[{l}] = {gone!r}: it was spare, so the window still covers t.",
                       pointers={"s": {"l": l + 1, "r": r}}, ranges={"s": [l + 1, r]},
                       marks={"need": {gone: "skip"}}, vars={"missing": missing, "size": size})
            l += 1
    ans = "" if size is None else s[start:start + size]
    v.step(at='return "" if size == float("inf") else s[start:start + size]',
           say=(f"Shortest covering window: {ans!r}." if ans else "No window covers t, so the answer is ''."),
           marks={"s": {i: "match" for i in range(start, start + size)}} if ans else None)
    return ans
