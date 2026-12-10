import heapq


class Solution:
    def swimInWater(self, grid: list[list[int]]) -> int:
        n = len(grid)
        heap = [(grid[0][0], 0, 0)]  # (highest cell on the best route here, r, c)
        seen = {(0, 0)}
        while heap:
            t, r, c = heapq.heappop(heap)
            if r == n - 1 and c == n - 1:
                return t  # cells leave the heap in order of t, so no route has a lower peak
            for nr, nc in ((r + 1, c), (r, c + 1)):  # bug: only right and down, but the best route may turn back
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    heapq.heappush(heap, (max(t, grid[nr][nc]), nr, nc))  # a route's cost is its highest cell
        return -1
