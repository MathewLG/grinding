from math import gcd


def visualize(v, points):
    P = "points"
    v.array(P, [f"({x},{y})" for x, y in points])
    shown = v.map("direction → points", {})
    best = 1
    v.step(at="best = 1", say="Fix one anchor point. Every other point lies on exactly one line through it, identified by "
           "its direction (dx, dy) reduced by the gcd. Points sharing a direction share a line with the anchor.",
           vars={"best": best})
    budget = 120
    for i, (x1, y1) in enumerate(points):
        count = {}
        shown.clear()
        for j in range(i + 1, len(points)):
            x2, y2 = points[j]
            dx, dy = x2 - x1, y2 - y1
            g = gcd(dx, dy)
            dx, dy = dx // g, dy // g
            flipped = dx < 0 or (dx == 0 and dy < 0)
            if flipped:
                dx, dy = -dx, -dy
            count[(dx, dy)] = count.get((dx, dy), 0) + 1
            key = f"({dx},{dy})"
            shown[key] = count[(dx, dy)]
            improved = count[(dx, dy)] + 1 > best
            best = max(best, count[(dx, dy)] + 1)
            if budget > 0:
                budget -= 1
                why = f" (flipped so dx ≥ 0: the opposite direction is the same line)" if flipped else ""
                say = (f"Anchor ({x1},{y1}) → ({x2},{y2}): direction ({x2 - x1},{y2 - y1}) reduces to {key}{why}. "
                       f"{count[(dx, dy)]} point(s) in that direction, so {count[(dx, dy)] + 1} on the line with the anchor.")
                if improved:
                    say += f" New best: {best}."
                v.step(at="best = max(best, count[(dx, dy)] + 1)", say=say, pointers={P: {"anchor": i, "j": j}},
                       marks={P: {i: "active", j: "hit" if count[(dx, dy)] > 1 else "insert"},
                              "direction → points": {key: "hit"}}, vars={"best": best})
    v.step(at="return best", say=f"Every pair was seen once, from its earlier point. At most {best} points share a line.",
           vars={"best": best})
    return best
