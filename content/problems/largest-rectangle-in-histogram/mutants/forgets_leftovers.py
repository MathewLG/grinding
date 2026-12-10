class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        stack = []
        best = 0
        for i, h in enumerate(heights):
            start = i
            while stack and stack[-1][1] >= h:
                j, top = stack.pop()
                best = max(best, top * (i - j))
                start = j
            stack.append((start, h))
        return best
