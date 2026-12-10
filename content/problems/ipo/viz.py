def visualize(v, k, w, profits, capital):
    projects = sorted(zip(capital, profits))
    v.array("projects (capital, profit)", [f"({c},{p})" for c, p in projects])
    available = []
    shown = v.heap("available profits", [])
    i = 0
    v.step(at="projects = sorted(zip(capital, profits))  # cheapest first",
           say=f"Sort projects by the capital they need. Capital only grows, so once a project is affordable it stays affordable. Start with w = {w}.",
           vars={"w": w})
    for r in range(k):
        newly = []
        while i < len(projects) and projects[i][0] <= w:
            heapq.heappush(available, -projects[i][1])
            newly.append(i)
            i += 1
        shown[:] = sorted(-x for x in available)[::-1]
        if newly:
            v.step(at="heapq.heappush(available, -projects[i][1])  # newly affordable",
                   say=f"With w = {w}, {len(newly)} more project(s) become affordable. Their profits join the max-heap.",
                   marks={"projects (capital, profit)": {j: "insert" for j in newly}}, vars={"w": w, "round": r + 1})
        if not available:
            v.step(at="break  # nothing affordable, and capital can't grow",
                   say=f"No affordable project is left, so capital can't grow any more. Stop with w = {w}.", vars={"w": w})
            break
        gain = -heapq.heappop(available)
        w += gain
        shown[:] = sorted(-x for x in available)[::-1]
        v.step(at="w -= heapq.heappop(available)  # take the most profitable one",
               say=f"Round {r + 1}: take the most profitable affordable project (+{gain}). Spending nothing and gaining the most can only open more options. w = {w}.",
               vars={"w": w, "round": r + 1})
    v.step(at="return w", say=f"Final capital: {w}.", vars={"w": w})
    return w
