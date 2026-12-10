import heapq


def visualize(v, heights):
    rows, cols = len(heights), len(heights[0])
    v.grid("heights", heights)
    done = set()
    heap = [(0, 0, 0)]
    v.heap("heap (effort, cell)", heap, show=lambda e: f"{e[0]}→({e[1]},{e[2]})")
    budget = [100]
    goal = (rows - 1, cols - 1)

    def step(at, say, extra=None):
        if budget[0] > 0:
            budget[0] -= 1
            m = {cell: "done" for cell in done}
            m[goal] = m.get(goal, "active")
            m.update(extra or {})
            v.step(at=at, say=say, marks={"heights": m})

    step("heap = [(0, 0, 0)]", f"A route's effort is its single biggest height change. Extending a route can only keep or raise "
         f"that maximum, so the cheapest pending route is final when popped: Dijkstra, with max instead of +. Goal: {goal}.",
         {(0, 0): "hit"})
    while heap:
        effort, r, c = heapq.heappop(heap)
        if (r, c) in done:
            step("continue  # already reached", f"({r}, {c}) popped again with effort {effort}, but it's already final. Skip.",
                 {(r, c): "skip"})
            continue
        if (r, c) == goal:
            step("return effort", f"The goal is popped with effort {effort}: every other pending route already needs at least "
                 "that much, so it's the minimum.", {(r, c): "match"})
            return effort
        done.add((r, c))
        pushed = {}
        notes = []
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in done:
                s = abs(heights[nr][nc] - heights[r][c])
                heapq.heappush(heap, (max(effort, s), nr, nc))
                pushed[(nr, nc)] = "push"
                notes.append(f"({nr}, {nc}): step {s}, route effort max({effort}, {s}) = {max(effort, s)}")
        step("done.add((r, c))", f"Pop ({r}, {c}) with effort {effort}: the least-effort pending route, so it's final."
             + (" Push " + "; ".join(notes) + "." if notes else ""), {(r, c): "active", **pushed})
    return 0
