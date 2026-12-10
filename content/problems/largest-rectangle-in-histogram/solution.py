class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        stack = []  # (start, height): rectangles still growing; heights increase upward
        best = 0
        for i, h in enumerate(heights):
            start = i
            while stack and stack[-1][1] >= h:
                j, top = stack.pop()
                best = max(best, top * (i - j))  # a bar of height `top` can't extend past i
                start = j  # height h can extend back to where the popped one started
            stack.append((start, h))
        for j, top in stack:
            best = max(best, top * (len(heights) - j))  # these reach the right end
        return best
