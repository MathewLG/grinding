class Solution:
    def minInterval(self, intervals: list[list[int]], queries: list[int]) -> list[int]:
        out = []
        for q in queries:
            size = -1
            for l, r in intervals:  # check every interval for every query: O(n · q)
                if l <= q <= r and (size == -1 or r - l + 1 < size):
                    size = r - l + 1
            out.append(size)
        return out
