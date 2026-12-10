from collections import deque


def visualize(v, grid):
    grid = [row[:] for row in grid]
    rows, cols = len(grid), len(grid[0])
    sym = {0: ".", 1: "F", 2: "R"}
    show = [[sym[x] for x in row] for row in grid]
    v.grid("grid (F fresh, R rotten)", show)
    G = "grid (F fresh, R rotten)"
    queue = deque((r, c) for r in range(rows) for c in range(cols) if grid[r][c] == 2)
    fresh = sum(row.count(1) for row in grid)
    v.step(at="queue.append((r, c))  # every rotten", say=f"{len(queue)} rotten and {fresh} fresh orange(s). All rotten oranges "
           "spread at the same time, so they all start in the queue: minute 0.", marks={G: {p: "miss" for p in queue}},
           vars={"minutes": 0, "fresh": fresh})
    minutes = 0
    while queue and fresh:
        layer = list(queue)
        newly = []
        for _ in range(len(queue)):
            r, c = queue.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    show[nr][nc] = "R"
                    fresh -= 1
                    queue.append((nr, nc))
                    newly.append((nr, nc))
        minutes += 1
        m = {p: "active" for p in layer}
        m.update({p: "insert" for p in newly})
        v.step(at="minutes += 1", say=f"Minute {minutes}: the {len(layer)} orange(s) that rotted last minute rot their fresh neighbors: "
               f"{len(newly)} more rotten, {fresh} fresh left.", marks={G: m}, vars={"minutes": minutes, "fresh": fresh})
    ans = minutes if fresh == 0 else -1
    v.step(at="return minutes if fresh == 0 else -1", say=(f"No fresh orange is left after {minutes} minute(s)." if fresh == 0 else
           f"The rot stopped spreading but {fresh} fresh orange(s) can never be reached: answer -1."),
           marks={G: {(r, c): "done" for r in range(rows) for c in range(cols) if grid[r][c] == 1}}, vars={"minutes": minutes, "fresh": fresh})
    return ans
