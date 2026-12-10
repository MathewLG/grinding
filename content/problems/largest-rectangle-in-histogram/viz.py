def visualize(v, heights):
    v.array("heights", heights)
    stack = []
    shown = v.stack("stack (start, height)", [])
    best = 0
    v.step(at="stack = []",
           say="Each stack entry is a rectangle still growing to the right: it started at 'start' with height 'height'. "
               "Heights increase upward, so a shorter bar ends every taller rectangle on top.",
           vars={"best": best})
    for i, h in enumerate(heights):
        start = i
        while stack and stack[-1][1] >= h:
            j, top = stack.pop()
            shown.pop()
            area = top * (i - j)
            best = max(best, area)
            v.step(at="best = max(best, top * (i - j))",
                   say=f"Bar {i} (height {h}) is not taller than {top}, so the height-{top} rectangle that started at {j} "
                       f"must stop before {i}: width {i - j}, area {top} × {i - j} = {area}. Best: {best}.",
                   pointers={"heights": {"i": i}}, ranges={"heights": [j, i - 1]},
                   marks={"heights": {k: "done" for k in range(j, i)}}, vars={"i": i, "h": h, "best": best})
            start = j
        stack.append((start, h))
        shown.append([start, h])
        extra = f" It inherits start {start}: every bar from {start} to {i} is at least {h} tall." if start < i else ""
        v.step(at="stack.append((start, h))",
               say=f"Push a height-{h} rectangle starting at {start}.{extra}",
               pointers={"heights": {"i": i}}, ranges={"heights": [start, i]},
               marks={"stack (start, height)": {len(shown) - 1: "push"}}, vars={"i": i, "h": h, "best": best})
    n = len(heights)
    for idx, (j, top) in enumerate(stack):
        area = top * (n - j)
        best = max(best, area)
        v.step(at="best = max(best, top * (len(heights) - j))",
               say=f"End of input: the height-{top} rectangle from {j} reaches the right end. Area {top} × {n - j} = {area}. Best: {best}.",
               ranges={"heights": [j, n - 1]}, marks={"stack (start, height)": {idx: "hit"}}, vars={"best": best})
    v.step(at="return best", say=f"Largest rectangle: {best}.", vars={"best": best})
    return best
