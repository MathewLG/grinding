def visualize(v, a, b, c):
    heap = [(-n, ch) for n, ch in ((a, "a"), (b, "b"), (c, "c")) if n > 0]
    heapq.heapify(heap)
    shown = v.heap("heap", [f"{ch}×{-n}" for n, ch in sorted(heap)])
    out = v.array("out", [])
    v.step(at="heap = [(-n, ch) for n, ch in ((a, \"a\"), (b, \"b\"), (c, \"c\")) if n > 0]",
           say=f"Spend the most plentiful letter first (it's the one most likely to be left over), but never three in a row. Counts: a={a}, b={b}, c={c}.")
    while heap:
        n, ch = heapq.heappop(heap)
        if len(out) >= 2 and out[-1] == out[-2] == ch:
            if not heap:
                v.step(at="break  # only this letter is left, and a third copy isn't allowed",
                       say=f"Only '{ch}' remains ({-n} left), and the last two letters are already '{ch}{ch}'. Stop.")
                break
            n2, ch2 = heapq.heappop(heap)
            out.append(ch2)
            if n2 + 1 < 0:
                heapq.heappush(heap, (n2 + 1, ch2))
            heapq.heappush(heap, (n, ch))
            shown[:] = [f"{x}×{-y}" for y, x in sorted(heap)]
            v.step(at="n2, ch2 = heapq.heappop(heap)  # use the runner-up once instead",
                   say=f"'{ch}' is the most plentiful, but a third '{ch}' in a row isn't allowed. Place one '{ch2}' as a separator.",
                   marks={"out": {len(out) - 1: "insert"}})
        else:
            out.append(ch)
            if n + 1 < 0:
                heapq.heappush(heap, (n + 1, ch))
            shown[:] = [f"{x}×{-y}" for y, x in sorted(heap)]
            v.step(at="out.append(ch)", say=f"Place '{ch}' (the most plentiful allowed letter).", marks={"out": {len(out) - 1: "insert"}})
    res = "".join(out)
    v.step(at='return "".join(out)', say=f"Length {len(res)}: \"{res}\".")
    return res
