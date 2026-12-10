def visualize(v, s):
    count = collections.Counter(s)
    v.map("count", dict(sorted(count.items())))
    n = len(s)
    top = max(count.values())
    if top > (n + 1) // 2:
        ch = max(count, key=count.get)
        v.step(at='return ""  # the most common letter can\'t be spread out',
               say=f"'{ch}' appears {top} times, but in {n} slots at most {(n + 1) // 2} copies can avoid touching (every other slot). Impossible.")
        return ""
    heap = [(-c, ch) for ch, c in count.items()]
    heapq.heapify(heap)
    shown = v.heap("heap", [f"{ch}×{-c}" for c, ch in sorted(heap)])
    out = v.array("out", [])
    held = None
    v.step(at="heap = [(-c, ch) for ch, c in count.items()]",
           say=f"No letter appears more than {(n + 1) // 2} times, so it's possible. Greedy: always place the most common letter that isn't the one just placed.")
    while heap:
        c, ch = heapq.heappop(heap)
        out.append(ch)
        if held:
            heapq.heappush(heap, held)
        back = held
        held = (c + 1, ch) if c + 1 < 0 else None
        shown[:] = [f"{x}×{-y}" for y, x in sorted(heap)]
        v.step(at="c, ch = heapq.heappop(heap)  # the most common letter that's allowed now",
               say=f"Place '{ch}' (it had {-c} left)." + (f" '{back[1]}' sat out one turn and returns to the heap." if back else "")
                   + (f" '{ch}' must sit out the next turn." if held else ""),
               marks={"out": {len(out) - 1: "insert"}})
    res = "".join(out)
    v.step(at='return "".join(out)', say=f"No two neighbours match: \"{res}\".")
    return res
