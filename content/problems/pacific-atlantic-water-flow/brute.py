class Solution:
    def pacificAtlantic(self, heights: list[list[int]]) -> list[list[int]]:
        rows, cols = len(heights), len(heights[0])

        def oceans(r0, c0):  # follow the water downhill from one cell
            seen, stack = {(r0, c0)}, [(r0, c0)]
            pac = atl = False
            while stack:
                r, c = stack.pop()
                pac |= r == 0 or c == 0
                atl |= r == rows - 1 or c == cols - 1
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and heights[nr][nc] <= heights[r][c]:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            return pac and atl

        return [[r, c] for r in range(rows) for c in range(cols) if oceans(r, c)]
