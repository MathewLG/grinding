class Solution:
    def eraseOverlapIntervals(self, intervals: list[list[int]]) -> int:
        ivs = sorted(intervals)
        n = len(ivs)
        keep = [1] * n  # keep[i]: most disjoint intervals ending with ivs[i]
        for i in range(n):
            for j in range(i):  # every earlier interval that ends by ivs[i]'s start: O(n²)
                if ivs[j][1] <= ivs[i][0]:
                    keep[i] = max(keep[i], keep[j] + 1)
        return n - max(keep)
