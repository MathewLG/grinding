def visualize(v, points):
    srt = sorted(points, key=lambda p: p[1])
    I = "balloons sorted by end"
    v.intervals(I, srt)
    arrows = 1
    x = srt[0][1]
    hit = [0]
    v.step(at="x = points[0][1]  # shoot", say=f"Sorted by right edge. The balloon ending first, {srt[0]}, must be hit by some "
           f"arrow at x ≤ {x}; shooting exactly at x = {x} hits it and as many later balloons as possible.",
           pointers={I: {"t": x}}, marks={I: {0: "hit"}}, vars={"arrows": arrows, "x": x})
    budget = [60]
    for i in range(1, len(srt)):
        start, end = srt[i]
        if start > x:
            arrows += 1
            x = end
            hit = [i]
            say = f"{srt[i]} starts after x, so the last arrow misses it: shoot a new arrow at its right edge, x = {x}."
            at, mark = "arrows += 1", "push"
        else:
            hit.append(i)
            say = f"{srt[i]} starts at {start} ≤ {x} and ends at {end} ≥ {x} (sorted by end): the arrow at {x} already bursts it."
            at, mark = "if start > x:", "hit"
        if budget[0] > 0:
            budget[0] -= 1
            v.step(at=at, say=say, pointers={I: {"t": x}}, marks={I: {i: mark}}, vars={"arrows": arrows, "x": x})
    v.step(at="return arrows", say=f"{arrows} arrow(s) burst every balloon.", vars={"arrows": arrows})
    return arrows
