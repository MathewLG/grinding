class Solution:
    def findContentChildren(self, g: list[int], s: list[int]) -> int:
        g, s = sorted(g, reverse=True), sorted(s)
        child = 0  # the least greedy child still waiting
        for cookie in s:  # smallest cookies first
            if child < len(g) and cookie >= g[child]:
                child += 1  # the smallest cookie that satisfies this child goes to them
        return child  # every satisfied child moved the pointer once
