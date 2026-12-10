def visualize(v, s):
    S = "s"
    v.array(S, s)
    last = {}
    for i, ch in enumerate(s):
        last[ch] = i
    L = "last (letter → last index)"
    v.map(L, dict(sorted(last.items())))
    v.step(at="last = {ch: i for i, ch in enumerate(s)}", say="First record where each letter appears for the last "
           "time. A part that contains a letter must reach that index.")
    sizes = []
    start = end = 0
    for i, ch in enumerate(s):
        old = end
        end = max(end, last[ch])
        if i == end:
            sizes.append(end - start + 1)
            v.step(at="sizes.append(end - start + 1)", say=f"'{ch}' at {i}: every letter in s[{start}..{i}] has its "
                   f"last copy by index {i}, so nothing ties this part to later ones. Cut: size {end - start + 1}.",
                   pointers={S: {"i": i}}, ranges={S: [start, i]}, marks={S: {k: "done" for k in range(start, i + 1)},
                   L: {ch: "match"}}, vars={"end": end, "sizes": list(sizes)})
            start = i + 1
        else:
            say = (f"'{ch}' at {i} appears again up to index {last[ch]}, so the part must stretch to {end}."
                   if end > old else f"'{ch}' at {i} ends by {last[ch]}, within the current end {end}.")
            v.step(at="end = max(end, last[ch])", say=say, pointers={S: {"i": i, "end": end}}, ranges={S: [start, i]},
                   marks={L: {ch: "active"}}, vars={"end": end, "sizes": list(sizes)})
    v.step(at="return sizes", say=f"{len(sizes)} part" + ("" if len(sizes) == 1 else "s") + f": sizes {sizes}. "
           "Cutting as early as possible gives the most parts.", vars={"sizes": sizes})
    return sizes
