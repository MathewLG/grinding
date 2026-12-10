import heapq


def visualize(v, grid):
    n = len(grid)
    G = "grid (heights)"
    v.grid(G, grid)
    heap = [(grid[0][0], 0, 0)]
    v.heap("heap (peak, cell)", heap, show=lambda e: f"{e[0]}@{e[1]},{e[2]}")
    seen = {(0, 0)}
    done = []
    v.step(at="heap = [(grid[0][0], 0, 0)]", say=f"A route costs the time we must wait for its highest cell. We start "
           f"on height {grid[0][0]}, so we can't leave before t = {grid[0][0]}.", marks={G: {(0, 0): "hit"}})
    while heap:
        t, r, c = heapq.heappop(heap)
        done.append((r, c))
        mk = {cell: "done" for cell in done}
        if r == n - 1 and c == n - 1:
            v.step(at="return t  # cells leave", say=f"The corner leaves the heap with peak {t}. Cells come out in order "
                   f"of their peak, so no route reaches it with a lower one: the answer is {t}.",
                   marks={G: {**mk, (r, c): "match"}})
            return t
        new = []
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                seen.add((nr, nc))
                heapq.heappush(heap, (max(t, grid[nr][nc]), nr, nc))
                new.append(f"({nr},{nc}) with peak max({t}, {grid[nr][nc]}) = {max(t, grid[nr][nc])}")
        v.step(at="t, r, c = heapq.heappop(heap)", say=f"Pop ({r},{c}) with peak {t}: the lowest peak among all pending "
               f"cells." + (f" Push {'; '.join(new)}." if new else " Its neighbors are already queued."),
               marks={G: {**mk, (r, c): "active", **{cell: "insert" for cell in seen if cell not in done}}})
    return -1
