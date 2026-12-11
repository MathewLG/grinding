import heapq


class Solution:
    def minimumEffortPath(self, heights: list[list[int]]) -> int:
        rows, cols = len(heights), len(heights[0])
        done = set()  # cells whose least effort is final
        heap = [(0, 0, 0)]  # (effort of the route so far, row, col)
        while heap:
            effort, r, c = heapq.heappop(heap)
            if (r, c) in done:
                continue  # already reached with less effort
            if (r, c) == (rows - 1, cols - 1):
                return effort
            done.add((r, c))
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in done:
                    step = abs(heights[nr][nc] - heights[r][c])
                    heapq.heappush(heap, (max(effort, step), nr, nc))  # a route's effort is its biggest step
        return 0  # not reached: the grid is always connected
