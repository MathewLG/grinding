def visualize(v, ops, args):
    C = "cnt (point → times added)"
    cnt = {}
    v.map(C, cnt)
    points = []
    out = [None]
    v.step(at="self.cnt = Counter()  # (x, y) -> how many times that point was added", say="Count how many times each "
           "point was added. A square is fixed by the query point and its diagonal corner.")
    for op, a in zip(ops[1:], args[1:]):
        x, y = a[0]
        key = f"({x}, {y})"
        if op == "add":
            if key not in cnt:
                points.append((x, y))
            cnt[key] = cnt.get(key, 0) + 1
            v.step(at="self.cnt[p] += 1", say=f"add([{x}, {y}]): it has now been added {cnt[key]} time"
                   + ("" if cnt[key] == 1 else "s") + ".", marks={C: {key: "insert"}})
            out.append(None)
            continue
        total = 0
        found = False
        for px, py in points:
            if px == x or abs(px - x) != abs(py - y):
                continue
            k1, k2, k3 = f"({px}, {py})", f"({px}, {y})", f"({x}, {py})"
            ways = cnt.get(k1, 0) * cnt.get(k2, 0) * cnt.get(k3, 0)
            total += ways
            found = True
            v.step(at="total += self.cnt[(px, py)] * self.cnt[(px, y)] * self.cnt[(x, py)]  # the other two corners are fixed",
                   say=f"count([{x}, {y}]): {k1} is diagonal to it (side {abs(px - x)}), so the other corners must be "
                       f"{k2} and {k3}. Ways: {cnt.get(k1, 0)} × {cnt.get(k2, 0)} × {cnt.get(k3, 0)} = {ways}.",
                   marks={C: {k: ("hit" if cnt.get(k) else "miss") for k in (k1, k2, k3) if k in cnt}},
                   vars={"total": total})
        if not found:
            v.step(at="return total", say=f"count([{x}, {y}]): no stored point is diagonal to it, so no squares: 0.")
        else:
            v.step(at="return total", say=f"count([{x}, {y}]) = {total}.", vars={"total": total})
        out.append(total)
    return out
