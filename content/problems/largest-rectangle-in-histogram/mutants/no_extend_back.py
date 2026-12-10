class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        stack = []
        best = 0
        for i, h in enumerate(heights):
            while stack and stack[-1][1] >= h:
                j, top = stack.pop()
                best = max(best, top * (i - j))
            stack.append((i, h))
        for j, top in stack:
            best = max(best, top * (len(heights) - j))
        return best
